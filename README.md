# yangaote.github.io

Personal academic page of **Enkhtur Yalalt (杨特)**.
Live at <https://yangaote.github.io>.

Plain HTML, one stylesheet and a self-hosted portrait. **No
JavaScript, no framework, no bundler, no build service** — GitHub Pages serves
the `docs/` folder directly. The whole site transfer is about 700 KB.

## Design

White page, Times New Roman only (SimSun for Chinese), 18 px body text, one
column, hairline rules between sections. No cards, no icons, no ornament, no
colour accent — the only decoration is a line.

The home page runs: hero with name, degree, affiliation and one line of links
(**GitHub · LinkedIn · Email**), then Bio, Research Interests, Selected
Projects, Education, Experience, Leadership, Honors and Awards.

There is **no CV page and no CV PDF** on this site. Both were removed on
request; any CV document is kept private and shared directly.

Each project page is deliberately short: a title, a slot for a demo GIF, and two
paragraphs — **What I did** and **What I learned**.

## Add a project demo

Drop `assets/img/<slug>.mp4` (slug: `facemeta`, `nomin`, `aegis`) and rebuild;
the empty "GIF demo" frame on that page becomes a video player. A `.webm` is
used if there is no `.mp4`, and a `.gif` is still accepted as a last resort —
the template checks `.mp4` → `.webm` → `.gif`.

Video is preferred: a 30-second screen recording is a few hundred KB to a few
MB, while the same clip as a GIF is 10–100× larger and drops frames. The player
uses `preload="metadata"`, so nothing downloads until the visitor presses play.
Keep a recording under ~10 MB; the checker allows 25 MB of media in total.

## How it fits together

```
data/profile.yaml      every fact: education, work, projects, awards, skills
data/site.yaml         navigation, UI strings (EN + ZH), page metadata
content/projects/en/*  case-study body text (Markdown)
content/projects/zh/*
templates/             Jinja2 pages — base, home, projects, project, cv, 404
assets/                CSS, portrait, demo GIFs
build.py               data + templates + Markdown  ->  docs/
scripts/check_site.py  the quality gates
docs/                  the generated site (this is what GitHub Pages serves)
```

`docs/` is generated. **Never edit `docs/` by hand** — the next build overwrites it.

## The three commands you will actually use

```powershell
python build.py                        # regenerate docs/ after any edit
python scripts/check_site.py           # verify links, metadata, privacy, budget
git add -A; git commit -m "content: ..."; git push
```

Push to `main` and GitHub Pages redeploys in about a minute.

## Edit something

1. Open `data/profile.yaml`.
2. Every human-readable value is a pair:
   ```yaml
   label:
     en: English text
     zh: 中文文本
   ```
   Change both sides.
3. Run `python build.py`, then `python scripts/check_site.py`.
4. Commit and push.

Chinese strings must stay on **one YAML line** per paragraph. A folded block
(`>-`) joins the lines with a space, which inserts a stray gap into Chinese
prose. A multi-paragraph value (the bio) uses a literal block (`|-`) with a
blank line between paragraphs; the template splits on blank lines.

## Add a project

1. Add an entry under `projects:` in `data/profile.yaml`. Copy an existing one
   and change `slug`, `name`, `tagline`, `period`, `role`, `stack`, `metrics`,
   `links`, `figure`.
2. Write the case study body:
   - `content/projects/en/<slug>.md`
   - `content/projects/zh/<slug>.md`
   Use `## Heading` for sections. The page template already renders the title,
   the metadata lines, the results table and the links.
3. Rebuild and check.

## Add a photo or screenshot

1. Put the optimised image in `assets/img/`.
2. Point the project's `media` at it in `data/profile.yaml`, or replace
   `assets/img/portrait.jpg` for the portrait.
3. Rebuild. Keep images under ~300 KB; there is no image optimisation step.

## Deploy

GitHub Pages is configured as **Deploy from a branch → `main` → `/docs`**.
No Actions workflow, nothing built server-side.

To re-enable it from scratch:

```powershell
gh api --method POST repos/YangAoTe/YangAoTe.github.io/pages -f 'source[branch]=main' -f 'source[path]=/docs'
```

## Deliberate choices

- **Astro was dropped.** The brief asked for Astro, Playwright and Lighthouse CI.
  `pnpm install` could not complete on this machine (native `sharp`/`esbuild`
  binaries, 30+ minutes), and the site is 15 static pages. See `PROGRESS.md`.
- **No JavaScript at all.** The page cannot flash and there is nothing to fail.
- **No CV document is published.** The owner asked for it to be removed from the
  site and from the repository history. Do not add a PDF résumé, phone number,
  student ID or WeChat ID back into this repository.
- **Chinese** uses the system Song/SimSun stack, not a web font (multi-megabyte,
  and web fonts are often blocked in mainland China).

## Privacy rules enforced by the build

`scripts/check_site.py` fails if the output contains a phone number, student ID
or WeChat ID; loads any external subresource; links to a non-allowlisted origin;
has an image without `alt`; is missing `hreflang`; or has a broken internal link.
