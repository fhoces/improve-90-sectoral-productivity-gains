"""Diagnostic (nothing here is adopted): Table 2 under every cell of the exposure grid, to show how much the
verdict of each reading rests on the cell the gate froze. Writes out/diag_cells.txt."""
import importlib.util
from pathlib import Path
import pandas as pd
W = Path(__file__).resolve().parents[1]; OUT = W / "out"
sp = importlib.util.spec_from_file_location("ad", W / "code/03_adoption.py"); ad = importlib.util.module_from_spec(sp); sp.loader.exec_module(ad)
PAPER = {("a5", .23): .175, ("b", .23): .331, ("g", .23): .527, ("a5", .40): .302, ("b", .40): .570, ("g", .40): .901}
rows = []
for w in ("W1", "W1g"):
    for o in (2019, 2021, 2022, 2023):
        for v in (2022, 2023):
            for k in ("K65", "K66"):
                ad.READ["diag"] = dict(oews=o, w=w, va=v, kept=k); ad.build("diag")
                f = OUT / "adoption_diag.csv"; d = pd.read_csv(f, index_col=0); f.unlink(); chi = d.va / d.va.sum()
                gap = {c: 100 * ((1 + float((chi * .3 * d[c[0]] * c[1] * d.eta).sum())) ** .1 - 1) / p - 1 for c, p in PAPER.items()}
                rows.append(dict(rater="human" if w == "W1" else "GPT-4", oews=o, va=v, kept=k, **{f"{c[0]}_{int(c[1]*100)}": round(100 * g, 1) for c, g in gap.items()},
                                 six=all(abs(g) <= .04 for g in gap.values()), four=all(abs(g) <= .04 for c, g in gap.items() if c[0] != "a5")))
t = pd.DataFrame(rows)
s = "Gap to the paper in percent, by cell of the grid (a5 automation, b baseline, g expanded; adoption 23 or 40 percent)\n" + t.to_string(index=False) + "\n"
for r, x in t.groupby("rater"):
    s += f"{r}: all six within 4 percent in {x.six.sum()} of {len(x)} cells; the four baseline and expanded cells in {x.four.sum()} of {len(x)}\n"
(OUT / "diag_cells.txt").write_text(s); print(s)
