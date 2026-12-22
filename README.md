# Improvement of "Aggregate Productivity Gains from Artificial Intelligence: a Sectoral Perspective" (Filippucci, Gal and Schief)

Working paper on SSRN, revision of December 2025 (a shorter edition is in AEA Papers and Proceedings 116, 2026,
https://doi.org/10.1257/pandp.20261035).

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, that rebuilds the paper's Table 2 from public files. Everything is in `improved/`. It holds none of the authors'
materials and no input data.

## Where to get the original materials

- **The paper**: the working paper on SSRN, and the authors' page https://francescofilippucci.eu/pdf/aggregateGainsFromAI_full.pdf. The AEA
  edition and its Supplemental Appendix: https://doi.org/10.1257/pandp.20261035 and https://www.aeaweb.org/articles/materials/25150.
  The authors published no code and no data.
- **Exposure ratings**: https://github.com/openai/GPTs-are-GPTs, folder `data` (Eloundou and others).
- **BLS wages by industry**, May 2019, 2021, 2022 and 2023: https://www.bls.gov/oes/special-requests/oesm22in4.zip and the same address with
  the other years. Download in a browser.
- **BEA Supply-Use tables**: https://apps.bea.gov/industry/iTables%20Static%20Files/AllTablesSUP.zip.
- **Census concordance of industry codes**: https://www.census.gov/naics/concordances/2017_to_2022_NAICS.xlsx.
- **Census business survey (BTOS), sector file**: the copy of 9 December 2025 in the Economic Innovation Group's public `ai-btos` repository
  (the file Census serves today no longer has the 2024 question).
- **Acemoglu (2024), occupation file of the public replication package**: for one check only.

Addresses and checksums are in `improved/inputs/SOURCES.tsv`.

## Running

Python 3.11 with pandas, numpy and openpyxl, from `improved/`, with the inputs above in `improved/inputs/`:

    python3 code/01_exposure.py
    python3 code/02_weights_gate.py
    python3 code/03_adoption.py H
    python3 code/03_adoption.py G
    python3 test/check_a5.py
    python3 code/04_table2.py
    python3 test/test_industry_cells.py
    python3 test/diag_cells.py

H is the human ratings and G the GPT-4 ratings. About 2 minutes. `improved/README.md` describes each script.
