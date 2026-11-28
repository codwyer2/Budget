"""Build the 2026-27 -> post-May-2026 portfolio crosswalk and the Spending Review 2027-28 plan table.

Sources (all in documents/2026-27):
  ABR  Autumn Budget Revision 2026-27 supporting document - Level 2/3 on the NEW portfolio structure
  L4   Level 4 workbook 2026-27 (Data sheet)               - Level 1-4 on the OLD structure
  SSR  Scottish Spending Review 2026                        - Level 2 plans to 2028-29 on the OLD structure

Outputs (audit/):
  crosswalk_2026-27_level4_to_new_portfolios.csv   every Level 4 line with its new portfolio and match method
  crosswalk_check_old_x_new.csv                     old x new portfolio matrix built from the crosswalk
  abr_2026-27_level2_level3_new_structure.csv       ABR Level 2/3 lines with Budget Act and ABR totals
  ssr_2026_level2_plans.csv                         Spending Review Level 2 plans with new-portfolio mapping
"""
import csv
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_level4 import DOCS, FILES, OUT, norm, parse_data_sheet  # noqa: E402

ABR_PDF = DOCS / "2026-27/scotlands-budget-documents-2026-27-autumn-budget-revision-budget-scotland-act-year-ending-31-march-2027.pdf"
SSR_PDF = DOCS / "2026-27/scottish-spending-review-2026.pdf"
NEW_PORTFOLIOS = ["Health and Care", "Deputy First Minister, Finance and Local Government", "Social Justice and Housing",
                  "Education, Culture and Gaelic", "Justice", "Economy, Tourism and Transport",
                  "Climate Action and Rural Affairs", "Public Service Reform", "First Minister",
                  "Crown Office and Procurator Fiscal Service"]
# ABR 2026-27 supporting document, page 5: translation of the 2026-27 budget structure into the new
# portfolios (Budget Act basis, £m). Used to (a) assign lines whose old portfolio moves wholly to one new
# portfolio and (b) check the crosswalk.
ABR_MATRIX = {
    "Health and Social Care": {"Health and Care": 22470.5},
    "Finance and Local Government": {"Deputy First Minister, Finance and Local Government": 14799.6, "Public Service Reform": 99.3},
    "Social Justice": {"Social Justice and Housing": 8098.9, "Economy, Tourism and Transport": 2.8},
    "Education and Skills": {"Education, Culture and Gaelic": 4956.2},
    "Justice and Home Affairs": {"Justice": 4328.6, "First Minister": 1.2},
    "Transport": {"Economy, Tourism and Transport": 4152.1},
    "Deputy First Minister, Economy and Gaelic": {"Deputy First Minister, Finance and Local Government": 163.5,
                                                  "Education, Culture and Gaelic": 36.9, "Economy, Tourism and Transport": 1178.5},
    "Housing": {"Social Justice and Housing": 966.6, "First Minister": 325.6},
    "Rural Affairs, Land Reform and Islands": {"Climate Action and Rural Affairs": 1117.4},
    "Climate Action and Energy": {"Economy, Tourism and Transport": 15.9, "Climate Action and Rural Affairs": 294.7, "First Minister": 158.4},
    "Constitution, External Affairs and Culture": {"Education, Culture and Gaelic": 323.1, "First Minister": 34.5},
    "Crown Office and Procurator Fiscal Service": {"Crown Office and Procurator Fiscal Service": 259.9},
}
SEPARATE = {norm(x) for x in ["Environmental Standards Scotland", "National Records of Scotland", "Scottish Fiscal Commission",
                                "Registers of Scotland", "Consumer Scotland", "Revenue Scotland", "Scottish Housing Regulator",
                                "Food Standards Scotland", "Office of the Scottish Charity Regulator",
                                "Scottish Courts and Tribunals Service", "Scottish Public Pensions Agency"]}
LA_GRANTS = {"vacant and derelict ": "Deputy First Minister, Finance and Local Government",
             "local government gael": "Education, Culture and Gaelic",
             "transfer of manageme": "Social Justice and Housing"}
LA_GRANTS = {k[:20]: v for k, v in LA_GRANTS.items()}
SINGLE = {norm(k): next(iter(v)) for k, v in ABR_MATRIX.items() if len(v) == 1 or max(v.values()) / sum(v.values()) > 0.995}
NUM = r"\(?-?[\d,]+\.\d+\)?|–|-"


def fix_l1(name):
    n = re.sub(r"\s+", " ", str(name)).strip()
    return {"Cimate Action and Energy": "Climate Action and Energy",
            "Constitution, External Affairs & Culture": "Constitution, External Affairs and Culture"}.get(n, n)


SSR_L1 = {"Health & Social Care": "Health and Social Care", "Justice & Home Affairs": "Justice and Home Affairs",
          "Deputy First Minister, Economy & Gaelic": "Deputy First Minister, Economy and Gaelic",
          "Rural Affairs, Land Reform & Islands": "Rural Affairs, Land Reform and Islands",
          "Constitution, External Affairs & Culture": "Constitution, External Affairs and Culture",
          "Crown Office & Procurator Fiscal Service": "Crown Office and Procurator Fiscal Service"}


def pdf_pages(path):
    txt = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True).stdout
    return txt.split("\f")


def to_num(s):
    s = s.strip()
    if s in ("–", "-", ""):
        return 0.0
    neg = s.startswith("(")
    v = float(s.strip("()").replace(",", ""))
    return -v if neg else v


def parse_abr():
    """Level 2 schedules and Level 3 'Budget Analysis' lines per new portfolio."""
    rows = []
    for page in pdf_pages(ABR_PDF):
        lines = [ln for ln in page.splitlines() if ln.strip()]
        if not lines:
            continue
        portfolio = lines[0].strip()
        if portfolio not in NEW_PORTFOLIOS:
            continue
        if any("Schedule 2.1" in ln for ln in lines[:3]):
            try:
                st = next(i for i, ln in enumerate(lines) if ln.strip().startswith("Expenditure Limit"))
            except StopIteration:
                continue
            for ln in lines[st + 2:]:
                t = ln.strip()
                if t.startswith("Total Expenditure Limit"):
                    break
                nums = re.findall(NUM + r"(?=\s|$)", t)
                name = re.sub(r"(\s+(" + NUM + r"))+\s*$", "", t).strip()
                if len(nums) >= 3 and name:
                    rows.append(dict(new_portfolio=portfolio, level2=name, level3="(Schedule 2.1 expenditure limit)",
                                     budget_act=None, abr=to_num(nums[-1])))
            continue
        m = None
        for i, ln in enumerate(lines[:4]):
            m = re.match(r"\s*Schedule 3\.\d+\s+(.*)", ln)
            if m:
                l2 = m.group(1).strip()
                nxt = lines[i + 1].strip() if i + 1 < len(lines) else ""
                if nxt and not nxt.startswith("Details") and not re.search(r"\d", nxt):
                    l2 += " " + nxt
                break
        if not m:
            continue
        orig = abr_total = None
        for ln in lines:
            if ln.strip().startswith("Original Budget"):
                orig = to_num(re.findall(NUM, ln)[-1])
            if ln.strip().startswith("ABR Proposed Budget"):
                abr_total = to_num(re.findall(NUM, ln)[-1])
        try:
            start = next(i for i, ln in enumerate(lines) if ln.strip().startswith("Budget Analysis"))
        except StopIteration:
            start = None
        rows.append(dict(new_portfolio=portfolio, level2=l2, level3="(Level 2 total)",
                         budget_act=orig, abr=abr_total))
        if start is None:
            continue
        pending = ""
        for ln in lines[start + 1:]:
            s = ln.strip()
            if s.startswith(("Net Expenditure", "Page |")):
                break
            if re.fullmatch(r"(£m\s*)+", s) or re.fullmatch(r"(Operating|Capital|Total|\s)+", s):
                continue
            nums = re.findall(NUM + r"(?=\s|$)", s)
            text = re.sub(r"(\s+(" + NUM + r"))+\s*$", "", s).strip()
            if len(nums) >= 3 and text:
                rows.append(dict(new_portfolio=portfolio, level2=l2, level3=(pending + " " + text).strip(),
                                 budget_act=None, abr=to_num(nums[-1])))
                pending = ""
            elif len(nums) >= 3 and rows:
                rows[-1]["level3"] = (rows[-1]["level3"] + " " + pending).strip() if pending else rows[-1]["level3"]
                pending = ""
            else:
                pending = (pending + " " + s).strip()
    return rows


def parse_ssr():
    lines = subprocess.run(["pdftotext", "-layout", str(SSR_PDF), "-"], capture_output=True, text=True).stdout.splitlines()
    out, portfolio, active, prev_text, hold = [], None, False, "", None
    num_re = r"\(?-?[\d,]+\.\d\)?|–"
    for ln in lines:
        s = ln.strip()
        m = re.match(r"Table \d+[.:]\d+:?\s*(.*?)\s*Spending Plans \(Level 2\)", s)
        if m:
            portfolio, active, prev_text, hold = (m.group(1) or "Education and Skills").strip(), False, "", None
            continue
        if portfolio is None:
            continue
        if s.startswith("Level 2") and "£m" in s:
            active = True
            continue
        if not active:
            continue
        if s.startswith(("Total ", "of which")) or not s:
            if hold:
                out.append(hold)
                hold = None
            if s.startswith("Total "):
                vals = re.findall(num_re, s)
                out.append(dict(old_portfolio=portfolio, level2="TOTAL " + s[6:].split("  ")[0].strip(),
                                **dict(zip(["y2026_27", "y2027_28", "y2028_29", "y2029_30_cap_ft"], map(to_num, vals)))))
                active = False
            continue
        vals = re.findall(r"(?:(?<=\s)|^)(" + num_re + r")(?=\s|$|\*)", s)
        text = re.sub(r"\s{2,}.*$", "", s) if vals else s
        text = "" if vals and re.match(num_re, s) else text
        if len(vals) >= 3:
            if hold:
                out.append(hold)
            name = text if text else prev_text
            hold = dict(old_portfolio=portfolio, level2=name.rstrip("*").strip(),
                        **dict(zip(["y2026_27", "y2027_28", "y2028_29", "y2029_30_cap_ft"], map(to_num, vals[:4]))))
            if text:
                out.append(hold)
                hold = None
            prev_text = ""
        else:
            if hold:
                hold["level2"] = (hold["level2"] + " " + s.rstrip("*")).strip()
                out.append(hold)
                hold = None
            else:
                prev_text = (prev_text + " " + s).strip()
    return out


def main():
    abr = parse_abr()
    l2map, l3map = {}, {}
    for r in abr:
        if r["level3"] in ("(Level 2 total)", "(Schedule 2.1 expenditure limit)"):
            l2map.setdefault(norm(r["level2"]), r["new_portfolio"])
        else:
            l3map.setdefault(norm(r["level3"]), (r["new_portfolio"], r["level2"]))
    ds = parse_data_sheet(DOCS / FILES["2026-27"])
    xw, matrix = [], defaultdict(float)
    for r in ds:
        l2, l3, l4 = (str(r[k] or "").strip() for k in ("level2", "level3", "level4"))
        v = r["vals"].get("2026-27", {})
        old = fix_l1(r["level1"])
        allowed = set(ABR_MATRIX.get(old, {}))
        ok = lambda p: p in allowed  # noqa: E731
        new, method = None, "unmatched"
        l2pref = next((v for k, v in l2map.items() if ok(v) and len(k) > 8 and (norm(l3).startswith(k) or k.startswith(norm(l3)))), None)
        if "central government grants" in norm(l2) and norm(l3)[:20] in LA_GRANTS:
            new, method = LA_GRANTS[norm(l3)[:20]], "LA specific grant: manual rule"
        elif norm(l3) in l3map and ok(l3map[norm(l3)][0]):
            new, method = l3map[norm(l3)][0], "level3 name"
        elif l2pref:
            new, method = l2pref, "level3 name ~ ABR level2 name"
        elif norm(l2) in l2map and ok(l2map[norm(l2)]):
            new, method = l2map[norm(l2)], "level2 name"
        elif norm(l4) in l3map and ok(l3map[norm(l4)][0]):
            new, method = l3map[norm(l4)][0], "level4 name = ABR level3"
        elif norm(old) in SINGLE:
            new, method = SINGLE[norm(old)], "old portfolio moves wholly"
        elif norm(l2) in SEPARATE or old in ("Scottish Parliament", "Audit Scotland"):
            new, method = "(separate body)", "listed outside portfolios in ABR"
        elif "central government grants" in norm(l2):
            new, method = LA_GRANTS.get(norm(l3)[:20], ""), "LA specific grant: manual rule"
            method = method if new else "unmatched"
        xw.append(dict(old_level1=fix_l1(r["level1"]), level2=l2, level3=l3, level4=l4,
                       fiscal_resource_2026_27=round(v.get("fiscal_resource", 0), 3),
                       capital_2026_27=round(v.get("capital", 0), 3), total_2026_27=round(v.get("total", 0), 3),
                       new_portfolio=new or "", method=method))
        matrix[(fix_l1(r["level1"]), new or "UNMATCHED")] += v.get("total", 0)
    with open(OUT / "crosswalk_2026-27_level4_to_new_portfolios.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(xw[0]))
        w.writeheader()
        w.writerows(xw)
    with open(OUT / "crosswalk_check_old_x_new.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["old_level1", "new_portfolio", "total_2026_27_gbp_m"])
        for (a, b), v in sorted(matrix.items()):
            w.writerow([a, b, round(v, 1)])
    with open(OUT / "abr_2026-27_level2_level3_new_structure.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(abr[0]))
        w.writeheader()
        w.writerows(abr)
    ssr = parse_ssr()
    for r in ssr:
        r["old_portfolio"] = SSR_L1.get(r["old_portfolio"], r["old_portfolio"])
        if r["level2"].startswith("TOTAL"):
            r["new_portfolio"], r["method"] = "", "total row"
        elif norm(r["level2"]) in l2map:
            r["new_portfolio"], r["method"] = l2map[norm(r["level2"])], "level2 name"
        elif norm(r["level2"]) in l3map:
            r["new_portfolio"], r["method"] = l3map[norm(r["level2"])][0], "level2 = ABR level3 name"
        elif norm(r["old_portfolio"]) in SINGLE:
            r["new_portfolio"], r["method"] = SINGLE[norm(r["old_portfolio"])], "old portfolio moves wholly"
        elif norm(r["level2"]) in SEPARATE or norm(r["level2"]) == "scottish public pension agency":
            r["new_portfolio"], r["method"] = "(separate body)", "listed outside portfolios in ABR"
        elif norm(r["level2"]).startswith("government business and constitutional relations"):
            r["new_portfolio"], r["method"] = "Deputy First Minister, Finance and Local Government", "manual: ABR Level 2 under DFM"
        elif norm(r["level2"]) == "finance":
            r["new_portfolio"], r["method"] = "SPLIT: DFM Finance and LG / Public Service Reform", "manual: Other Finance split in ABR"
        else:
            r["new_portfolio"], r["method"] = "", "unmatched"
    with open(OUT / "ssr_2026_level2_plans.csv", "w", newline="") as f:
        keys = ["old_portfolio", "level2", "y2026_27", "y2027_28", "y2028_29", "y2029_30_cap_ft", "new_portfolio", "method"]
        w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
        w.writeheader()
        w.writerows(ssr)
    n_un = sum(1 for x in xw if x["method"] == "unmatched")
    v_un = sum(x["total_2026_27"] for x in xw if x["method"] == "unmatched")
    print(f"ABR rows {len(abr)} (L2 {len(l2map)}, L3 {len(l3map)}); L4 lines {len(xw)}; unmatched {n_un} (£{v_un:,.1f}m)")
    print(f"SSR level 2 rows {len(ssr)}; mapped {sum(1 for r in ssr if r['new_portfolio'])}; "
          f"unmatched {[r['old_portfolio'] + ': ' + r['level2'] for r in ssr if r['method'] == 'unmatched']}")
    print("Crosswalk old x new vs ABR matrix (crosswalk uses Level 4 'Scottish Budget' basis, ABR uses Budget Act basis):")
    for (a, b), v in sorted(matrix.items()):
        ref = ABR_MATRIX.get(a, {}).get(b)
        print(f"  {a[:42]:42} -> {b[:40]:40} {v:10.1f}  ABR {ref if ref is not None else '-':>9}")
    for x in xw:
        if x["method"] == "unmatched":
            print("  UNMATCHED", x["old_level1"], "|", x["level2"], "|", x["level3"], "|", x["level4"], x["total_2026_27"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
