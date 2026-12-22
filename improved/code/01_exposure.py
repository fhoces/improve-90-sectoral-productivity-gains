"""Action 2: AI exposure by occupation, by OEWS industry and by BEA summary industry (code written from the paper).

Occupation: Eloundou and others' public labels. Baseline = E1 + 0.5 x E2 and expanded = E1 + E2 on the human
labels; automation from the GPT-4 automation labels (T0 to T4). Variants fixed in advance:
  W1  Eloundou's own occupation file occ_level.csv (human_rating_beta, human_rating_gamma); tasks equal weight
      for automation.
  W2  task means from full_labelset.tsv human_labels, core 2, supplemental 1, no type 1 (same weights for automation).
  A1  mean of the numeric automation column (T / 4); A2 share of tasks rated T4; A3 share rated T3 or T4.
O*NET codes to SOC 6 digits by the first 7 characters, simple mean over the O*NET codes of a SOC code.
Industry: wage bill (TOT_EMP x A_MEAN) weighted mean over the detailed occupations of OEWS nat4d (some of its cells
join several 4-digit industries; the cell's title names them); a BEA detailed
industry pools the OEWS cells of its 2017 NAICS codes (4 digits; when nat4d has none: nat3d, then nat4d and nat3d
under the 2022 NAICS codes of the Census concordance, then natsector); a BEA
summary industry is the 2017 value-added (VAPRO) weighted mean of its detailed industries.
Writes out/exposure_sector_<year>_<W>.csv and out/exposure_coverage.txt.
"""
import re, sys
from pathlib import Path
import numpy as np, pandas as pd

W = Path(__file__).resolve().parents[1]
INP, OUT = W / "inputs", W / "out"
OUT.mkdir(exist_ok=True)
YEARS = [2019, 2021, 2022, 2023]
log = []

# ---------- occupation exposure ----------
fl = pd.read_csv(INP / "eloundou/full_labelset.tsv", sep="\t")
fl["soc"] = fl["O*NET-SOC Code"].str[:7]
fl["b"] = fl["human_labels"].map({"E0": 0.0, "E1": 1.0, "E2": 0.5})
fl["g"] = fl["human_labels"].map({"E0": 0.0, "E1": 1.0, "E2": 1.0})
fl["a1"] = fl["gpt4_automation"].map({"T0": 0, "T1": .25, "T2": .5, "T3": .75, "T4": 1.0})
fl["a2"] = (fl["gpt4_automation"] == "T4").astype(float)
fl["a3"] = fl["gpt4_automation"].isin(["T3", "T4"]).astype(float)
# A5 (added after the human labels missed the printed exposure): the numeric score counted only at T3 and above
# (T3 = 0.75, T4 = 1), the rule that reproduces Acemoglu's occupation file (Acemoglu 2024 replication package, data/raw/occ_exposure.csv)
fl["a5"] = fl["a1"].where(fl["a1"] >= 0.75, 0.0)
assert fl[["b", "g", "a1"]].notna().all().all()

def occ_means(weights):
    f = fl.assign(w=weights)
    cols = ["b", "g", "a1", "a2", "a3", "a5"]
    o = f.groupby("O*NET-SOC Code").apply(lambda x: pd.Series({c: np.average(x[c], weights=x["w"]) for c in cols}),
                                         include_groups=False)
    o["soc"] = o.index.str[:7]
    return o.groupby("soc")[cols].mean()

occ = {}
w_eq = pd.Series(1.0, index=fl.index)
w_core = fl["Task Type"].map({"Core": 2.0, "Supplemental": 1.0}).fillna(1.0)
o_eq = occ_means(w_eq)
ol = pd.read_csv(INP / "eloundou/occ_level.csv")
ol["soc"] = ol["O*NET-SOC Code"].str[:7]
o1 = ol.groupby("soc")[["human_rating_beta", "human_rating_gamma"]].mean()
o1 = o1.rename(columns={"human_rating_beta": "b", "human_rating_gamma": "g"}).join(o_eq[["a1", "a2", "a3", "a5"]], how="inner")
occ["W1"] = o1
# W1g (tried after the human labels missed the printed exposure): Eloundou's GPT-4 occupation ratings dv_rating_beta and dv_rating_gamma, same file
og = ol.groupby("soc")[["dv_rating_beta", "dv_rating_gamma"]].mean().rename(columns={"dv_rating_beta": "b", "dv_rating_gamma": "g"})
occ["W1g"] = og.join(o_eq[["a1", "a2", "a3", "a5"]], how="inner")
occ["W2"] = occ_means(w_core)
for k, v in occ.items():
    log.append(f"occupations {k}: {len(v)} SOC codes; simple means b {v.b.mean():.3f} g {v.g.mean():.3f} a1 {v.a1.mean():.3f} a2 {v.a2.mean():.3f} a3 {v.a3.mean():.3f} a5 {v.a5.mean():.3f}")

# ---------- BEA detail industries: NAICS lists and 2017 value added ----------
nc = pd.read_excel(INP / "bea/Use_SUT_Framework_2017_DET.xlsx", sheet_name="NAICS Codes", header=None).iloc[5:, :7]
nc.columns = ["sector", "summary", "usummary", "detail", "title", "notes", "naics"]
nc["summary"] = nc["summary"].ffill()
det = nc[nc["detail"].notna()].copy()
det["detail"] = det["detail"].astype(str).str.strip()
det["summary"] = det["summary"].astype(str).str.strip()

def expand(s):
    out = []
    if not isinstance(s, str) and not (isinstance(s, (int, float)) and not pd.isna(s)):
        return out
    for tok in re.sub(r"\s", "", str(s)).split(","):
        tok = re.sub(r"\.0$", "", tok)
        if not tok:
            continue
        m = re.fullmatch(r"(\d+)-(\d+)", tok)
        if m:
            a, b = m.group(1), m.group(2)
            pre = a[: len(a) - len(b)]
            for x in range(int(a[len(pre):]), int(b) + 1):
                out.append(pre + str(x).zfill(len(b)))
        elif re.fullmatch(r"\d+", tok):
            out.append(tok)
        elif re.fullmatch(r"\d+\*", tok):
            out.append(tok[:-1])
        else:
            log.append(f"  unparsed NAICS token {tok!r}")
    return out

det["codes"] = det["naics"].apply(expand)
u17 = pd.read_excel(INP / "bea/Use_SUT_Framework_2017_DET.xlsx", sheet_name="2017", header=None)
hdr = u17.iloc[5].astype(str).str.strip().tolist()
vrow = u17[u17.iloc[:, 0].astype(str).str.strip() == "VAPRO"].iloc[0]
va17 = {hdr[i]: pd.to_numeric(vrow.iloc[i], errors="coerce") for i in range(2, len(hdr))}
det["va17"] = det["detail"].map(va17)
log.append(f"BEA detail industries: {len(det)}; with 2017 VAPRO {det.va17.notna().sum()}; with NAICS codes {(det.codes.str.len()>0).sum()}")

# 2017 to 2022 NAICS (Census concordance). The OEWS files of May 2022 and later use 2022 codes and the BEA list
# 2017 codes, so retail, publishing and broadcasting industries have no cell under their 2017 code in those files.
cc = pd.read_excel(INP / "naics/2017_to_2022_NAICS.xlsx", header=None, dtype=str).iloc[3:]
cc = cc[cc[0].fillna("").str.fullmatch(r"\d{6}") & cc[2].fillna("").str.fullmatch(r"\d{6}")]

def codes_2022(codes):
    """The 4-digit 2022 codes that take over any part of the given 2017 codes (2 to 4 digits)."""
    return sorted(set(cc.loc[cells(cc[0], codes), 2].str[:4]))

MEMBERS = {}  # combined nat4d cells and their 4-digit codes, from the cell's title: 5220A1 holds 5221 and 5223

def cells(index, codes):
    """True for each cell whose NAICS code, or one of whose member codes, starts with one of the codes."""
    return [any(m.startswith(c) for m in MEMBERS.get(ix, [ix]) for c in codes) for ix in index]

def find_cells(c4, n4, n3, ns):
    """OEWS cells of one BEA detail industry: 4 digits, 3 digits, the same two under the 2022 codes, then the sector."""
    if not c4:
        return n4.iloc[0:0], "none"
    c22 = codes_2022(c4)
    for src, n, codes in (("nat4d", n4, c4), ("nat3d", n3, {c[:3] for c in c4}),
                          ("nat4d, 2022 code", n4, c22), ("nat3d, 2022 code", n3, {c[:3] for c in c22})):
        hit = n[cells(n.index, codes)]
        if not hit.empty:
            return hit, src
    s2 = c4[0][:2]
    sec = {"31": "31-33", "32": "31-33", "33": "31-33", "44": "44-45", "45": "44-45", "48": "48-49", "49": "48-49"}.get(s2, s2)
    hit = ns[[ix.startswith(sec) or ix.startswith(s2) for ix in ns.index]]
    return hit, ("none" if hit.empty else "natsector")

# ---------- OEWS ----------
def read_oews(path):
    d = pd.read_excel(path, dtype={"NAICS": str, "OCC_CODE": str})
    d.columns = [c.upper() for c in d.columns]
    for c in ["NAICS", "OCC_CODE"]:
        d[c] = d[c].astype(str).str.strip().str.replace(r"\.0$", "", regex=True)
    grp = "O_GROUP" if "O_GROUP" in d.columns else "OCC_GROUP"
    d = d[d[grp].astype(str).str.lower() == "detailed"].copy()
    for c in ["TOT_EMP", "A_MEAN", "H_MEAN"]:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    for ix, t in d.drop_duplicates("NAICS").set_index("NAICS")["NAICS_TITLE"].items():
        if re.fullmatch(r"\d{4}A\d", ix):
            MEMBERS[ix] = re.findall(r"\b\d{4}\b", t)
            assert MEMBERS[ix], (ix, t)
    d["A"] = d["A_MEAN"].fillna(d["H_MEAN"] * 2080)
    d["wb"] = d["TOT_EMP"] * d["A"]
    return d[["NAICS", "OCC_CODE", "TOT_EMP", "wb"]]

for y in YEARS:
    files = {k: INP / f"oews/{y}/{k}_M{y}_dl.xlsx" for k in ["nat4d", "nat3d", "natsector"]}
    o = {k: read_oews(p) for k, p in files.items()}
    for wk, oc in occ.items():
        res_cells = {}
        cov = []
        for k, d in o.items():
            m = d.merge(oc, left_on="OCC_CODE", right_index=True, how="left")
            tot = m.groupby("NAICS")["wb"].sum()
            mm = m[m["b"].notna() & m["wb"].notna()]
            cov.append(f"{k}: wage bill matched to an exposure {mm.wb.sum()/m.wb.sum():.3f}")
            agg = mm.groupby("NAICS").apply(lambda x: pd.Series({
                "wb": x.wb.sum(), **{c: np.average(x[c], weights=x.wb) for c in ["b", "g", "a1", "a2", "a3", "a5"]}}),
                include_groups=False)
            res_cells[k] = agg
        n4, n3, ns = res_cells["nat4d"], res_cells["nat3d"], res_cells["natsector"]
        rows, fall = [], {"nat4d": 0, "nat3d": 0, "nat4d, 2022 code": 0, "nat3d, 2022 code": 0, "natsector": 0, "none": 0}
        for _, r in det.iterrows():
            c4 = sorted({c[:4] for c in r.codes if len(c) >= 4} | {c for c in r.codes if len(c) in (2, 3)})
            hit, src = find_cells(c4, n4, n3, ns)
            if hit.empty:
                fall["none"] += 1
                continue
            fall[src] += 1
            rows.append({"detail": r.detail, "summary": r.summary, "va17": r.va17, "src": src,
                         **{c: np.average(hit[c], weights=hit.wb) for c in ["b", "g", "a1", "a2", "a3", "a5"]}})
        dd = pd.DataFrame(rows)
        dd = dd[dd.va17.notna()]
        neg = dd[dd.va17 <= 0]
        dd = dd[dd.va17 > 0]
        summ = dd.groupby("summary").apply(lambda x: pd.Series({
            "n_detail": len(x), "va17": x.va17.sum(), **{c: np.average(x[c], weights=x.va17) for c in ["b", "g", "a1", "a2", "a3", "a5"]}}),
            include_groups=False)
        summ.to_csv(OUT / f"exposure_sector_{y}_{wk}.csv", float_format="%.6f")
        dd.to_csv(OUT / f"exposure_detail_{y}_{wk}.csv", index=False, float_format="%.6f")
        log.append(f"OEWS {y} {wk}: " + "; ".join(cov) + f"; detail industries by source {fall}; dropped with VA <= 0: {list(neg.detail)}; summary industries {len(summ)}")

(OUT / "exposure_coverage.txt").write_text("\n".join(log) + "\n")
print("\n".join(log))
