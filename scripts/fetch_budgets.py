"""Download every document listed in manifest.csv into documents/<financial_year>/.

kind=pdf  -> downloaded directly.
kind=page -> the page is fetched and every linked PDF/XLSX/XLS/CSV/ODS file is downloaded.

Writes documents/download_log.csv recording the outcome of each URL.
Run: python scripts/fetch_budgets.py
"""
import csv
import re
import sys
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse, unquote

import requests

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "documents"
EXT = (".pdf", ".xlsx", ".xls", ".csv", ".ods", ".docx")
HEADERS = {"User-Agent": "Mozilla/5.0 (budget-archive; github.com/codwyer2/Budget)"}
session = requests.Session()
session.headers.update(HEADERS)


def safe_name(url: str) -> str:
    name = unquote(Path(urlparse(url).path).name) or "index"
    return re.sub(r"[^A-Za-z0-9._-]+", "_", name)[:150]


def download(url: str, dest_dir: Path) -> str:
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / safe_name(url)
    if dest.exists() and dest.stat().st_size > 0:
        return f"exists:{dest.relative_to(ROOT)}"
    r = session.get(url, timeout=120)
    r.raise_for_status()
    if not dest.suffix:
        dest = dest.with_suffix(".pdf")
    dest.write_bytes(r.content)
    return f"saved:{dest.relative_to(ROOT)}"


def linked_files(page_url: str) -> list[str]:
    r = session.get(page_url, timeout=60)
    r.raise_for_status()
    title = re.search(r"<title>(.*?)</title>", r.text, re.S)
    print(f"page {r.status_code} {len(r.text)}b final={r.url} title={title.group(1).strip()[:80] if title else None} "
          f"binaries={r.text.count('/binaries/')}", flush=True)
    links = set()
    for href in re.findall(r'href=["\']([^"\']+)["\']', r.text):
        full = urljoin(r.url, href.split("#")[0].replace("&amp;", "&"))
        path = unquote(urlparse(full).path).lower()
        if path.endswith(EXT) or "/binaries/" in path:
            links.add(full)
    return sorted(links)


def main() -> int:
    log = []
    with open(ROOT / "manifest.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        dest = OUT / row["financial_year"]
        targets = [row["url"]]
        try:
            if row["kind"] == "page":
                targets = linked_files(row["url"])
                if not targets:
                    log.append((row["financial_year"], row["title"], row["url"], "no files linked"))
                    continue
            for t in targets:
                try:
                    result = download(t, dest)
                except Exception as e:  # noqa: BLE001
                    result = f"error:{e}"
                log.append((row["financial_year"], row["title"], t, result))
                print(result, t, flush=True)
                time.sleep(1)
        except Exception as e:  # noqa: BLE001
            log.append((row["financial_year"], row["title"], row["url"], f"error:{e}"))
            print("error", row["url"], e, flush=True)
    OUT.mkdir(exist_ok=True)
    with open(OUT / "download_log.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["financial_year", "title", "url", "result"])
        w.writerows(log)
    return 0


if __name__ == "__main__":
    sys.exit(main())
