#!/usr/bin/env python3
"""Quality gates for the built site. Run after build.py.

These are static checks: no browser and no Node are required, which is the
point of a dependency-free site.

    python scripts/check_site.py
"""

from __future__ import annotations

import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

ALLOWED_LINK_HOSTS = {
    "github.com",
    "www.github.com",
    "linkedin.com",
    "www.linkedin.com",
    "scholar.google.com",
    "orcid.org",
    "www.bilibili.com",
    "bilibili.com",
    "www.youtube.com",
    "youtube.com",
}

# Never publish private data. These are patterns rather than literal values,
# so the guard itself does not disclose what it is protecting.
PRIVATE_PATTERNS = [
    (re.compile(r"\+?\d{11,}"), "phone-like digit string"),
    (re.compile(r"\b20\d{8}\b"), "student-ID-like number"),
    (re.compile(r"wxid_[A-Za-z0-9_-]+"), "WeChat ID"),
    (re.compile(r"\b1[3-9]\d{9}\b"), "mainland mobile number"),
]

EXTERNAL_URL = re.compile(r"https?://[^\s\"'<>()]+")

failures: list[str] = []
notes: list[str] = []


def fail(msg: str) -> None:
    failures.append(msg)


class PageScan(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.h1 = 0
        self.title = ""
        self.description = ""
        self.canonical = ""
        self.hreflangs: dict[str, str] = {}
        self.links: list[str] = []
        self.resources: list[str] = []
        self.imgs: list[tuple[str, str]] = []
        self._in: str | None = None
        self._buf: list[str] = []
        self.lang = ""
        self.has_skip = False
        self.ids: set[str] = set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang", "")
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "title":
            self._in = "title"
            self._buf = []
        elif tag == "h1":
            self.h1 += 1
        elif tag == "meta":
            if a.get("name") == "description":
                self.description = a.get("content", "")
        elif tag == "link":
            rel = a.get("rel", "")
            if rel == "canonical":
                self.canonical = a.get("href", "")
            elif rel == "alternate" and a.get("hreflang"):
                self.hreflangs[a["hreflang"]] = a.get("href", "")
            elif "stylesheet" in rel or rel == "preload":
                self.resources.append(a.get("href", ""))
        elif tag == "a":
            href = a.get("href", "")
            self.links.append(href)
            if "skip-link" in a.get("class", ""):
                self.has_skip = True
        elif tag in ("img", "script", "iframe", "source", "video", "audio"):
            src = a.get("src") or a.get("data-src") or ""
            if src:
                self.resources.append(src)
            if tag == "img":
                self.imgs.append((src, a.get("alt", "")))

    def handle_data(self, data):
        if self._in == "title":
            self._buf.append(data)
            self.title = "".join(self._buf).strip()

    def handle_endtag(self, tag):
        if tag == "title":
            self._in = None


def resolve(url: str) -> Path | None:
    """Map a site-absolute URL to a file under docs/."""
    if not url.startswith("/"):
        return None
    path = url.split("#", 1)[0].split("?", 1)[0]
    if path in ("", "/"):
        return DOCS / "index.html"
    target = DOCS / path.lstrip("/")
    if path.endswith("/"):
        target = target / "index.html"
    return target


def check_page(path: Path) -> PageScan:
    html = path.read_text(encoding="utf-8")
    scan = PageScan()
    scan.feed(html)
    rel = path.relative_to(DOCS).as_posix()

    # --- structure
    if scan.h1 != 1:
        fail(f"{rel}: expected exactly one <h1>, found {scan.h1}")
    if not scan.title:
        fail(f"{rel}: missing <title>")
    elif not (15 <= len(scan.title) <= 75):
        fail(f"{rel}: title length {len(scan.title)} outside 15–75 chars")
    if not scan.description:
        fail(f"{rel}: missing meta description")
    elif len(scan.description) > 160:
        fail(f"{rel}: meta description {len(scan.description)} chars (>160)")
    if not scan.canonical.startswith("https://yangaote.github.io"):
        fail(f"{rel}: canonical is not absolute: {scan.canonical!r}")
    for want in ("en", "zh-Hans", "x-default"):
        if want not in scan.hreflangs:
            fail(f"{rel}: missing hreflang {want}")
        elif not scan.hreflangs[want].startswith("https://"):
            fail(f"{rel}: hreflang {want} is not absolute")
    if not scan.lang:
        fail(f"{rel}: <html> has no lang")
    if rel != "404.html" and not scan.has_skip:
        fail(f"{rel}: missing skip-to-content link")

    # --- images
    for src, alt in scan.imgs:
        if not alt.strip():
            fail(f"{rel}: image {src} has empty alt (use alt=\"\" only if decorative)")
        if src.startswith("//") or src.startswith("http"):
            fail(f"{rel}: image loaded from an external origin: {src}")

    # --- external resources must never be subresources
    for res in scan.resources:
        if res.startswith("http") or res.startswith("//"):
            fail(f"{rel}: subresource from external origin: {res}")

    # --- links
    for href in scan.links:
        if not href or href.startswith("#") or href.startswith("mailto:"):
            continue
        if href.startswith("http"):
            host = urlparse(href).netloc.lower()
            if host not in ALLOWED_LINK_HOSTS:
                fail(f"{rel}: link to a non-allowlisted origin: {href}")
            continue
        target = resolve(href)
        if target is None:
            continue
        if not target.exists():
            fail(f"{rel}: broken internal link {href}")

    # --- privacy
    for pattern, label in PRIVATE_PATTERNS:
        if pattern.search(html):
            fail(f"{rel}: contains a {label} that must not be published")

    return scan


def main() -> int:
    if not DOCS.exists():
        print("docs/ not found — run build.py first")
        return 1

    pages = sorted(DOCS.rglob("*.html"))
    if not pages:
        print("no HTML produced")
        return 1

    for path in pages:
        check_page(path)

    # --- no CV document may be published
    for stray in list(DOCS.rglob("*.pdf")):
        fail(f"PDF present in output: {stray.relative_to(DOCS)}")
    if (DOCS / "cv").exists():
        fail("cv/ directory should not exist")

    # --- external origins anywhere in the output
    for path in list(DOCS.rglob("*.html")) + list(DOCS.rglob("*.css")):
        text = path.read_text(encoding="utf-8", errors="ignore")
        for url in EXTERNAL_URL.findall(text):
            host = urlparse(url).netloc.lower()
            if host in {"yangaote.github.io", "schema.org", "www.schema.org", "www.w3.org"}:
                continue
            if host in ALLOWED_LINK_HOSTS:
                continue
            fail(f"{path.relative_to(DOCS)}: unexpected external origin {host}")

    # --- TODO markers
    todo = 0
    for path in DOCS.rglob("*.html"):
        todo += path.read_text(encoding="utf-8").count(">TODO<")
    notes.append(f"TODO markers in output: {todo}")

    # --- size budget
    # Page weight (everything a visitor downloads to read a page) stays at
    # 2.5 MB. Demo recordings are user-initiated media and are counted
    # separately, with their own ceiling.
    media_suffixes = {".mp4", ".webm", ".gif"}
    files = [p for p in DOCS.rglob("*") if p.is_file()]
    total = sum(p.stat().st_size for p in files)
    media = sum(p.stat().st_size for p in files if p.suffix.lower() in media_suffixes)
    page_weight = total - media
    notes.append(f"total output: {total / 1024:.0f} KB")
    notes.append(
        f"page weight: {page_weight / 1024:.0f} KB, media: {media / 1024 / 1024:.1f} MB"
    )
    if page_weight > 2_500_000:
        fail(f"page weight {page_weight / 1024:.0f} KB exceeds the 2.5 MB budget")
    if media > 25_000_000:
        fail(f"media {media / 1024 / 1024:.1f} MB exceeds the 25 MB budget")

    for js_file in DOCS.rglob("*.js"):
        notes.append(f"JavaScript shipped: {js_file.relative_to(DOCS)} ({js_file.stat().st_size} bytes)")

    # --- sitemap and robots
    for name in ("sitemap.xml", "robots.txt", "favicon.svg", "site.webmanifest"):
        if not (DOCS / name).exists():
            fail(f"missing {name}")

    print(f"Checked {len(pages)} pages")
    for n in notes:
        print(f"  · {n}")
    if failures:
        print(f"\n{len(failures)} FAILURE(S):")
        for f in failures:
            print(f"  ✗ {f}")
        return 1
    print("\nAll checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
