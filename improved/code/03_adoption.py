"""Action 5: sector adoption from the Census Business Trends and Outlook Survey (BTOS), 2024 wording of the AI
question ("producing goods or services"), answer Yes, mean of the non-suppressed biweekly values of periods 202412
to 202419 (June to September 2024), by NAICS sector. Summary industries take their sector's share. Agriculture and
utilities (suppressed) are imputed by an OLS of sector adoption on sector baseline exposure over the other sectors,
with bounds at the lowest and highest other-sector share. eta = share / value-added-weighted mean over the kept set.
Usage: python3 03_adoption.py <reading>   reading H or G (frozen cells in out/gate_choice.txt).
Writes out/adoption_<reading>.csv, out/adoption_checks_<reading>.txt and out/btos_sector_2024.csv."""
import sys
from pathlib import Path
import numpy as np, pandas as pd

W = Path(__file__).resolve().parents[1]
INP, OUT = W / "inputs", W / "out"
READ = {"H": dict(oews=2023, w="W1", va=2022, kept="K66"), "G": dict(oews=2022, w="W1g", va=2023, kept="K65")}
GOV = ["GFGD", "GFGN", "GSLG", "GSLE"]
KEPT = {"K65": GOV + ["HS", "ORE"], "K66": GOV + ["HS"]}
PERIODS = [str(p) for p in range(202412, 202420)]

def btos():
    d = pd.read_excel(INP / "btos/eig-20251208/Sector.xlsx", sheet_name="Response Estimates")
    d.columns = [str(c) for c in d.columns]
    s = d[(d["Question ID"] == 7) & (d["Answer ID"] == 1) & d["Question"].str.contains("producing goods", na=False)]
    s = s.set_index(s["Sector"].astype(str))[PERIODS]
    v = s.apply(lambda col: pd.to_numeric(col.astype(str).str.rstrip("%"), errors="coerce") / 100)
    out = pd.DataFrame({"share": v.mean(axis=1), "n_periods": v.notna().sum(axis=1)})
    out = out[out.index.str.fullmatch(r"\d\d")]
    out.to_csv(OUT / "btos_sector_2024.csv", float_format="%.5f")
    return out

def sector_of(code):
    c = str(code)
    if c in ("GFE",):
        return "48"
    if c in ("HS", "ORE"):
        return "53"
    if c == "4A0":
        return "44"
    two = c[:2]
    return {"32": "31", "33": "31", "45": "44", "49": "48"}.get(two, two)

def build(reading):
    r = READ[reading]
    e = pd.read_csv(OUT / f"exposure_sector_{r['oews']}_{r['w']}.csv", index_col=0)
    va = pd.read_csv(OUT / f"weights_{r['va']}.csv", index_col=0)["vapro_musd"]
    keep = [c for c in va.index if c not in KEPT[r["kept"]]]
    b = btos()
    df = pd.DataFrame({"va": va[keep], "b": e.loc[keep, "b"], "g": e.loc[keep, "g"], "a5": e.loc[keep, "a5"]})
    df["sector"] = [sector_of(c) for c in df.index]
    # sector-level baseline exposure (value-added weighted) for the imputation regression
    sec_e = df.groupby("sector").apply(lambda x: np.average(x.b, weights=x.va), include_groups=False)
    obs = b[b.share.notna()].join(sec_e.rename("e"), how="inner")
    X = np.column_stack([np.ones(len(obs)), obs.e.values])
    coef, *_ = np.linalg.lstsq(X, obs.share.values, rcond=None)
    lo, hi = obs.share.min(), obs.share.max()
    imp = {}
    for s in ("11", "22"):
        imp[s] = max(0.0, float(coef[0] + coef[1] * sec_e[s]))  # a share cannot be negative (agriculture predicts below 0)
    rows = []
    for c, x in df.iterrows():
        s = x.sector
        if s in imp:
            sh, src = imp[s], "imputed (OLS on exposure)"
        else:
            sh, src = b.loc[s, "share"], f"BTOS ({int(b.loc[s, 'n_periods'])} of 8 periods)"
        rows.append({"code": c, "sector": s, "share": sh, "src": src})
    a = pd.DataFrame(rows).set_index("code")
    df = df.join(a[["share", "src"]])
    for tag, vals in (("", imp), ("_lo", {k: lo for k in imp}), ("_hi", {k: hi for k in imp})):
        sh = df["share"].copy()
        for s, v in vals.items():
            sh[df.sector == s] = v
        df["share" + tag] = sh
        chi = df.va / df.va.sum()
        df["eta" + tag] = sh / float((chi * sh).sum())
    df.to_csv(OUT / f"adoption_{reading}.csv", float_format="%.6f")
    info = (f"reading {reading}: OLS share = {coef[0]:.4f} + {coef[1]:.4f} x exposure over {len(obs)} sectors; "
            f"imputed agriculture {imp['11']:.4f}, utilities {imp['22']:.4f}; bounds {lo:.4f} to {hi:.4f}; "
            f"value-added-weighted mean share {float((df.va/df.va.sum()*df.share).sum()):.4f}")
    return b, info

if __name__ == "__main__":
    b, info = build(sys.argv[1])
    chk = (f"BTOS Information (51) {b.loc['51','share']*100:.2f} percent (paper 18; within 1.5 points: "
           f"{'PASS' if abs(b.loc['51','share']*100-18)<=1.5 else 'FAIL'}); Transportation (48) {b.loc['48','share']*100:.2f} "
           f"(paper 1.5; within 1 point: {'PASS' if abs(b.loc['48','share']*100-1.5)<=1 else 'FAIL'})")
    print(b.round(4).to_string()); print(chk); print(info)
    (OUT / f"adoption_checks_{sys.argv[1]}.txt").write_text(chk + "\n" + info + "\n")
