# Scottish Budget archive

Budget documents for the Scottish Parliament since devolution: every Budget (Scotland) Act (2000–2026) and the Scottish Executive/Government budget publication for each year where a public copy was found.

## Contents

- `manifest.csv` — source list (financial year, type, title, URL, kind).
- `scripts/fetch_budgets.py` — downloads each entry into `documents/<financial_year>/`. For `kind=page` entries it downloads every PDF/spreadsheet linked from the page.
- `.github/workflows/fetch-budgets.yml` — runs the script on GitHub and commits the results. Trigger manually from Actions → *Fetch Scottish budget documents* → Run workflow; it also runs when the manifest changes.
- `documents/download_log.csv` — per-URL outcome of the last run.

## Coverage

| Financial year | Type | Document |
|---|---|---|
| 2000-01 | Budget (Scotland) Act | [Budget (Scotland) Act 2000 (2000 asp 2)](https://www.legislation.gov.uk/asp/2000/2/pdfs/asp_20000002_en.pdf) |
| 2001-02 | Budget (Scotland) Act | [Budget (Scotland) Act 2001 (2001 asp 4)](https://www.legislation.gov.uk/asp/2001/4/pdfs/asp_20010004_en.pdf) |
| 2002-03 | Budget (Scotland) Act | [Budget (Scotland) Act 2002 (2002 asp 7)](https://www.legislation.gov.uk/asp/2002/7/pdfs/asp_20020007_en.pdf) |
| 2003-04 | Budget (Scotland) Act | [Budget (Scotland) Act 2003 (2003 asp 6)](https://www.legislation.gov.uk/asp/2003/6/pdfs/asp_20030006_en.pdf) |
| 2003-06 | Spending proposals | [Building a Better Scotland: Spending Proposals 2003-2006](https://lx.iriss.org.uk/sites/default/files/resources/096.%20Building%20a%20Better%20Scotland-Spending%20Proposals%202003-2006.pdf) |
| 2004-05 | Budget (Scotland) Act | [Budget (Scotland) Act 2004 (2004 asp 2)](https://www.legislation.gov.uk/asp/2004/2/pdfs/asp_20040002_en.pdf) |
| 2005-06 | Budget (Scotland) Act | [Budget (Scotland) Act 2005 (2005 asp 4)](https://www.legislation.gov.uk/asp/2005/4/pdfs/asp_20050004_en.pdf) |
| 2005-08 | Spending proposals | [Building a Better Scotland: Spending Proposals 2005-2008 (legacy URL)](http://www.scotland.gov.uk/library5/enterprise/babs-00.asp) |
| 2006-07 | Budget (Scotland) Act | [Budget (Scotland) Act 2006 (2006 asp 5)](https://www.legislation.gov.uk/asp/2006/5/pdfs/asp_20060005_en.pdf) |
| 2007-08 | Budget (Scotland) Act | [Budget (Scotland) Act 2007 (2007 asp 9)](https://www.legislation.gov.uk/asp/2007/9/pdfs/asp_20070009_en.pdf) |
| 2008-09 | Budget (Scotland) Act | [Budget (Scotland) Act 2008 (2008 asp 2)](https://www.legislation.gov.uk/asp/2008/2/pdfs/asp_20080002_en.pdf) |
| 2008-09 | Draft Budget | [Scottish Spending Review 2007 and Draft Budget 2008-09 (legacy URL)](http://www.scotland.gov.uk/Publications/2007/11/13092240/0) |
| 2009-10 | Budget (Scotland) Act | [Budget (Scotland) Act 2009 (2009 asp 2)](https://www.legislation.gov.uk/asp/2009/2/pdfs/asp_20090002_en.pdf) |
| 2010-11 | Budget (Scotland) Act | [Budget (Scotland) Act 2010 (2010 asp 4)](https://www.legislation.gov.uk/asp/2010/4/pdfs/asp_20100004_en.pdf) |
| 2010-11 | Draft Budget | [Scottish Budget: Draft Budget 2010-11](https://archive2015.transform.scot/www.gov.scot/Resource/Doc/284860/0086518.pdf) |
| 2011-12 | Budget (Scotland) Act | [Budget (Scotland) Act 2011 (2011 asp 4)](https://www.legislation.gov.uk/asp/2011/4/pdfs/asp_20110004_en.pdf) |
| 2011-12 | Draft Budget | [Scotland's Spending Plans and Draft Budget 2011-12](https://archive2015.transform.scot/www.gov.scot/Resource/Doc/331661/0107923.pdf) |
| 2012-13 | Budget (Scotland) Act | [Budget (Scotland) Act 2012 (2012 asp 2)](https://www.legislation.gov.uk/asp/2012/2/pdfs/asp_20120002_en.pdf) |
| 2012-13 | Draft Budget | [Scottish Spending Review 2011 and Draft Budget 2012-13](https://lx.iriss.org.uk/sites/default/files/resources/0121130.pdf) |
| 2013-14 | Budget (Scotland) Act | [Budget (Scotland) Act 2013 (2013 asp 4)](https://www.legislation.gov.uk/asp/2013/4/pdfs/asp_20130004_en.pdf) |
| 2013-14 | Draft Budget | [Scottish Budget: Draft Budget 2013-14 (legacy URL)](http://www.scotland.gov.uk/Publications/2012/09/7829/0) |
| 2014-15 | Budget (Scotland) Act | [Budget (Scotland) Act 2014 (2014 asp 6)](https://www.legislation.gov.uk/asp/2014/6/pdfs/asp_20140006_en.pdf) |
| 2014-15 | Draft Budget | [Scottish Budget: Draft Budget 2014-15 (legacy URL)](http://www.scotland.gov.uk/Resource/0043/00433802.pdf) |
| 2015-16 | Budget (Scotland) Act | [Budget (Scotland) Act 2015 (2015 asp 2)](https://www.legislation.gov.uk/asp/2015/2/pdfs/asp_20150002_en.pdf) |
| 2015-16 | Draft Budget | [Scottish Budget: Draft Budget 2015-16](https://dera.ioe.ac.uk/id/eprint/21090/1/00460440.pdf) |
| 2016-17 | Budget (Scotland) Act | [Budget (Scotland) Act 2016 (2016 asp 12)](https://www.legislation.gov.uk/asp/2016/12/pdfs/asp_20160012_en.pdf) |
| 2016-17 | Draft Budget | [Scotland's Spending Plans and Draft Budget 2016-17](https://dera.ioe.ac.uk/id/eprint/25101/1/00491140.pdf) |
| 2017-18 | Budget (Scotland) Act | [Budget (Scotland) Act 2017 (2017 asp 1)](https://www.legislation.gov.uk/asp/2017/1/pdfs/asp_20170001_en.pdf) |
| 2017-18 | Draft Budget | [Scotland's Budget: Draft Budget 2017-18](https://www.gov.scot/publications/scotlands-budget-draft-budget-2017-18/documents/) |
| 2018-19 | Budget (Scotland) Act | [Budget (Scotland) Act 2018 (2018 asp 6)](https://www.legislation.gov.uk/asp/2018/6/pdfs/asp_20180006_en.pdf) |
| 2018-19 | Draft Budget | [Scottish Budget: Draft Budget 2018-19](https://www.gov.scot/publications/scottish-budget-draft-budget-2018-19/documents/) |
| 2018-19 | Budget Bill supporting document | [Budget (Scotland) Bill Supporting Document 2018-19](https://dera.ioe.ac.uk/id/eprint/31026/1/00530618.pdf) |
| 2019-20 | Budget (Scotland) Act | [Budget (Scotland) Act 2019 (2019 asp 3)](https://www.legislation.gov.uk/asp/2019/3/pdfs/asp_20190003_en.pdf) |
| 2019-20 | Scottish Budget | [Scottish Budget 2019-20](https://dera.ioe.ac.uk/id/eprint/32654/1/govscot_document%204.pdf) |
| 2019-20 | Scottish Budget | [Scottish Budget 2019-20: all documents (collection)](https://www.gov.scot/collections/scottish-budget-2019-to-2020-documents/) |
| 2020-21 | Budget (Scotland) Act | [Budget (Scotland) Act 2020 (2020 asp 5)](https://www.legislation.gov.uk/asp/2020/5/pdfs/asp_20200005_en.pdf) |
| 2020-21 | Scottish Budget | [Scottish Budget 2020-21: all documents (collection)](https://www.gov.scot/collections/scottish-budget-2020-to-2021-documents/) |
| 2021-22 | Budget (Scotland) Act | [Budget (Scotland) Act 2021 (2021 asp 8)](https://www.legislation.gov.uk/asp/2021/8/pdfs/asp_20210008_en.pdf) |
| 2021-22 | Scottish Budget | [Scottish Budget 2021-22: all documents (collection)](https://www.gov.scot/collections/scottish-budget-2021-to-2022-documents/) |
| 2022-23 | Budget (Scotland) Act | [Budget (Scotland) Act 2022 (2022 asp 3)](https://www.legislation.gov.uk/asp/2022/3/pdfs/asp_20220003_en.pdf) |
| 2022-23 | Scottish Budget | [Scottish Budget 2022-23](https://www.gov.scot/publications/scottish-budget-2022-23/documents/) |
| 2022-23 | Scottish Budget | [Scottish Budget 2022-23: all documents (collection)](https://www.gov.scot/collections/scottish-budget-2022-to-2023-documents/) |
| 2023-24 | Budget (Scotland) Act | [Budget (Scotland) Act 2023 (2023 asp 2)](https://www.legislation.gov.uk/asp/2023/2/pdfs/asp_20230002_en.pdf) |
| 2023-24 | Scottish Budget | [Scottish Budget 2023-24](https://www.gov.scot/isbn/9781805250425/documents/) |
| 2024-25 | Budget (Scotland) Act | [Budget (Scotland) Act 2024 (2024 asp 3)](https://www.legislation.gov.uk/asp/2024/3/pdfs/asp_20240003_en.pdf) |
| 2024-25 | Scottish Budget | [Scottish Budget 2024-25](https://www.gov.scot/isbn/9781835218129/documents/) |
| 2025-26 | Budget (Scotland) Act | [Budget (Scotland) Act 2025 (2025 asp 7)](https://www.legislation.gov.uk/asp/2025/7/pdfs/asp_20250007_en.pdf) |
| 2025-26 | Scottish Budget | [Scottish Budget 2025-26](https://www.gov.scot/publications/scottish-budget-2025-2026/documents/) |
| 2025-26 | Spring Budget Revision | [Spring Budget Revision 2025-26: supporting document](https://www.gov.scot/publications/spring-budget-revision-2025-26-supporting-document/documents/) |
| 2026-27 | Budget (Scotland) Act | [Budget (Scotland) Act 2026 (2026 asp 8)](https://www.legislation.gov.uk/asp/2026/8/pdfs/asp_20260008_en.pdf) |
| 2026-27 | Scottish Budget | [Scottish Budget 2026-27](https://www.gov.scot/publications/scottish-budget-2026-2027/documents/) |

## Known gaps

- Executive draft budgets 2000-01 to 2007-08 and Draft Budget 2009-10: no stable public URL located. The Acts for those years are included. Archived copies are likely in the NRS web archive (webarchive.nrscotland.gov.uk).
- Legacy `scotland.gov.uk` URLs (2005-08, 2008-09, 2013-14, 2014-15) may no longer resolve; check `download_log.csv` after a run.
- Scottish Budget 2027-28 not yet published (as at 27 November 2026). Add a row to `manifest.csv` when it is.
- Autumn/Spring Budget Revisions are included only for 2025-26.

Sources: legislation.gov.uk (Acts), gov.scot, DERA (UCL Institute of Education), IRISS Learning Exchange, transform.scot archive. Crown copyright, Open Government Licence v3.0.
