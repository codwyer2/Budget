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
    if dest.exists() and dest.stat().st_size > 0 and not dest.read_bytes()[:15].lower().startswith((b"<!doctype", b"<html")):
        return f"exists:{dest.relative_to(ROOT)}"
    r = session.get(url, timeout=120)
    if r.status_code == 202 or not r.content:
        resp = browser_ctx().request.get(url, timeout=120000)
        if not resp.ok or not resp.body():
            raise RuntimeError(f"browser fetch failed {resp.status}")
        content = resp.body()
    else:
        r.raise_for_status()
        content = r.content
    if not content:
        raise RuntimeError("empty response")
    if content[:15].lower().startswith((b"<!doctype", b"<html")) and urlparse(url).path.lower().endswith(EXT):
        # Archive or bot-check page: retry through the headless browser, which follows JS redirects.
        snippet = re.sub(r"\s+", " ", content[:600].decode("utf-8", "replace"))
        print(f"html-instead-of-file {url}: {snippet}", flush=True)
        page = browser_ctx().new_page()
        try:
            with page.expect_download(timeout=60000) as dl:
                try:
                    page.goto(url, timeout=60000)
                except Exception:
                    pass
            content = Path(dl.value.path()).read_bytes()
        except Exception as e:
            print(f"browser retry failed {url}: {e}; final={page.url}", flush=True)
        finally:
            page.close()
    if content[:15].lower().startswith((b"<!doctype", b"<html")):
        raise RuntimeError("got HTML, not a document")
    if not dest.suffix:
        dest = dest.with_suffix(".pdf")
    dest.write_bytes(content)
    return f"saved:{dest.relative_to(ROOT)}"


_browser = None


def browser_ctx():
    """Headless Chromium context, used when gov.scot answers requests with a bot challenge."""
    global _browser
    if _browser is None:
        from playwright.sync_api import sync_playwright
        pw = sync_playwright().start()
        b = pw.chromium.launch()
        _browser = b.new_context(user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"), accept_downloads=True)
    return _browser


def browser_get(url: str) -> tuple[str, str]:
    page = browser_ctx().new_page()
    page.goto(url, wait_until="networkidle", timeout=90000)
    for _ in range(10):
        if "<a" in page.content():
            break
        page.wait_for_timeout(1500)
    html, final = page.content(), page.url
    page.close()
    return html, final


class _Resp:
    def __init__(self, text, url, status=200):
        self.text, self.url, self.status_code = text, url, status


def get_page(url: str):
    r = session.get(url, timeout=60)
    if r.status_code == 202 or not r.text.strip():
        html, final = browser_get(url)
        return _Resp(html, final)
    r.raise_for_status()
    return r


def linked_files(page_url: str) -> list[str]:
    r = get_page(page_url)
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
