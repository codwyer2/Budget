"""Comparability audit of Scottish Budget Level 4 workbooks.

Parses every Level 4 workbook listed in FILES into one tidy table, then runs checks:
  A  line arithmetic        five categories sum to the line total
  B  memo rows              lines in the portfolio sheets that are not in the additive Data sheet
  C  annex agreement        Data sheet Level 1 totals agree with annex table B.01
  E  restatement            prior-year column in year N+1 vs published current year in N
  F  line identity          duplicate names, matches and breaks across years
  G  text hygiene           whitespace, apostrophes, header row position, baseline label

Run: python scripts/audit_level4.py   (writes audit/*.csv and prints a summary)
Add the 2027-28 workbook to FILES on budget day and re-run.
"""
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "documents"
OUT = ROOT / "audit"

FILES = {
    "2022-23": "2022-23/scottish-budget-2022-23-level-4-data.xlsx",
    "2023-24": "2023-24/scottish-budget-2023-24-level-4-data.xlsx",
    "2024-25": "2024-25/scottish-budget-2024-25-level-4-tables.xlsx",
    "2025-26": "2025-26/2025-26-level-4-budget-tables-amended-stage-2-stage-3.xlsx",
    "2026-27": "2026-27/level-4-workbooks-2026-27-amended-stage-2.xlsx",
}
ANNEX = {
    "2025-26": "2025-26/portfolio-chapters-annex-tables-updated-amendments-stage-2-stage-3.xlsx",
    "2026-27": "2026-27/portfolio-chapters-annex-tables-amended-stage-2.xlsx",
}
CATS = ["fiscal_resource", "non_cash", "capital", "ft", "ame", "total"]
CAT_PATTERNS = [
    ("fiscal_resource", r"fiscal\s*resource"),
    ("non_cash", r"non[\s-]*cash"),
    ("capital", r"capital"),
    ("ft", r"financial\s*transactions"),
    ("ame", r"ame|annually managed"),
    ("total", r"scottish\s*budget|autumn\s*budget\s*revision|outturn"),
]
TOL = 0.05  # £m


def norm(s: str) -> str:
    s = s.replace("’", "'").replace("‘", "'").replace("–", "-").replace("\xa0", " ")
    return re.sub(r"\s+", " ", s).strip().lower()


def classify_header(text):
    if not isinstance(text, str):
        return None
    t = re.sub(r"\s+", " ", text)
    m = re.search(r"(\d{4})-(\d{2,4})", t)
    if not m:
        return None
    year = f"{m.group(1)}-{m.group(2)[-2:]}"
    for cat, pat in CAT_PATTERNS:
        if re.search(pat, t, re.I):
            basis = None
            if cat == "total":
                basis = ("Autumn Budget Revision" if re.search("autumn", t, re.I)
                         else "Outturn" if re.search("outturn", t, re.I) else "Scottish Budget")
            return year, cat, basis
    return None


def parse_portfolio_sheets(path):
    """Return lines, subtotal checks and metadata from the per-portfolio sheets."""
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    lines, subtotals, meta = [], [], []
    for ws in wb.worksheets:
        if ws.title.lower().startswith(("contents", "data")):
            continue
        colmap, header_row, portfolio = {}, None, None
        l3, block = None, []
        for i, row in enumerate(ws.iter_rows(values_only=True), start=1):
            if not row:
                continue
            a = row[0]
            if header_row is None:
                cm = {j: classify_header(c) for j, c in enumerate(row) if classify_header(c)}
                if len(cm) >= 10:
                    colmap, header_row, portfolio = cm, i, (a or ws.title).strip()
                    years = sorted({v[0] for v in cm.values()})
                    bases = {v[0]: v[2] for v in cm.values() if v[1] == "total"}
                    meta.append(dict(sheet=ws.title, portfolio=portfolio, header_row=header_row,
                                     years=";".join(years), prior_basis=bases.get(years[0]),
                                     raw_label=a))
                continue
            if not isinstance(a, str) or not a.strip():
                continue
            nums = {colmap[j]: row[j] for j in colmap if j < len(row)}
            has_num = any(isinstance(v, (int, float)) for v in nums.values())
            if not has_num:
                l3, block = a.strip(), []
                continue
            vals = defaultdict(dict)
            for (yr, cat, _), v in nums.items():
                vals[yr][cat] = float(v) if isinstance(v, (int, float)) else 0.0
            if re.search(r"\btotal\b", a, re.I):
                if block:
                    for yr in vals:
                        s = sum(b[yr].get("total", 0) for b in block)
                        subtotals.append(dict(sheet=ws.title, label=a.strip(), year=yr,
                                              stated=vals[yr].get("total", 0), summed=s,
                                              diff=round(vals[yr].get("total", 0) - s, 3)))
                block = []
                continue
            rec = dict(sheet=ws.title, portfolio=portfolio, level3=l3, level4=a, row=i, vals=vals)
            lines.append(rec)
            block.append(vals)
    return lines, subtotals, meta


def parse_data_sheet(path):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    name = next((s for s in wb.sheetnames if s.lower().startswith("data")), None)
    if not name:
        return None
    rows = list(wb[name].iter_rows(values_only=True))
    hdr = rows[0]
    cm = {j: classify_header(c) for j, c in enumerate(hdr) if classify_header(c)}
    out = []
    for r in rows[1:]:
        if not r or not r[0]:
            continue
        vals = defaultdict(dict)
        for j, (yr, cat, _) in cm.items():
            v = r[j]
            vals[yr][cat] = float(v) if isinstance(v, (int, float)) else 0.0
        out.append(dict(level1=r[0], level2=r[1], level3=r[2], level4=r[3], vals=vals))
    return out


def annex_b01(path):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    name = next((s for s in wb.sheetnames if s.startswith("B.01")), None)
    if not name:
        return None
    res = {}
    for r in wb[name].iter_rows(values_only=True):
        vals = [c for c in (r or []) if isinstance(c, (int, float))]
        if r and isinstance(r[0], str) and vals:
            res[re.sub(r"\s+", " ", r[0]).strip()] = vals[-1]
    return res


def write(name, rows):
    OUT.mkdir(exist_ok=True)
    if not rows:
        (OUT / name).write_text("")
        return
    with open(OUT / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    summary = []
    parsed, data_sheets, metas = {}, {}, []
    arith, subt_all, hygiene = [], [], []
    for fy, rel in FILES.items():
        lines, subtotals, meta = parse_portfolio_sheets(DOCS / rel)
        parsed[fy] = lines
        for m in meta:
            metas.append(dict(file_year=fy, **m))
        for s in subtotals:
            subt_all.append(dict(file_year=fy, **s))
        for ln in lines:
            for yr, v in ln["vals"].items():
                parts = sum(v.get(c, 0) for c in CATS[:-1])
                d = v.get("total", 0) - parts
                if abs(d) > TOL:
                    arith.append(dict(file_year=fy, sheet=ln["sheet"], level4=ln["level4"].strip(),
                                      year=yr, total=v.get("total"), parts=round(parts, 3), diff=round(d, 3)))
            raw = ln["level4"]
            issues = []
            if raw != raw.strip():
                issues.append("leading/trailing space")
            if "  " in raw.strip():
                issues.append("double space")
            if re.search("[‘’–\xa0]", raw):
                issues.append("non-ASCII punctuation")
            if issues:
                hygiene.append(dict(file_year=fy, sheet=ln["sheet"], level4=raw, issues="; ".join(issues)))
        ds = parse_data_sheet(DOCS / rel)
        if ds:
            data_sheets[fy] = ds

    # C/D: Data sheet by Level 1 vs annex table B.01, and portfolio-sheet memo rows
    l1fix = {"cimate action and energy": "climate action and energy"}
    dsc, memo = [], []
    for fy, ds in data_sheets.items():
        b01 = annex_b01(DOCS / ANNEX[fy]) if fy in ANNEX else {}
        b01n = {norm(k): v for k, v in (b01 or {}).items()}
        by = defaultdict(float)
        for r in ds:
            by[l1fix.get(norm(r["level1"]), norm(r["level1"]))] += r["vals"].get(fy, {}).get("total", 0)
        sp_audit = by.pop("scottish parliament", 0) + by.pop("audit scotland", 0)
        for l1, v in sorted(by.items()):
            ref = next((bv for bk, bv in b01n.items() if bk[:20] == l1[:20]), None)
            if ref is None:
                ref = next((bv for bk, bv in b01n.items() if len(bk) > 5 and (l1.startswith(bk) or bk.startswith(l1))), None)
            dsc.append(dict(file_year=fy, level1=l1, data_sheet=round(v, 1), annex_b01=ref,
                            diff=None if ref is None else round(v - ref, 1)))
        dsc.append(dict(file_year=fy, level1="scottish parliament + audit scotland", data_sheet=round(sp_audit, 1),
                        annex_b01=b01n.get("scottish parliament and audit scotland"),
                        diff=round(sp_audit - (b01n.get("scottish parliament and audit scotland") or 0), 1)))
        tot = sum(by.values()) + sp_audit
        dsc.append(dict(file_year=fy, level1="TOTAL", data_sheet=round(tot, 1), annex_b01=b01n.get("total scotland"),
                        diff=round(tot - (b01n.get("total scotland") or 0), 1)))
        dsn = Counter(norm(r["level4"]) for r in ds)
        shn = Counter(norm(ln["level4"]) for ln in parsed[fy])
        for nm in (shn - dsn):
            for ln in parsed[fy]:
                if norm(ln["level4"]) == nm:
                    memo.append(dict(file_year=fy, sheet=ln["sheet"], row=ln["row"], level4=ln["level4"].strip(),
                                     value=round(ln["vals"].get(fy, {}).get("total", 0), 3)))
    # E/F: identity and restatement across consecutive files
    def keyed(lines):
        d = defaultdict(list)
        for ln in lines:
            d[norm(ln["level3"] or "") + " | " + norm(ln["level4"])].append(ln)
        return d
    ident, restate, dupes = [], [], []
    fys = list(FILES)
    for fy in fys:
        k = keyed(parsed[fy])
        for name, lst in k.items():
            if len(lst) > 1:
                dupes.append(dict(file_year=fy, level4=name, count=len(lst),
                                  sheets="; ".join(sorted({x['sheet'] for x in lst}))))
    for a, b in zip(fys, fys[1:]):
        ka, kb = keyed(parsed[a]), keyed(parsed[b])
        both = set(ka) & set(kb)
        for nm in sorted(set(ka) - set(kb)):
            ident.append(dict(from_year=a, to_year=b, status="dropped", level4=nm,
                              sheet=ka[nm][0]["sheet"], value=round(sum(x["vals"].get(a, {}).get("total", 0) for x in ka[nm]), 3)))
        for nm in sorted(set(kb) - set(ka)):
            ident.append(dict(from_year=a, to_year=b, status="new", level4=nm,
                              sheet=kb[nm][0]["sheet"], value=round(sum(x["vals"].get(b, {}).get("total", 0) for x in kb[nm]), 3)))
        n_diff, abs_sum, net = 0, 0.0, 0.0
        for nm in sorted(both):
            pub = sum(x["vals"].get(a, {}).get("total", 0) for x in ka[nm])
            rest = sum(x["vals"].get(a, {}).get("total", 0) for x in kb[nm])
            if abs(pub - rest) > TOL:
                n_diff += 1
                abs_sum += abs(rest - pub)
                net += rest - pub
                restate.append(dict(published_in=a, restated_in=b, level4=nm, sheet_new=kb[nm][0]["sheet"],
                                    published=round(pub, 3), restated=round(rest, 3), diff=round(rest - pub, 3)))
        pub_tot = sum(ln["vals"].get(a, {}).get("total", 0) for ln in parsed[a])
        rest_tot = sum(ln["vals"].get(a, {}).get("total", 0) for ln in parsed[b])
        val_a = sum(ln["vals"].get(a, {}).get("total", 0) for ln in parsed[a])
        matched_val = sum(sum(x["vals"].get(a, {}).get("total", 0) for x in ka[nm]) for nm in both)
        summary.append(dict(pair=f"{a}->{b}", lines_old=len(ka), lines_new=len(kb), matched=len(both),
                            matched_share_of_value=f"{matched_val / val_a:.1%}" if val_a else "",
                            restated_lines=n_diff, restated_abs_gbp_m=round(abs_sum, 1),
                            restated_net_gbp_m=round(net, 1), total_published=round(pub_tot, 1),
                            total_as_restated=round(rest_tot, 1)))

    write("01_line_arithmetic_failures.csv", arith)
    write("02_portfolio_sheet_memo_rows_not_in_datasheet.csv", memo)
    write("03_datasheet_vs_annex_b01.csv", dsc)
    write("05_restatements.csv", restate)
    write("06_line_breaks_new_dropped.csv", ident)
    write("07_duplicate_line_names.csv", dupes)
    write("08_text_hygiene.csv", hygiene)
    write("09_sheet_structure.csv", metas)
    write("10_year_pair_summary.csv", summary)

    print("A line arithmetic failures:", len(arith))
    print("B memo rows in portfolio sheets (non-additive):", len(memo), "value", round(sum(m['value'] for m in memo), 1))
    for d in dsc:
        if d["diff"] is None or abs(d["diff"]) > 0.5:
            print("C/D", d)
    print("F duplicates:", len(dupes), " G hygiene issues:", len(hygiene))
    for s in summary:
        print("E/F", s)
    for m in metas:
        print("G", m["file_year"], m["sheet"], "hdr", m["header_row"], m["years"], m["prior_basis"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
