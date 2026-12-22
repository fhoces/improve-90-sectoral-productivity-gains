"""Action 6: Table 2 of the paper (annualized TFP gains from AI over ten years, US, percentage points), six cells,
under reading H (human labels) and reading G (GPT-4 ratings). Sector gain over ten years g_j = 0.30 x e_j x C x
eta_j (equations 2 and 3); aggregate G = sum of value-added share x g_j (equation 1); annual = 100 x ((1 + G)^(1/10)
- 1) (primary). Beside it: sector gains annualised first then averaged; imputation bounds; wrong variants (uniform
adoption eta = 1, linear annualisation, unweighted mean over sectors). Writes out/table2.csv and out/checks.txt."""
from pathlib import Path
import numpy as np, pandas as pd

W = Path(__file__).resolve().parents[1]
OUT = W / "out"
PI = 0.30
PAPER = {("a5", 0.23): 0.175, ("b", 0.23): 0.331, ("g", 0.23): 0.527,
         ("a5", 0.40): 0.302, ("b", 0.40): 0.570, ("g", 0.40): 0.901}
NAME = {"a5": "automation", "b": "baseline", "g": "expanded"}
R2 = {("b", 0.23), ("g", 0.23), ("b", 0.40), ("g", 0.40)}

def comp(G):
    return 100 * ((1 + G) ** 0.1 - 1)

rows = []
for reading in ("H", "G"):
    d = pd.read_csv(OUT / f"adoption_{reading}.csv", index_col=0)
    chi = d.va / d.va.sum()
    for (ex, C), paper in PAPER.items():
        r = {"reading": reading, "exposure": NAME[ex], "C": C, "paper": paper}
        g = PI * d[ex] * C * d["eta"]
        r["ours"] = comp(float((chi * g).sum()))
        r["sector_first"] = float((chi * comp(g)).sum())
        r["bound_lo"] = comp(float((chi * PI * d[ex] * C * d["eta_lo"]).sum()))
        r["bound_hi"] = comp(float((chi * PI * d[ex] * C * d["eta_hi"]).sum()))
        r["wrong_uniform"] = comp(float((chi * PI * d[ex] * C).sum()))
        r["wrong_linear"] = 10 * float((chi * g).sum())
        r["wrong_unweighted"] = comp(float((PI * d[ex] * C * d["eta"]).mean()))
        r["gap"] = r["ours"] / paper - 1
        r["in_band"] = abs(r["gap"]) <= 0.04
        r["rounds"] = round(r["ours"], 3) == paper
        rows.append(r)
t = pd.DataFrame(rows)
t.to_csv(OUT / "table2.csv", index=False, float_format="%.4f")

lines = ["Checks of the improvement, ours against the paper. Written whole by code/04_table2.py.", "",
         "Exposure gate (printed 41, 67 and 22 percent), from out/gate_choice.txt:"]
lines += (OUT / "gate_choice.txt").read_text().strip().splitlines()
lines += ["", "Automation rule A5 against Acemoglu's package, from out/check_a5_vs_acemoglu.txt (test/check_a5.py):"]
lines += (OUT / "check_a5_vs_acemoglu.txt").read_text().strip().splitlines()
lines += ["", "Adoption (printed: Information 18, Transportation 1.5 percent), from out/adoption_checks_<reading>.txt:"]
for rd in ("H", "G"):
    lines += (OUT / f"adoption_checks_{rd}.txt").read_text().strip().splitlines()
lines += ["", "Sector range at 40 percent adoption, annualised per sector (paper: 0.1 point in manual intensive activities",
          "to about 3 points in knowledge intensive services, PDF p. 18; introduction 0.1 to 0.2 and 2 to 2.8, PDF p. 4):"]
for rd in ("H", "G"):
    d = pd.read_csv(OUT / f"adoption_{rd}.csv", index_col=0)
    for ex in ("b", "g"):
        sg = comp(PI * d[ex] * 0.40 * d["eta"])
        lo3 = ", ".join(f"{k} {v:.2f}" for k, v in sg.nsmallest(3).items())
        hi3 = ", ".join(f"{k} {v:.2f}" for k, v in sg.nlargest(3).items())
        lines.append(f"  reading {rd} {NAME[ex]:9s}: lowest {lo3}; highest {hi3}")
lines += ["  (111CA farms and 113FF forestry and fishing take the agriculture imputation, floored at 0; the paper prints 0.1 for manual intensive activities)", ""]
lines += ["Table 2 (PDF page 18), ours against the paper; match rule R1: all six cells within 4 percent in levels; R2: the four",
         "cells behind the abstract's 0.3 to 0.9 (baseline and expanded) within 4 percent. Compound annualisation of the aggregate.", ""]
for reading in ("H", "G"):
    tt = t[t.reading == reading]
    lines.append(f"reading {reading} ({'human labels, tried first' if reading=='H' else 'GPT-4 ratings, tried after the human labels missed the printed exposure'}):")
    for _, r in tt.iterrows():
        lines.append(f"  {r.exposure:10s} C={r.C:.2f}  ours {r.ours:.3f}  paper {r.paper:.3f}  gap {100*r.gap:+.1f}%  "
                     f"{'MATCH' if r.in_band else 'MISS'}; rounds to printed: {'yes' if r.rounds else 'no'}; "
                     f"sector-first {r.sector_first:.3f}; imputation bounds {r.bound_lo:.3f} to {r.bound_hi:.3f}; "
                     f"wrong variants: uniform adoption {r.wrong_uniform:.3f}, linear {r.wrong_linear:.3f}, unweighted {r.wrong_unweighted:.3f}")
    r1 = tt.in_band.all()
    r2 = tt[[(k, c) in {(NAME[a], b) for a, b in R2} for k, c in zip(tt.exposure, tt.C)]].in_band.all()
    sf = (abs(tt.sector_first / tt.paper - 1) <= 0.04).all()
    uni = (tt.wrong_uniform / tt.paper - 1)
    lines.append(f"  uniform adoption gap, reading {reading}: {100*uni.min():.1f} to {100*uni.max():.1f} percent")
    bl = tt[[(k, c) in {(NAME[a], b) for a, b in R2} for k, c in zip(tt.exposure, tt.C)]]
    lines.append(f"  R2 at the imputation bounds, reading {reading}: lower bound {'MATCH' if (abs(bl.bound_lo/bl.paper-1)<=0.04).all() else 'MISS'}, "
                 f"upper bound {'MATCH' if (abs(bl.bound_hi/bl.paper-1)<=0.04).all() else 'MISS'}")
    lines.append(f"  verdict reading {reading}: R1 {'MATCH' if r1 else 'MISS'}; R2 {'MATCH' if r2 else 'MISS'}; "
                 f"with sector-first annualisation all six in band: {'yes' if sf else 'no'}; "
                 f"uniform adoption outside the band in all six: {'yes' if (abs(tt.wrong_uniform/tt.paper-1)>0.04).all() else 'no'}")
    lines.append("")
txt = "\n".join(lines)
(OUT / "checks.txt").write_text(txt + "\n")
print(txt)
