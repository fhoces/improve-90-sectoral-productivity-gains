# Improvement report: Aggregate Productivity Gains from Artificial Intelligence: a Sectoral Perspective

| | |
|---|---|
| Study | Aggregate Productivity Gains from Artificial Intelligence: a Sectoral Perspective |
| Authors | Francesco Filippucci, Peter Gal and Matthias Schief, 2025 (a shorter edition is in AEA Papers and Proceedings 116, 2026, https://doi.org/10.1257/pandp.20261035) |
| Version used | Working paper on SSRN, revision of December 2025, 51 pages |
| Census score before | 3 of 7: method described in detail; no code or data published |
| Census score after | 7 of 7: code written by the census project gives all six cells of Table 2 within 3 percent with the GPT-4 ratings; marks "our code; GPT-4 ratings, tried after people's ratings missed". The project lead ruled on 21 December 2026 that the GPT-4 ratings decide, because only they give the average exposure the paper prints (41 and 67 percent). The level was 6 until 25 December 2026. It is 7 since then, because the rule changed: the saved answers of a model count as raw data |
| Date | 18 December 2026 (searches, code, checks); 21 December 2026 (second check, two corrections, this report) |
| Done by | Claude Opus 5.5 (searches, plan, code and checks) and Claude Opus 5.6 (second check, corrections, report), under the census project's improvement protocol |
| Cost | 16.04 dollars at API list prices: 12.57 for the plan, code and checks of 18 December and 3.47 for the second check |

## 1. Summary
The paper estimates that AI could add 0.3 to 0.9 percentage points a year to US productivity growth over ten years. The
authors published no code or data. This work adds Python code that rebuilds the main table (Table 2, six cells) from
public files. The paper does not say whose ratings of exposure to AI it used.

People's ratings were tried first, and they miss. The average exposure comes out at 36.4 and 56.5 percent where the paper prints 41
and 67, and five of the six cells of Table 2 miss: the four behind the 0.3 to 0.9 range come out 13 to 15 percent low, and one
automation cell is 4.2 percent low. Only one cell (automation, 40 percent adoption, 4.0 percent low) is inside the band. The
GPT-4 ratings, in the same public file, were tried next. They give average exposure of 41.3 and 67.3 percent and all six cells
within 3 percent of the printed ones.

The project lead ruled on 21 December 2026 that the GPT-4 ratings decide, because only they give the average exposure the paper
prints. The level was first set at 6 and not 7, because the ratings were seen as processed data. On 25 December 2026 the project lead
settled a general rule: the answers of a model, as they were saved and published, count as raw data, and a rating that GPT-4 gave is such an
answer. So the level is now 7. The rule changed. The code and the numbers did not.

| Table 2, points a year | Paper | GPT-4 ratings | Gap | People's ratings, tried first | Gap |
|---|---|---|---|---|---|
| Adoption 23%, automation | 0.175 | 0.170 | -2.9% | 0.168 | -4.2% |
| Adoption 23%, baseline | 0.331 | 0.329 | -0.5% | 0.289 | -12.7% |
| Adoption 23%, expanded | 0.527 | 0.527 | 0.0% | 0.447 | -15.1% |
| Adoption 40%, automation | 0.302 | 0.294 | -2.7% | 0.290 | -4.0% |
| Adoption 40%, baseline | 0.570 | 0.567 | -0.6% | 0.498 | -12.7% |
| Adoption 40%, expanded | 0.901 | 0.901 | 0.0% | 0.767 | -14.9% |

The automation rows use the same GPT-4 automation index in both cases. They differ because the data years and the
sector weights were chosen separately for each set of ratings.

## 2. What the authors published
The paper, slides, the AEA edition and its Supplemental Appendix. No code or data. Places searched on 18 December 2026:

- GitHub (title, authors, topic, and the authors' accounts): nothing for this paper.
- OSF, Harvard Dataverse and Zenodo: no deposit for this paper.
- The three authors' web pages: slides, preprint or DOI only.
- The AEA article page: the appendix and disclosure statements, no replication package.
- openICPSR and the OECD topic page: not searched, the sites refused the script. The OECD page's US spreadsheet was opened
  in a browser on 15 December 2026. It belongs to the authors' 2024 paper. Its G7 spreadsheet belongs to a third paper.

## 3. What was improved
All in `code/`, run in this order.

- `01_exposure.py`: exposure to AI by occupation (public ratings of Eloundou and others), by industry (wage-bill weights
  from BLS data) and by BEA industry.
- `02_weights_gate.py`: value added by industry, and the choice of data years. The paper does not state the years. The
  code takes the combination whose average exposure is closest to the printed 41 and 67 percent. It does not look at Table 2.
- `03_adoption.py`: AI use by sector from the Census business survey, June to September 2024.
- `04_table2.py`: the six cells of Table 2 (equations 1 to 3 of the paper).

## 4. How it was checked
All checks were run by the census project's agents. A cell matches when it is within 4 percent of the printed one.

- **Second run, unchanged code: passed.** On 21 December every output of 18 December came back identical.
- **Two errors found and corrected on 21 December, both in the industry lookup.** They were found by listing industries
  that had lost their own data, after the first Table 2 result was known. They moved the GPT-4 result toward the paper.
  - BLS publishes some industries in joint cells. The code passed over these. 63 industries took a coarser average, and
    three used only part of their data. Commercial banks took the figure of the central bank.
  - BLS files from May 2022 use new industry codes. 13 industries in retail, publishing and broadcasting took the average
    of their whole sector.
  - Effect with GPT-4 ratings: the automation cells went from 5 percent low (0.166 and 0.286) to 3 percent low, inside
    the 4 percent band. The other four went from 0.327, 0.524, 0.563 and 0.896 to the values above. With people's ratings no
    cell moved by more than 0.002. The rule for data years, unchanged, now picks May 2023 instead of May 2021 for
    people's ratings.
- **Industry lookup, recomputed by separate code: passed** for the three files tested (May 2021, 2022 and 2023). The
  outputs of 18 December fail this test (`test/test_industry_cells.py`).
- **Average exposure** (printed 41, 67 and 22 percent): passed with GPT-4 ratings (41.3, 67.3, 21.9). **Failed with people's
  ratings, which were tried first** (36.4, 56.5, 21.7): the first two are 4.6 and 10.5 points below the printed ones.
- **AI use by sector: passed.** Information 18.1 percent (printed 18), Transportation 1.4 (printed 1.5).
- **Automation index: passed.** The rule gives the 798 occupation values of Acemoglu (2024), whose definition the paper
  follows, with no difference.
- **Table 2, all six cells: passed with GPT-4 ratings, failed with people's ratings.** With GPT-4 ratings all six cells are within
  3 percent (largest gap 2.9 percent). With people's ratings, tried first, one of six is inside the 4 percent band (4.0 percent
  low) and five miss: 4.2, 12.7, 15.1, 12.7 and 14.9 percent low. The same holds for the four baseline and expanded cells alone:
  all four pass with GPT-4 ratings and all four miss with people's ratings.
- **Other data years** (`out/diag_cells.txt`): with GPT-4 ratings all six cells match in 8 of 16 combinations of years and
  sector sets, and the four baseline and expanded cells in 12 of 16. With people's ratings, none of 16.
- **A wrong version fails, as it should.** With the same AI use in every sector, every cell falls 13 percent or more low.
- **Sector range: partly.** The highest sector gains 2.9 points a year with GPT-4 ratings and 2.6 with people's ratings (paper:
  up to about 3, PDF p. 18). Agriculture comes out at 0, where the paper gives 0.1.

## 5. What it does not do
- It does not show which ratings the authors used, and the paper does not say. The GPT-4 ratings decide here, because only
  they give the printed 41 and 67 percent. Two other papers by overlapping authors say they use people's ratings ("Miracle or
  Myth?", OECD, PDF p. 58, and the G7 paper, OECD Artificial Intelligence Papers No. 41, PDF p. 33). The GPT-4 ratings were tried
  only after people's ratings missed the printed exposure, so the choice was made after seeing the miss.
- It does not cover Section IV, where the authors let the mix of sectors change.
- It does not reproduce Figure 2, the gains by sector.
- It was not compared with any file of the authors. None is public.

## 6. Choices the paper does not state
All 29 choices, stated or not, are in `out/choices.tsv`, with the page of the paper. The ones that matter most:

- Ratings: both were run. The GPT-4 ratings decide, by the ruling of the project lead (sections 1 and 5). People's ratings run beside them.
- Data years and sector set: chosen on the printed average exposure. GPT-4 ratings: BLS May 2022, value added 2023, 65
  sectors. People's ratings: BLS May 2023, value added 2022, 66 sectors.
- Agriculture and utilities: the survey does not publish them. The paper estimates utilities from the link between AI use
  and exposure, and takes agriculture from a survey supplement. Here both are estimated from that link, with agriculture set
  to 0 because the estimate is negative. If both take the highest value of any sector, the two automation cells with GPT-4
  ratings fall 6 percent low, outside the band. The other four stay inside.
- From ten years to one: compound annual rate. The paper does not state it, but the two rows of Table 2 agree with it.

## 7. How to get the data
Everything is public. The repository holds no data. Addresses and checksums are in `inputs/SOURCES.tsv`.

- Exposure ratings: https://github.com/openai/GPTs-are-GPTs, folder `data`.
- BLS wages by industry, May 2019, 2021, 2022 and 2023: https://www.bls.gov/oes/special-requests/oesm22in4.zip and the same
  address with the other years. They were downloaded in a browser.
- BEA industry tables: https://apps.bea.gov/industry/iTables%20Static%20Files/AllTablesSUP.zip.
- Census concordance of industry codes: https://www.census.gov/naics/concordances/2017_to_2022_NAICS.xlsx.
- Census business survey (BTOS), sector file: the file Census serves today no longer has the 2024 question. The one used was
  downloaded in December 2025 and is kept in the Economic Innovation Group's public `ai-btos` repository.
- Acemoglu (2024), occupation file of the public replication package: for one check only.

## 8. How to run it
Python 3.11.11 with pandas 2.2.3, numpy 1.26.4 and openpyxl 3.1.5. Put the files in `inputs/` as `inputs/SOURCES.tsv` lists
them, then run from the folder `improved/`:

```
python3 code/01_exposure.py
python3 code/02_weights_gate.py
python3 code/03_adoption.py H
python3 code/03_adoption.py G
python3 test/check_a5.py
python3 code/04_table2.py
python3 test/test_industry_cells.py
python3 test/diag_cells.py
```

H is the people's ratings and G the GPT-4 ratings. The first script writes its results for every variant of year and rating; the repository keeps the
two used by the results (May 2022 with the GPT-4 ratings, May 2023 with people's ratings). The two tests need all of them, so run the scripts in this order.

## 9. Files
- `README.md` (top): what this is, where to get the original materials, running.
- `improved/`: `README.md`; `code/`, the four scripts; `test/`, the tests and diagnostics; `out/`, the table (`table2.csv`), the checks
  (`checks.txt`), the choices and the values by sector; `inputs/SOURCES.tsv`, the data list. The data files are not included.
