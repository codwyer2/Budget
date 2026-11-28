# Comparability audit: Scottish Budget data, 2022-23 to 2026-27

Prepared 28 November 2026 for the 2027-28 Scottish Budget (3 December 2026).
Reproduce with `python scripts/audit_level4.py` and `python scripts/build_crosswalk.py`. Outputs are in `audit/`.

## Sources audited

| Source | File | Structure |
|---|---|---|
| Level 4 workbooks 2022-23 to 2026-27 | `documents/<year>/*level-4*.xlsx` | Old portfolio structures |
| Annex table B.01 (total proposed budget) 2025-26, 2026-27 | `portfolio-chapters-annex-tables-*.xlsx` | Old |
| Autumn Budget Revision 2026-27, published 24 Sep 2026 | `documents/2026-27/scotlands-budget-documents-2026-27-autumn-budget-revision-*.pdf` | **New** (post-May 2026) |
| Scottish Spending Review 2026 | `documents/2026-27/scottish-spending-review-2026.pdf` | Old |
| HM Treasury GDP deflators, October 2026 Budget | `documents/reference/GDP_Deflators_Budget_October_2026_update.xlsx` | n/a |

## Findings

### 1. Stable across all five years
- Six measures per year, all in £m: fiscal resource, non-cash, capital, financial transactions, UK-funded AME, and a total.
- Four levels: Level 1 portfolio, Level 2, Level 3, Level 4 line. There are 554–577 Level 4 lines per year.
- Each line's five measures sum to its total. There are 2 failures in about 2,900 line-years: in the 2026-27 DFMEG sheet, "Regeneration Programmes – Capital Income" and "SPRUCE Income" have −£12m in the wrong column. The two errors net to zero.

### 2. Changes every year
| Item | 2022-23 | 2023-24 | 2024-25 | 2025-26 | 2026-27 |
|---|---|---|---|---|---|
| Portfolio sheets | 9 | 9 | 9 | 10 | 11 |
| Header row | 2 | 3–4 | 3–4 | 2–3 | 3–4 |
| Prior-year comparator | Scottish Budget | Scottish Budget | Scottish Budget | Autumn Budget Revision | Autumn Budget Revision |
| Flat "Data sheet" | No | No | No | Yes, 19 columns | Yes, 22 columns (adds 2024-25 outturn) |

Sheet names are different every year. Parse by column header text, never by sheet name or cell position.

### 3. Portfolio sheets do not add up
The portfolio sheets contain memo rows: local government specific grants shown in the policy portfolio and again under local government, "Net College Resource/Capital" shown alongside gross college lines, and rounding rows.
- 2025-26: 19 rows, £1,452.4m
- 2026-27: 9 rows, £1,024.8m

Summing the portfolio sheets therefore overstates the total. Use the Data sheet, after the check in finding 4.

### 4. The 2026-27 Data sheet double-counts £327.3m
The Data sheet's Level 1 totals were checked against annex table B.01.

| | Data sheet | B.01 | Difference |
|---|---|---|---|
| 2025-26 total | £63,524.8m | £63,524.8m | 0.0 |
| 2026-27 total | £68,334.7m | £68,007.4m | **+327.3** |

The 2026-27 difference breaks down as Education and Skills +120.0, Justice +86.4, Housing +92.2, Finance and Local Government +21.2, Transport +8.1 and DFMEG −0.8.

- **£298.6m traces exactly to three local government specific grants:** Raising Attainment (£120.0m), Criminal Justice Social Work (£86.4m) and the Transfer of Management of Development Funding (£92.2m). Each is listed in the policy portfolio and also sits within Finance and Local Government's "Specific Resource/Capital Grants" (£370.1m).
- **The remaining £28.7m** (Finance and Local Government, Transport, DFMEG) is partly the same kind of grant and is not fully traced.
- **In 2025-26** these grant lines appeared only as memo rows in the portfolio sheets, not in the Data sheet, which is why 2025-26 reconciles.
- **Scope:** this is a presentation issue in a supporting spreadsheet. The Budget Act, annex table B.01, the Autumn Budget Revision and the annual accounts each count the money once.

**Rule:** reconcile the Data sheet to B.01 by portfolio before using it.

### 5. Previous years are restated
Each workbook's previous-year column differs from the figure that same year was published with. Lines are matched on Level 3 and Level 4 name.

| Comparison | Matched lines | Restated | Gross £m | Net £m |
|---|---|---|---|---|
| 2022-23 published → 2023-24 file | 488 | 32 | 219 | +194 |
| 2023-24 → 2024-25 | 475 | 125 | 2,427 | −47 |
| 2024-25 → 2025-26 | 463 | 203 | 3,892 | +830 |
| 2025-26 → 2026-27 | 493 | 240 | 5,594 | +2,549 |

The largest single restatement is the General Revenue Grant for 2025-26: £9,458.4m as published, £10,876.2m in the 2026-27 file, +£1,417.8m. This rises from 2025-26 because the comparator changed to the Autumn Budget Revision.

**Rule:** for year-on-year change, use the previous-year column inside the new file. Never subtract last year's published figure from this year's.

### 6. Line names
- **Matching across years.** Consecutive years match on Level 3 + Level 4 name for 88–95% of value. Roughly 100 lines are new or dropped each year (`audit/06_line_breaks_new_dropped.csv`).
- **Duplicate names within a year.** "Other spend" appears 9 times in 2026-27 and "Depreciation" 5 times. Use Level 1 + Level 3 + Level 4 as the key.
- **Inconsistent text.** About 30 names per year have leading or trailing spaces, about 16 use non-ASCII apostrophes, and 3 have double spaces.
- **Labelling errors.** Level 1 is spelt "Cimate Action and Energy" in the 2026-27 Data sheet. Food Standards Scotland's only line is labelled "Level 3 Total" in the Data sheet, which a filter excluding "Total" rows will silently drop (£24.8m).

### 7. Totals use incompatible bases (2026-27)
| Measure | £m | Coverage |
|---|---|---|
| Budget document total, B.01 "Total Scotland" (as amended at Stage 2) | 68,007.4 | All measures, including non-cash and UK-funded AME |
| Budget Act "Total Scottish Budget" (Autumn Budget Revision starting point) | 67,655.2 | Expenditure limit + AME + other expenditure |
| After the Autumn Budget Revision | 68,457.6 | +£802.4m in-year |
| Spending Review "Total Scotland" | 61,676 | Fiscal resource + capital + financial transactions + local government non-domestic rates |
| Overall cash authorisation, Scottish Administration | 63,371.9 | Cash |

The £352.2m gap between B.01 and the Budget Act total is not explained in the documents reviewed. Choose one basis per comparison and label it.

### 8. Portfolio structure: the government's own translation table
After the election the Autumn Budget Revision uses 10 portfolios: the 8 cabinet portfolios, plus First Minister and the Crown Office and Procurator Fiscal Service. Page 5 translates the 2026-27 budget structure into the new one. The splits are:

| Old portfolio | New destination (Budget Act basis, £m) |
|---|---|
| Finance and Local Government | DFM, Finance and Local Government 14,799.6; Public Service Reform 99.3 |
| DFM, Economy and Gaelic | Economy, Tourism and Transport 1,178.5; DFM, Finance and Local Government 163.5; Education, Culture and Gaelic 36.9 |
| Housing | Social Justice and Housing 966.6; First Minister 325.6 (Energy Efficiency and Decarbonisation) |
| Climate Action and Energy | Climate Action and Rural Affairs 294.7; First Minister 158.4; Economy, Tourism and Transport 15.9 |
| Constitution, External Affairs and Culture | Education, Culture and Gaelic 323.1; First Minister 34.5 |
| Social Justice / Justice | Migration Strategy 2.8 → Economy, Tourism and Transport; Veterans 1.2 → First Minister |

The First Minister portfolio covers External Affairs, Veterans, Energy Transitions, Offshore Wind and Energy Efficiency and Decarbonisation.

The revision omits a detailed schedule for Enterprise, Trade and Investment (£437.3m). The line appears only in the Economy, Tourism and Transport summary table.

### 9. Crosswalk from 2026-27 Level 4 to the new portfolios
`audit/crosswalk_2026-27_level4_to_new_portfolios.csv` maps all 579 Level 4 lines. The 8 unmatched lines are all £0 (legacy EU funds). Bodies listed outside the portfolios in the revision (Scottish Courts and Tribunals Service, National Records of Scotland, Food Standards Scotland, Registers of Scotland, Revenue Scotland, Scottish Fiscal Commission, Consumer Scotland, Scottish Housing Regulator, Office of the Scottish Charity Regulator, Environmental Standards Scotland, Scottish Parliament, Audit Scotland) are flagged as separate bodies.

**Validation:** the crosswalk reproduces every split in the translation table exactly: 158.4, 34.5, 325.6, 15.9, 966.6, 163.5 and 36.9. Differences on single-destination portfolios are basis effects, because the Level 4 file includes non-cash and AME (see `audit/crosswalk_check_old_x_new.csv`).

### 10. Spending Review plans for 2027-28, mapped to the new portfolios
These are 102 Level 2 rows parsed from the Spending Review. Totals reconcile to the published £61,510.6m, £62,805.6m and £64,397.1m. The table is on the Spending Review basis, with real terms at the October 2026 GDP deflator (2027-28: +2.12%).

| New portfolio | 2026-27 £m | 2027-28 plan £m | Cash | Real |
|---|---|---|---|---|
| Health and Care | 21,951.8 | 22,786.3 | +3.8% | +1.6% |
| Deputy First Minister, Finance and Local Government | 15,190.9 | 15,129.5 | -0.4% | -2.5% |
| Social Justice and Housing | 8,898.7 | 9,412.5 | +5.8% | +3.6% |
| Economy, Tourism and Transport | 5,120.3 | 5,235.5 | +2.2% | +0.1% |
| Education, Culture and Gaelic | 3,911.6 | 3,997.9 | +2.2% | +0.1% |
| Justice | 4,061.1 | 3,890.9 | -4.2% | -6.2% |
| Climate Action and Rural Affairs | 1,385.1 | 1,394.0 | +0.6% | -1.4% |
| First Minister | 518.1 | 525.7 | +1.5% | -0.6% |
| Crown Office and Procurator Fiscal Service | 248.6 | 246.8 | -0.7% | -2.8% |
| Public Service Reform | 37.5 | 6.9 | -81.6% | -82.0% |
| SPLIT: DFM Finance and LG / Public Service Reform | 75.2 | 67.3 | -10.5% | -12.4% |
| (separate body) | 111.7 | 112.3 | +0.5% | -1.5% |
| Total (Scottish Government, SSR basis) | 61,510.6 | 62,805.6 | +2.1% | -0.0% |

Caveats:
- The Spending Review's 2026-27 column is the budget as introduced in January 2026. The 2027-28 Budget will compare against the Autumn Budget Revision, which is £802.4m higher in total. A 2027-28 figure equal to the plan will therefore show a smaller increase than the table implies.
- The Spending Review "Finance" Level 2 line splits between DFM, Finance and Local Government and Public Service Reform. The revision moves Procurement Shared Services and the Scottish Government Capital Project to Public Service Reform.
- Public Service Reform's fall reflects Governance and Reform dropping from £34.9m to £4.7m in the plan.

### 11. Deflators
The October 2026 vintage uses 2025-26 = 100 and gives forecast years only as % change. The derived index is 2026-27 102.633, 2027-28 104.808 and 2028-29 106.862. Use the same vintage throughout, and check which vintage the budget document itself uses.

### 12. Published corrections
The 2026-27 budget had an erratum on 26 January 2026. It corrected the budget document, the Level 4 workbooks, the HM Treasury split and the outturn comparison, including the Justice % change. A further update on 6 March 2026 renamed the Level 4 workbook "as amended at Stage 2". Budget-day files can therefore change after publication: record the download time of every file.

## Comparability rules

1. Year-on-year change: use the comparator column inside the 2027-28 file. Its baseline will be the 2026-27 Autumn Budget Revision on the new structure.
2. Totals: use the Data sheet only after it reconciles to B.01 by portfolio. Remove any double-counted local government grants.
3. Never sum the portfolio sheets.
4. Spending Review comparison: map 2027-28 budget lines to Level 2, compare on the Spending Review basis (exclude non-cash and AME except local government non-domestic rates), and use the new-structure mapping in `audit/ssr_2026_level2_plans.csv`.
5. Multi-year series (more than two years): use the outturn comparison tables, or the crosswalk. Do not splice files.
6. Real terms: HMT GDP deflator, October 2026 vintage, unless the budget document states another.
7. Line key: Level 1 + Level 3 + Level 4, with names cleaned up (whitespace collapsed, apostrophes standardised, lowercase).
