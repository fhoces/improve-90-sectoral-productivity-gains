"""Actions 3 and 4: BEA summary value added (VAPRO, Supply-Use framework) for 2022 and 2023, kept sets K65 and K66,
and the exposure gate: value-added-weighted mean exposure for every variant fixed in advance, against the printed
41% (baseline), 67% (expanded) and 22% (automation). Freezes the variant with the smallest largest relative gap to
0.41 and 0.67, then the automation variant closest to 0.22.
Writes out/weights_<year>.csv, out/exposure_grid.csv, out/gate_choice.txt."""
from pathlib import Path
import pandas as pd, numpy as np

W = Path(__file__).resolve().parents[1]
INP, OUT = W / "inputs", W / "out"
GOV = ["GFGD", "GFGN", "GSLG", "GSLE"]
KEPT = {"K65": GOV + ["HS", "ORE"], "K66": GOV + ["HS"]}
TARGET = {"b": 0.41, "g": 0.67, "auto": 0.22}

def va(year):
    u = pd.read_excel(INP / "bea/Use_Tables_Supply-Use_Framework_1997-2023_Summary.xlsx", sheet_name=str(year), header=None)
    codes = u.iloc[5].astype(str).str.strip().tolist()
    row = u[u.iloc[:, 0].astype(str).str.strip() == "VAPRO"].iloc[0]
    s = pd.Series({codes[i]: pd.to_numeric(row.iloc[i], errors="coerce") for i in range(2, len(codes))})
    s = s[[c for c in s.index if not c.startswith(("T0", "F0", "F1"))]]
    assert len(s) == 71, len(s)
    s.to_csv(OUT / f"weights_{year}.csv", header=["vapro_musd"])
    return s

if __name__ == "__main__":
    rows = []
    vas = {y: va(y) for y in (2022, 2023)}
    for oy in (2019, 2021, 2022, 2023):
        for wk in ("W1", "W2", "W1g"):
            e = pd.read_csv(OUT / f"exposure_sector_{oy}_{wk}.csv", index_col=0)
            for vy, v in vas.items():
                for kk, drop in KEPT.items():
                    keep = [c for c in v.index if c not in drop]
                    missing = [c for c in keep if c not in e.index]
                    assert not missing, missing
                    w = v[keep] / v[keep].sum()
                    m = {c: float((w * e.loc[keep, c]).sum()) for c in ["b", "g", "a1", "a2", "a3", "a5"]}
                    rows.append({"oews": oy, "w": wk, "va_year": vy, "kept": kk, "n": len(keep), **m})
    g = pd.DataFrame(rows)
    g["gap_bg"] = np.maximum(abs(g.b / 0.41 - 1), abs(g.g / 0.67 - 1))
    g.to_csv(OUT / "exposure_grid.csv", index=False, float_format="%.4f")
    txt = ""
    for reading, ws in (("human", ("W1", "W2")), ("gpt4", ("W1g",))):
        gg = g[g.w.isin(ws)]
        best = gg.sort_values(["gap_bg", "oews"], ascending=[True, False]).iloc[0]
        autos = {a: abs(best[a] / 0.22 - 1) for a in ("a1", "a2", "a3", "a5")}
        ab = min(autos, key=autos.get)
        e1 = abs(best.b - 0.41) <= 0.03 and abs(best.g - 0.67) <= 0.03
        txt += (f"reading {reading}: frozen OEWS {int(best.oews)}, {best.w}, VA {int(best.va_year)}, {best.kept} ({int(best.n)} sectors); "
                f"baseline {best.b:.4f} (printed 0.41), expanded {best.g:.4f} (printed 0.67), largest relative gap {best.gap_bg:.4f}; "
                f"automation {ab} {best[ab]:.4f} (printed 0.22; others " + ", ".join(f"{a} {best[a]:.4f}" for a in autos) + f"); "
                f"E1 (within 0.03 of 0.41 and 0.67): {'PASS' if e1 else 'FAIL'}; automation within 0.03 of 0.22: {'PASS' if abs(best[ab]-0.22)<=0.03 else 'FAIL'}\n")
    (OUT / "gate_choice.txt").write_text(txt)
    print(g.round(4).to_string()); print(txt)
