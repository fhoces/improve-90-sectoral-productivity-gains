"""Check that automation rule A5 (the numeric GPT-4 automation score counted only at T3 and above, task mean by O*NET
code, then simple mean by SOC code) reproduces the occupation automation values of Acemoglu's (2024) public package.
Writes out/check_a5_vs_acemoglu.txt."""
from pathlib import Path
import numpy as np, pandas as pd
W = Path(__file__).resolve().parents[1]; INP, OUT = W / "inputs", W / "out"
ac = pd.read_csv(INP / "acemoglu/occ_exposure.csv", index_col=0).set_index("OCC_CODE")
fl = pd.read_csv(INP / "eloundou/full_labelset.tsv", sep="\t"); fl["soc"] = fl["O*NET-SOC Code"].str[:7]
fl["a1"] = fl.gpt4_automation.map({"T0": 0, "T1": .25, "T2": .5, "T3": .75, "T4": 1.0}); fl["a5"] = fl.a1.where(fl.a1 >= 0.75, 0)
out = []
for lab, v in [("task mean by SOC", fl.groupby("soc").a5.mean()),
               ("O*NET mean then SOC", fl.groupby(["soc", "O*NET-SOC Code"]).a5.mean().groupby("soc").mean())]:
    j = ac.join(v.rename("e"), how="inner")
    out.append(f"A5 against Acemoglu occupation automation, {lab}: {len(j)} occupations, exact share {np.isclose(j.automation, j.e).mean():.4f}, max abs diff {(j.automation - j.e).abs().max():.6f}")
(OUT / "check_a5_vs_acemoglu.txt").write_text("\n".join(out) + "\n"); print("\n".join(out))
