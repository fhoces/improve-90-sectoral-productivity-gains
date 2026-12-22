# Aggregate Productivity Gains from AI: a Sectoral Perspective (Filippucci, Gal and Schief): code written from the paper

Working paper revised December 2025. The authors published no code or data. This folder rebuilds the paper's Table 2 (annualized
US TFP gains from AI over ten years, six scenarios) in Python, from public files only. The full account is in
[../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

## Scripts (run in this order, from this folder)

1. `python3 code/01_exposure.py`: AI exposure by occupation (Eloundou and others' public labels), by OEWS industry
   (wage-bill weights) and by BEA summary industry (2017 detail value-added weights), for every variant: OEWS May
   2019, 2021, 2022, 2023; W1 (Eloundou's occupation file, human ratings), W2 (task means, core tasks double),
   W1g (Eloundou's occupation file, GPT-4 ratings); automation A1, A2, A3, A5. Writes `out/exposure_sector_<year>_<W>.csv`,
   `out/exposure_detail_<year>_<W>.csv` and `out/exposure_coverage.txt`. About 2 minutes. This repository keeps only the two
   variants the results rest on (May 2022 with W1g, May 2023 with W1); the script writes all of them.
2. `python3 code/02_weights_gate.py`: BEA summary value added (VAPRO, Supply-Use framework) for 2022 and 2023, sector
   sets K65 and K66, and the exposure gate against the paper's printed 41, 67 and 22 percent. Writes `out/weights_<year>.csv`,
   `out/exposure_grid.csv`, `out/gate_choice.txt` (the frozen cell of each reading).
3. `python3 code/03_adoption.py H` and `python3 code/03_adoption.py G`: sector AI use from the Census BTOS (2024 wording,
   June to September 2024), imputation of agriculture and utilities, eta. Writes `out/adoption_<reading>.csv`,
   `out/btos_sector_2024.csv`, `out/adoption_checks_<reading>.txt`.
4. `python3 test/check_a5.py`: checks that automation rule A5 reproduces Acemoglu's occupation file (writes `out/check_a5_vs_acemoglu.txt`).
5. `python3 code/04_table2.py`: the six cells under both readings, with the annualisation beside it, imputation
   bounds, wrong variants and the sector range. Writes `out/table2.csv` and the whole of `out/checks.txt`.

`test/test_industry_cells.py` recomputes every industry's baseline exposure from the raw files, apart from the code, and compares.
`test/diag_cells.py` runs Table 2 under every cell of the exposure grid (`out/diag_cells.txt`). Nothing in the diagnostics is used by
the chain. Both tests need the output of step 1 for all variants.

## The two readings

The paper does not say whose exposure ratings it used.

- Reading G: the GPT-4 ratings of Eloundou and others, in their public occupation file. They decide the result: only they give the average
  exposure the paper prints (41 and 67 percent). Frozen cell: OEWS 2022, W1g, value added 2023, K65.
- Reading H: the human ratings, in the same file. They were tried first and miss. Frozen cell: OEWS 2023, W1, value added 2022, K66.

Other switches: annualisation is the compound rate of the aggregate ten-year gain (primary); sector-first and linear are reported beside
it. Every choice the paper does not settle is in `out/choices.tsv`.

## Inputs (`inputs/`, with `SOURCES.tsv`: address, date, sha256)

No input file is included. Download them and put them in `inputs/` under the names in `SOURCES.tsv`.

- `eloundou/`: public data of Eloundou and others, https://github.com/openai/GPTs-are-GPTs (data folder): `full_labelset.tsv` and
  `occ_level.csv`.
- `oews/<year>/`: BLS Occupational Employment and Wage Statistics, industry-specific national files (nat4d, nat3d,
  natsector), https://www.bls.gov/oes/special-requests/oesm<YY>in4.zip. The site refuses scripts: download in a browser.
- `bea/`: from BEA `AllTablesSUP.zip` (https://apps.bea.gov/industry/iTables%20Static%20Files/AllTablesSUP.zip), unzip
  `Use_SUT_Framework_2017_DET.xlsx` and `Use_Tables_Supply-Use_Framework_1997-2023_Summary.xlsx` into `inputs/bea/`.
- `btos/eig-20251208/Sector.xlsx`: Census BTOS sector file as downloaded on 2025-12-09. It still carries the 2024 AI question; the
  file Census serves today does not. Kept in the Economic Innovation Group's public ai-btos repository. A third-party copy: a mark
  on the adoption input.
- `naics/2017_to_2022_NAICS.xlsx`: Census concordance of the 2017 and 2022 industry codes,
  https://www.census.gov/naics/concordances/2017_to_2022_NAICS.xlsx.
- `acemoglu/occ_exposure.csv`: from Acemoglu's (2024) public replication package; only a check that rule A5 reproduces
  Acemoglu's automation index.

No input is private. Nothing here is the authors' own file.

## Not done

- The BTOS AI supplement of December 2023 to February 2024, which the paper uses for agriculture, was not fetched;
  agriculture and utilities are imputed by our rule (floored at zero; the paper prints 0.1 point for agriculture).
- Figure 2 (sector gains, a raster on PDF page 19) was not read; only the printed range is checked.
- Section IV of the paper (gains when the mix of sectors changes) is not covered.
