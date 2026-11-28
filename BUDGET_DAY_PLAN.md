# 2027-28 Scottish Budget: run-up and budget-day plan

Budget publication and statement: Thursday 3 December 2026. Data rules and evidence are in [AUDIT.md](AUDIT.md).

## Products

| # | Product | Contents | Status |
|---|---|---|---|
| 1 | Baseline pack | 2026-27 Autumn Budget Revision at Level 2/3 on the new portfolios; Spending Review 2027-28 plans mapped to the new portfolios; deflators | Data in `audit/`; workbook to build |
| 2 | Level 4 comparison | Reads the 2027-28 Data sheet by header; within-file change, cash and real; new, dropped and renamed lines; ranked cuts and rises | To build; test on 2026-27 |
| 3 | Reconciliation tab | Data sheet vs B.01 by portfolio; line arithmetic; Food Standards Scotland "Level 3 Total" row; duplicate local government grants | Logic in `scripts/audit_level4.py` |
| 4 | Plan vs budget | 2027-28 budget vs Spending Review plan, by new portfolio and Level 2, Spending Review basis | Mapping ready |
| 5 | Funding position | Block grant, income tax net of its block grant adjustment, social security gap, borrowing, reserves, Fiscal Commission reconciliations | To build |
| 6 | Tax calculator | Scottish vs rest-of-UK liability at set salaries; 2026-27 vs 2027-28 rules; property income | To build |
| 7 | Dundee panel | Dundee City Council settlement, NHS Tayside, Scottish Funding Council lines for Dundee institutions | To build |
| 8 | Claims log and reactions tracker | Claim, true in cash / real / per head; organisation, time, stance, quote | Template |

## Days before (28 Nov – 2 Dec)

**Saturday 28 – Sunday 29**
- Freeze the baseline: the 2026-27 Level 4 workbook, the Autumn Budget Revision, the Spending Review and the deflators are already in the repo. Record their hashes.
- Build products 1, 2 and 3 into one workbook. Load the 2026-27 Data sheet as a stand-in for the 2027-28 file.

**Monday 30**
- Dry run: treat the 2026-27 file as if it were the new one. Run the audit and the comparison workbook end to end, and time each step. The target is headline tables within 30 minutes of publication.
- Build products 5 and 6. Load last January's Fiscal Commission forecasts as the comparator for next week's.
- Pre-draft lines for the scenarios the Spending Review implies (see the watch-list).

**Tuesday 1**
- Build products 7 and 8.
- Read the pre-budget committee reports and the Fiscal Commission's pre-budget publications. List each committee ask with a cost, to test on the day.
- Agree roles: download and log; reconcile; analyse; draft; sign-off.

**Wednesday 2**
- Final dry run. Check the manifest has placeholder rows for 2027-28.
- Prepare a list of the URLs to download: the budget document, the Level 4 workbook, the annex tables, the HM Treasury split, COFOG, the outturn comparison, local government tables, carbon assessment, distributional analysis, tax policy documents, and the Fiscal Commission's forecasts.

## Budget day (3 Dec)

**At publication**
1. Download every file. Log the file name, URL, time and hash. Add rows to `manifest.csv` and push so the Action archives them.
2. Check the structure: sheet list, header rows, the comparator label (expect the Autumn Budget Revision), the portfolio count (expect 10 on the new structure) and Data sheet columns.
3. Reconcile: Data sheet against B.01 by portfolio, line arithmetic, duplicated local government grants, mislabelled rows. Do not publish internal figures until this passes.

**First 30 minutes**
4. Headline totals on each basis, labelled.
5. Change by portfolio and Level 2, in cash and real terms, against the comparator column in the file.
6. Plan vs budget: the 2027-28 budget against the Spending Review plan by new portfolio.

**First 2 hours**
7. Level 4 comparison: largest real-terms cuts and rises, new and dropped lines, and the explanation column.
8. Funding position and the Fiscal Commission's forecasts: income tax net position, the social security gap, reconciliations.
9. Tax: proposed rates and bands, any property income rate, and Scottish vs rest-of-UK liabilities.
10. Local government settlement and the Dundee panel.

**Evening**
11. Claims log and reactions tracker.
12. Check gov.scot for corrections. Re-download any changed file and re-run the reconciliation.

## After budget day

| Date | Event |
|---|---|
| 16–17 Dec | Budget Bill introduced and published. Compare against budget-day figures. |
| 21 Jan | Stage 1 debate |
| 5 Feb | Stage 2 amendment deadline |
| 10 Feb | Stage 2 |
| 11 Feb | Scottish Rate Resolution |
| 12 Feb | Stage 3 amendment deadline |

Stage 2 and Stage 3 change the figures. Archive each version as published and keep the budget-day file unchanged.

## Watch-list

### Data traps
1. **Comparator.** The previous-year column will be the 2026-27 Autumn Budget Revision (+£802.4m on the Budget Act), not the budget as passed.
2. **Structure.** Ten portfolios, with energy and external affairs under First Minister. Year-on-year comparisons by portfolio name will break without the translation table.
3. **Double counting.** Local government specific grants counted twice in the Data sheet (£327.3m in 2026-27). Reconcile to B.01 first.
4. **Memo rows.** The portfolio sheets don't add up. Never sum them.
5. **Basis.** The Level 4 total includes non-cash and AME. The Spending Review excludes both, apart from non-domestic rates. Cash authorisation is different again.
6. **Restatement.** Last year's figures are routinely changed. Never compare across files.
7. **Renamed and moved lines.** Each year about 100 lines are new or dropped. Check the "new" and "dropped" lists before reporting a line as cut.
8. **Negative lines.** Income, financial transaction repayments and negative non-cash (student loans) can produce misleading % changes.
9. **The government's % column.** It may be on a different basis or comparator from yours. Recompute it.
10. **Corrections.** The 2026-27 budget (published 13 January 2026) was corrected on 26 January. Record versions.
11. **Deflator vintage.** Use October 2026 (2027-28 inflation 2.12%). Any portfolio below +2.1% cash is a real-terms cut.

### What to check against the Spending Review plan (2027-28, cash, Spending Review basis)
- **Total:** +2.1% cash, about 0.0% real. Any real-terms growth beyond this has to come from new funding or the UK Budget.
- **Justice:** −4.2% cash (−6.2% real). Check whether the cut has been kept, deepened or reversed.
- **DFM, Finance and Local Government**, mostly the local government settlement: −0.4% cash (−2.5% real).
- **Health and Care:** +3.8% cash (+1.6% real). The Spending Review notes that health growth was already reduced after the UK Autumn Budget 2025.
- **Social Justice and Housing:** +5.8%, driven by social security. Compare growth against the social security block grant adjustment.
- **Economy, Tourism and Transport** and **Education, Culture and Gaelic:** +2.2% each (about 0% real). Check whether Enterprise, Trade and Investment is still shown in detail.
- **Climate Action and Rural Affairs**, **First Minister** and **the Crown Office:** real-terms cuts in the plan.
- **£1.5bn efficiency plan:** check whether savings are itemised by portfolio and whether the 2027-28 amount matches the Spending Review.

### Policy items already committed for 2027-28
- Scottish Child Payment premium for under-1s, £40 a week in total.
- Air Departure Tax from April 2027.
- Higher-rate and above income tax thresholds frozen in 2027-28.
- The decision on matching the UK's property income tax rise.
- Council tax bands for properties over £1m from April 2028.
- A9 dualling resource funding in 2027-28.
