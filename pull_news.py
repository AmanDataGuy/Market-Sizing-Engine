"""Phase 2: fetch a small set of public industry/news pages as raw text (the JD's "screen scrapers").

Kept deliberately tiny — 5-15 pages, not a data-engineering exercise.
"""
import re
from pathlib import Path
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

from config import NEWS_SOURCES, SEC_USER_AGENT

HEADERS = {"User-Agent": SEC_USER_AGENT}


def slug_for(url: str) -> str:
    path = urlparse(url).path.rsplit("/", 1)[-1]
    return re.sub(r"[^a-zA-Z0-9_-]", "_", path).lower()


def fetch_text(url: str) -> str:
    resp = requests.get(url, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    for tag in soup(["script", "style", "sup", "table"]):
        tag.decompose()
    content = soup.find("div", {"id": "mw-content-text"}) or soup
    text = content.get_text("\n")
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    return "\n".join(lines)


def pull_all() -> None:
    out_dir = Path("data/raw_text")
    out_dir.mkdir(parents=True, exist_ok=True)
    for url in NEWS_SOURCES:
        slug = slug_for(url)
        out_path = out_dir / f"{slug}.txt"
        try:
            text = fetch_text(url)
        except requests.RequestException as e:
            print(f"SKIP {url}: {e}")
            continue
        out_path.write_text(text, encoding="utf-8")
        print(f"Wrote {out_path} ({len(text)} chars)")


if __name__ == "__main__":
    pull_all()
