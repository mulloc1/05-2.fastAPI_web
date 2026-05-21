#!/usr/bin/env python3
"""Capture README screenshots from a running server (http://127.0.0.1:8000)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "screenshots"

PAGES = [
    ("01-home.png", "/"),
    ("02-list.png", "/memos"),
    ("03-detail.png", "/memos/2"),
    ("04-new.png", "/memos/new"),
    ("05-edit.png", "/memos/2/edit"),
    ("06-not-found.png", "/memos/9999"),
]


def main() -> int:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print(
            "playwright not installed. Run: pip install playwright && playwright install chromium",
            file=sys.stderr,
        )
        return 1

    OUT.mkdir(parents=True, exist_ok=True)
    base = "http://127.0.0.1:8000"

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 900, "height": 700})
        for filename, path in PAGES:
            page.goto(f"{base}{path}", wait_until="networkidle")
            page.screenshot(path=str(OUT / filename), full_page=True)
            print(f"wrote {OUT / filename}")
        browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
