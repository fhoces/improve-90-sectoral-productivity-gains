"""Test: every BEA detail industry takes its exposure from all the OEWS 4-digit cells that hold its
industries, under the 2017 code, the 2022 code (files of May 2022 and later) or inside a combined cell (5220A1 holds 5221
and 5223). Written apart from code/01_exposure.py: it recomputes the baseline exposure from the raw files and compares.
Also: the frozen cells typed in code/03_adoption.py are the ones the gate chose.
Usage: python3 test/test_industry_cells.py [folder of outputs, default out]     exit 1 on a failure."""
import re, sys
from pathlib import Path
import numpy as np, pandas as pd

W = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else W / "out"
bad = 0

def check(name, ok, note=""):
    global bad
    bad += not ok
    print(("passed" if ok else "FAILED"), "|", name, "|", note)

occ = pd.read_csv(W / "inputs/eloundou/occ_level.csv")
occ = occ.groupby(occ["O*NET-SOC Code"].str[:7])["human_rating_beta"].mean()
con = pd.read_excel(W / "inputs/naics/2017_to_2022_NAICS.xlsx", header=None, dtype=str).iloc[3:, [0, 2]].dropna()
con.columns = ["old", "new"]
nc = pd.read_excel(W / "inputs/bea/Use_SUT_Framework_2017_DET.xlsx", sheet_name="NAICS Codes", header=None, dtype=str).iloc[5:, [3, 6]].dropna()
bea = {}
for d, s in nc.itertuples(index=False):
    codes = set()
    for tok in re.sub(r"[\s*]|\.0\b", "", s).split(","):
        m = re.fullmatch(r"(\d+)(?:-(\d+))?", tok)
        if m:
            a, b = m.group(1), m.group(2) or m.group(1)[-1]
            codes |= {str(x) for x in range(int(a), int(a[:len(a) - len(b)] + b) + 1)}
    bea[d.strip()] = {c[:4] for c in codes}

for y in (2021, 2022, 2023):
    o = pd.read_excel(W / f"inputs/oews/{y}/nat4d_M{y}_dl.xlsx", dtype=str)
    o.columns = [c.upper() for c in o.columns]
    o = o[o["O_GROUP"].str.lower() == "detailed"]
    num = {c: pd.to_numeric(o[c], errors="coerce") for c in ("TOT_EMP", "A_MEAN", "H_MEAN")}
    o = o.assign(wb=num["TOT_EMP"] * num["A_MEAN"].fillna(2080 * num["H_MEAN"]), e=o["OCC_CODE"].map(occ)).dropna(subset=["wb", "e"])
    o["num"] = o.wb * o.e
    cell = o.groupby(["NAICS", "NAICS_TITLE"])[["num", "wb"]].sum().reset_index()
    cell["members"] = [set(re.findall(r"\b\d{4}\b", t)) if "A" in n else {n.rstrip("0") if len(n.rstrip("0")) < 4 else n[:4]}
                       for n, t in zip(cell.NAICS, cell.NAICS_TITLE)]
    def pool(codes):
        h = cell[[any(m.startswith(c) for m in ms for c in codes) for ms in cell.members]]
        return (h.num.sum() / h.wb.sum(), list(h.NAICS)) if len(h) else (None, [])
    det = pd.read_csv(OUT / f"exposure_detail_{y}_W1.csv", dtype={"detail": str}).set_index("detail")
    n, off = 0, []
    for d, r in det.iterrows():
        v, used = pool(bea[d])
        if v is None and r.src != "nat3d":       # a 3-digit cell under the 2017 code comes before the 2022 codes
            v, used = pool({c[:4] for c in con[[any(x.startswith(k) for k in bea[d]) for x in con.old]].new})
        if v is None:
            continue
        n += 1
        if abs(v - r.b) > 1e-5:
            off.append(f"{d} {r.b:.3f} should be {v:.3f} (cells {', '.join(used[:4])})")
    check(f"May {y}: industries with a 4-digit cell take it", not off, f"{n} industries, {len(off)} wrong; " + "; ".join(off[:4]))

typed = re.findall(r'"([HG])": dict\(oews=(\d+), w="(\w+)", va=(\d+), kept="(\w+)"\)', (W / "code/03_adoption.py").read_text())
gate = re.findall(r"reading (\w+): frozen OEWS (\d+), (\w+), VA (\d+), (\w+)", (OUT / "gate_choice.txt").read_text())
check("frozen cells of code/03_adoption.py are those of the gate", len(gate) == 2 and [t[1:] for t in typed] == [g[1:] for g in gate], str(gate))
print("ALL PASS" if not bad else f"{bad} FAILED")
sys.exit(bool(bad))
