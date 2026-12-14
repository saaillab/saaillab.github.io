#!/usr/bin/env python3
"""Live smoke check for GitHub Pages: every sitemap page and every referenced stylesheet must be non-empty.

Usage: python scripts/verify_live.py [--base https://saaillab.github.io] [--tag RUN_ID] [--retries 6] [--delay 15]
Exits non-zero if any HTML page is under 4000 bytes, any CSS file is under 500 bytes, or any status is not 200.
"""
import argparse
import re
import sys
import time
import urllib.request

MIN_HTML = 4000
MIN_CSS = 500


def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "saail-live-check/1.0", "Cache-Control": "no-cache"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.status, resp.read()


def with_tag(url, tag):
    if not tag:
        return url
    return f"{url}{'&' if '?' in url else '?'}deploy={tag}"


def check_once(base, tag):
    problems = []
    status, body = fetch(with_tag(base + "/sitemap.xml", tag))
    if status != 200 or len(body) < 500:
        return [f"sitemap.xml unusable: status={status} bytes={len(body)}"], 0, 0
    pages = sorted(set(re.findall(r"<loc>([^<]+)</loc>", body.decode("utf-8", "replace"))))
    pages = [p.replace("https://saaillab.github.io", base) for p in pages]
    css = set()
    for page in pages:
        try:
            status, html = fetch(with_tag(page, tag))
        except Exception as exc:  # noqa: BLE001
            problems.append(f"HTML {page}: {exc}")
            continue
        if status != 200 or len(html) < MIN_HTML:
            problems.append(f"HTML {page}: status={status} bytes={len(html)}")
            continue
        text = html.decode("utf-8", "replace")
        for href in re.findall(r'<link[^>]+rel="stylesheet"[^>]+href="([^"]+)"', text) + re.findall(r'<link[^>]+href="([^"]+\.css)"', text):
            css.add(href if href.startswith("http") else base + href)
    for url in sorted(css):
        try:
            status, data = fetch(with_tag(url, tag))
        except Exception as exc:  # noqa: BLE001
            problems.append(f"CSS {url}: {exc}")
            continue
        if status != 200 or len(data) < MIN_CSS:
            problems.append(f"CSS {url}: status={status} bytes={len(data)}")
    return problems, len(pages), len(css)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="https://saaillab.github.io")
    parser.add_argument("--tag", default="")
    parser.add_argument("--retries", type=int, default=6)
    parser.add_argument("--delay", type=int, default=15)
    args = parser.parse_args()

    problems, pages, css = [], 0, 0
    for attempt in range(1, args.retries + 1):
        problems, pages, css = check_once(args.base.rstrip("/"), args.tag)
        print(f"attempt {attempt}: pages={pages} css={css} problems={len(problems)}", flush=True)
        if not problems:
            print("LIVE SITE OK: every page and stylesheet is non-empty")
            return 0
        for p in problems[:15]:
            print("  -", p)
        if attempt < args.retries:
            time.sleep(args.delay)
    print("LIVE SITE CHECK FAILED")
    return 1


if __name__ == "__main__":
    sys.exit(main())
