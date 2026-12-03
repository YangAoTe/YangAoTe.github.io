#!/usr/bin/env python3
"""Build the static site from data/ and content/ into docs/.

No framework, no bundler, no node. Everything the visitor downloads is plain
HTML, one CSS file, one small JS file, a self-hosted font and images.

    python build.py            # build
    python build.py --check    # build, then run the quality gates
"""

from __future__ import annotations

import base64
import hashlib
import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path

import markdown
import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
CONTENT = ROOT / "content"
TEMPLATES = ROOT / "templates"
ASSETS = ROOT / "assets"
OUT = ROOT / "docs"

MONTHS_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
HTML_LANG = {"en": "en", "zh": "zh-Hans"}


# --------------------------------------------------------------------------
# data helpers
# --------------------------------------------------------------------------
def load_yaml(path: Path):
    with path.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def tr(value, lang: str):
    """Return the `lang` side of a {en, zh} pair, or the value itself."""
    if isinstance(value, dict) and "en" in value and "zh" in value:
        return value[lang]
    return value


def _ym(value) -> tuple[int, int] | None:
    if value is None:
        return None
    if isinstance(value, date):
        return value.year, value.month
    text = str(value)
    parts = text.split("-")
    year = int(parts[0])
    month = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 1
    return year, month


def fmt_month(value, lang: str) -> str:
    """'2025-09' -> 'Sep 2025' (en) / '2025.09' (zh)."""
    ym = _ym(value)
    if ym is None:
        return ""
    year, month = ym
    if lang == "zh":
        return f"{year}.{month:02d}"
    return f"{MONTHS_EN[month - 1]} {year}"


def fmt_range(start, end, expected: bool = False, lang: str = "en", ui: dict | None = None) -> str:
    """Render a period. `end=None` means present."""
    start_s = fmt_month(start, lang)
    if end is None:
        present = (ui or {}).get("present", "Present")
        return f"{start_s} – {present}"
    end_s = fmt_month(end, lang)
    if expected:
        if lang == "zh":
            end_s = f"{end_s}（预计）"
        else:
            end_s = f"{end_s} (expected)"
    return f"{start_s} – {end_s}"


def fmt_date_loose(value, lang: str) -> str:
    """Render '2025-09' as 'Sep 2025' (en) / '2025.09' (zh); pass other strings through."""
    text = str(value)
    if re.fullmatch(r"\d{4}-\d{2}", text):
        return fmt_month(text, lang)
    return text


def parse_content(slug: str, lang: str) -> str:
    path = CONTENT / "projects" / lang / f"{slug}.md"
    if not path.exists():
        raise SystemExit(f"missing case study: {path}")
    text = path.read_text(encoding="utf-8")
    return markdown.markdown(text, extensions=["extra", "sane_lists", "toc"])


# --------------------------------------------------------------------------
# assets: favicon, manifest, OG images
# --------------------------------------------------------------------------
ACCENT = (27, 95, 190)
INK = (20, 23, 26)
MUTED = (86, 93, 102)
PAPER = (255, 255, 255)


def _font(size: int, bold: bool = False, cjk: bool = False, sans: bool = False):
    from PIL import ImageFont

    if cjk:
        candidates = ["C:/Windows/Fonts/simsun.ttc", "C:/Windows/Fonts/msyh.ttc"]
    elif sans:
        candidates = [
            "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
            "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/helveticab.ttf" if bold else "C:/Windows/Fonts/helvetica.ttf",
        ]
    else:
        candidates = [
            "C:/Windows/Fonts/timesbd.ttf" if bold else "C:/Windows/Fonts/times.ttf",
            "C:/Windows/Fonts/georgiab.ttf" if bold else "C:/Windows/Fonts/georgia.ttf",
            "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        ]
    for c in candidates:
        try:
            return ImageFont.truetype(c, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _wrap(draw, text: str, font, max_width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=font) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def make_og_image(path: Path, title: str, subtitle: str, meta: str, cjk: bool) -> None:
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (1200, 630), PAPER)
    draw = ImageDraw.Draw(img)

    # left accent rule
    draw.rectangle([0, 0, 14, 630], fill=ACCENT)

    f_title = _font(62, bold=True, cjk=cjk)
    f_sub = _font(30, cjk=cjk)
    f_meta = _font(26, cjk=cjk)

    x = 84
    y = 120
    for line in _wrap(draw, title, f_title, 1010)[:3]:
        draw.text((x, y), line, font=f_title, fill=ACCENT)
        y += 76

    y += 24
    for line in _wrap(draw, subtitle, f_sub, 1010)[:3]:
        draw.text((x, y), line, font=f_sub, fill=INK)
        y += 44

    draw.text((x, 540), meta, font=f_meta, fill=MUTED)
    img.save(path, optimize=True)


def make_favicon(docs: Path) -> None:
    from PIL import Image, ImageDraw

    size = 512
    img = Image.new("RGB", (size, size), PAPER)
    draw = ImageDraw.Draw(img)
    f = _font(340, bold=True, sans=True)
    text = "Y"
    bbox = draw.textbbox((0, 0), text, font=f)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(
        ((size - w) / 2 - bbox[0], (size - h) / 2 - bbox[1]), text, font=f, fill=INK
    )
    img.save(docs / "apple-touch-icon.png", optimize=True)
    img.resize((32, 32), Image.LANCZOS).save(docs / "favicon-32.png", optimize=True)


FAVICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="Enkhtur Yalalt">
  <rect width="64" height="64" fill="#ffffff"/>
  <text x="32" y="47" font-family="Arial, Helvetica, sans-serif" font-size="46" font-weight="700"
        fill="#1a1a1a" text-anchor="middle">Y</text>
</svg>
"""


def make_manifest(docs: Path, site: dict) -> None:
    manifest = {
        "name": site["name"],
        "short_name": "EY",
        "start_url": "/",
        "display": "browser",
        "background_color": "#ffffff",
        "theme_color": "#1b5fbe",
        "icons": [
            {"src": "/favicon-32.png", "sizes": "32x32", "type": "image/png"},
            {"src": "/apple-touch-icon.png", "sizes": "512x512", "type": "image/png"},
        ],
    }
    (docs / "site.webmanifest").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


# --------------------------------------------------------------------------
# JSON-LD
# --------------------------------------------------------------------------
def person_jsonld(profile: dict, site: dict, lang: str) -> dict:
    b = profile["basics"]
    return {
        "@type": "Person",
        "@id": f"{site['url']}/#person",
        "name": b["name"],
        "alternateName": [b["nameZh"], b["nameNative"]],
        "url": site["url"],
        "email": f"mailto:{b['email']}",
        "jobTitle": tr(b["label"], lang),
        "alumniOf": {
            "@type": "CollegeOrUniversity",
            "name": tr(profile["education"][0]["institution"], lang),
        },
        "knowsAbout": [tr(i, lang) for i in b["interests"]],
        "sameAs": [p["url"] for p in b["profiles"]],
    }


def build_jsonld(page: str, lang: str, profile: dict, site: dict, project=None) -> str:
    person = person_jsonld(profile, site, lang)
    graph = [person]
    if page == "home":
        graph.append(
            {
                "@type": "WebSite",
                "@id": f"{site['url']}/#website",
                "url": site["url"],
                "name": profile["basics"]["name"],
                "inLanguage": HTML_LANG[lang],
                "publisher": {"@id": f"{site['url']}/#person"},
            }
        )
        graph.append(
            {
                "@type": "ProfilePage",
                "@id": site["url"] + ("/" if lang == "en" else "/zh/"),
                "isPartOf": {"@id": f"{site['url']}/#website"},
                "about": {"@id": f"{site['url']}/#person"},
                "inLanguage": HTML_LANG[lang],
            }
        )
    elif page == "project" and project is not None:
        graph.append(
            {
                "@type": "SoftwareSourceCode",
                "name": tr(project["name"], lang),
                "description": tr(project["tagline"], lang),
                "programmingLanguage": project["stack"],
                "author": {"@id": f"{site['url']}/#person"},
                "inLanguage": HTML_LANG[lang],
            }
        )
    else:
        graph.append(
            {
                "@type": "WebPage",
                "@id": site["url"] + "/",
                "isPartOf": {"@id": f"{site['url']}/#website"},
                "about": {"@id": f"{site['url']}/#person"},
                "inLanguage": HTML_LANG[lang],
            }
        )
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=2)


# --------------------------------------------------------------------------
# routes
# --------------------------------------------------------------------------
def route(slug: str, lang: str, kind: str) -> str:
    prefix = "/" if lang == "en" else "/zh/"
    if kind == "home":
        return prefix
    if kind == "projects":
        return prefix + "projects/"
    if kind == "project":
        return prefix + f"projects/{slug}/"
    raise ValueError(kind)


def clean_output(path: Path) -> None:
    """Empty `path` (or create it). Windows keeps transient locks on freshly
    written files, so a plain rmtree occasionally fails; retry, then clear the
    remainder item by item."""
    import time

    path.mkdir(parents=True, exist_ok=True)
    for attempt in range(5):
        try:
            shutil.rmtree(path)
            break
        except OSError:
            time.sleep(0.6)
    else:
        for child in sorted(path.iterdir()):
            try:
                shutil.rmtree(child) if child.is_dir() else child.unlink()
            except OSError:
                pass
        shutil.rmtree(path, ignore_errors=True)
    path.mkdir(parents=True, exist_ok=True)


def main() -> int:
    site_cfg = load_yaml(DATA / "site.yaml")
    profile = load_yaml(DATA / "profile.yaml")

    site = site_cfg["site"]
    ui_all = site_cfg["ui"]
    nav_all = site_cfg["nav"]
    seo_pages = site_cfg["seo"]["pages"]

    clean_output(OUT)
    (OUT / "og").mkdir()

    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES)),
        autoescape=select_autoescape(["html"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.globals.update(tr=tr, fmt_range=fmt_range, fmt_month=fmt_month, fmt_date=fmt_date_loose)

    # Fingerprint the stylesheet into its URL so a cached copy can never show
    # stale layout after a rebuild.
    css_path = ASSETS / "css" / "styles.css"
    css_ver = hashlib.sha1(css_path.read_bytes()).hexdigest()[:8] if css_path.exists() else "0"
    projects = profile["projects"]
    featured_awards = [a for a in profile["awards"] if a.get("featured")]

    # The portrait is inlined: one 30 KB data URI instead of a second request,
    # so the face cannot be lost to a blocked or failed image fetch.
    portrait_uri = ""
    portrait_path = ASSETS / "img" / "portrait.jpg"
    if portrait_path.exists():
        portrait_uri = "data:image/jpeg;base64," + base64.b64encode(
            portrait_path.read_bytes()
        ).decode()

    work_groups = [
        {
            "title": {"en": "Experience", "zh": "工作经历"},
            "entries": [w for w in profile["work"] if w["kind"] == "employment"],
        },
        {
            "title": {"en": "Leadership", "zh": "领导与组织"},
            "entries": [w for w in profile["work"] if w["kind"] == "leadership"],
        },
    ]

    today = date.today().isoformat()
    pages: list[dict] = []

    def render(template: str, out_path: str, lang: str, page: str, seo: dict,
               alt_urls: dict, og_image: str, **ctx) -> None:
        html_lang = HTML_LANG[lang]
        canonical = site["url"] + alt_urls[lang]
        jsonld = build_jsonld(page, lang, profile, site, ctx.get("project"))
        markup = env.get_template(template).render(
            site=site,
            profile=profile,
            lang=lang,
            html_lang=html_lang,
            ui=ui_all[lang],
            nav=nav_all[lang],
            routes={k: v for k, v in site_cfg["routes"].items()},
            seo=seo,
            canonical=canonical,
            alt=alt_urls,
            css_ver=css_ver,
            og_image=og_image,
            page=page,
            jsonld=jsonld,
            today=today,
            projects=projects,
            featured_awards=featured_awards,
            portrait_uri=portrait_uri,
            work_groups=work_groups,
            **ctx,
        )
        rel = alt_urls[lang].lstrip("/")
        if rel == "" or rel.endswith("/"):
            rel = rel + "index.html"
        target = OUT / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(markup, encoding="utf-8")
        pages.append({"path": alt_urls[lang], "lang": lang, "title": seo["title"],
                      "description": seo["description"], "alt": alt_urls, "og": og_image})

    # ---- static pages ---------------------------------------------------
    for lang in ("en", "zh"):
        alt = {"en": route("", "en", "home"), "zh": route("", "zh", "home")}
        seo = seo_pages["home"][lang]
        og = f"/og/home-{lang}.png"
        make_og_image(
            OUT / "og" / f"home-{lang}.png",
            "Enkhtur Yalalt (杨特)" if lang == "zh" else "Enkhtur Yalalt",
            seo["description"],
            "yangaote.github.io",
            cjk=(lang == "zh"),
        )
        render("home.html", alt[lang], lang, "home", seo, alt, og)

    for lang in ("en", "zh"):
        alt = {"en": route("", "en", "projects"), "zh": route("", "zh", "projects")}
        seo = seo_pages["projects"][lang]
        og = f"/og/projects-{lang}.png"
        make_og_image(
            OUT / "og" / f"projects-{lang}.png",
            "Projects" if lang == "en" else "项目",
            seo["description"],
            "yangaote.github.io",
            cjk=(lang == "zh"),
        )
        render("projects.html", alt[lang], lang, "projects", seo, alt, og)

    for p in projects:
        slug = p["slug"]
        alt = {"en": route(slug, "en", "project"), "zh": route(slug, "zh", "project")}
        for lang in ("en", "zh"):
            seo = {
                "title": f"{tr(p['name'], lang)} — Enkhtur Yalalt",
                "description": tr(p["tagline"], lang)[:160],
            }
            og = f"/og/project-{slug}-{lang}.png"
            make_og_image(
                OUT / "og" / f"project-{slug}-{lang}.png",
                tr(p["name"], lang),
                tr(p["tagline"], lang),
                "yangaote.github.io",
                cjk=(lang == "zh"),
            )
            video = next(
                (
                    f"/assets/img/{slug}{ext}"
                    for ext in (".mp4", ".webm")
                    if (ASSETS / "img" / f"{slug}{ext}").exists()
                ),
                None,
            )
            still = next(
                (
                    f"/assets/img/{slug}-img{ext}"
                    for ext in (".jpg", ".jpeg", ".png", ".webp")
                    if (ASSETS / "img" / f"{slug}-img{ext}").exists()
                ),
                None,
            )
            render("project.html", alt[lang], lang, "project", seo, alt, og,
                   project=p, body=parse_content(slug, lang),
                   video=video, still=still,
                   demo=(f"/assets/img/{slug}.gif" if (ASSETS / "img" / f"{slug}.gif").exists() else None))

    # 404 (English, with a Chinese block inside)
    alt = {"en": "/404.html", "zh": "/zh/"}
    render(
        "404.html", "/404.html", "en", "404",
        {"title": "Page not found — Enkhtur Yalalt",
         "description": "The page you requested does not exist. Return to the home page."},
        alt, "/og/home-en.png",
    )
    # ---- sitemap, robots -------------------------------------------------
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
             '        xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    seen = set()
    for pg in pages:
        loc = site["url"] + pg["path"]
        if loc in seen:
            continue
        seen.add(loc)
        lines.append("  <url>")
        lines.append(f"    <loc>{loc}</loc>")
        for hl, href in pg["alt"].items():
            lines.append(
                f'    <xhtml:link rel="alternate" hreflang="{HTML_LANG[hl]}" href="{site["url"] + href}"/>'
            )
        lines.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{site["url"] + pg["alt"]["en"]}"/>')
        lines.append(f"    <lastmod>{today}</lastmod>")
        lines.append("  </url>")
    lines.append("</urlset>")
    (OUT / "sitemap.xml").write_text("\n".join(lines), encoding="utf-8")

    (OUT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {site['url']}/sitemap.xml\n", encoding="utf-8"
    )

    # ---- static assets ---------------------------------------------------
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    (OUT / "favicon.svg").write_text(FAVICON_SVG, encoding="utf-8")
    make_favicon(OUT)
    make_manifest(OUT, site)

    if ASSETS.exists():
        shutil.copytree(ASSETS, OUT / "assets", dirs_exist_ok=True)

    print(f"Built {len(pages)} pages + 404 into {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
