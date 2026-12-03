# PROGRESS

Memory for this project. Newest state first.

## 2026-12-03 — Owner rewrite, translated into Chinese

The owner rewrote the English copy and asked for the Chinese side to match.
Some of his edits had been typed into the generated `docs/index.html`; they are
folded into `data/profile.yaml` and `templates/home.html` here, so the next
build keeps them.

**Rewritten, both languages**

- Bio (`basics.summary`): new statement of direction — AI Safety, reward
  hacking, ethics and theology, plus the FaceMeta deployment. The owner sent a
  second version the same day, which adds the Reinforcement Learning paragraph;
  that version is published. The rank sentence moved out of the bio.
- Section label: "CS junior at HIT Shenzhen (2/118) …".
- **Cohort corrected: 137 → 118** at the owner's word. The derived "top 1.5%"
  claim was restated as "top 2%" where it sat beside the rank (education note,
  award context, both SEO descriptions): rank 2 of 118 is 1.69%, so "top 1.5%"
  no longer held. No rank claim appears in the bio.
- Mongolian name spelling corrected to `Энхтөр Ялалт`.
- Research interests replaced with three research directions (AI safety,
  computer vision for face recognition, AI cybersecurity).
- All three case studies: "What I did" shortened, "What I learned" turned into
  named skill/lesson lists. Aegis and NOMIN now list what was learned as
  labelled items rather than prose; FaceMeta's four labelled items were added on
  the second pass (computer vision, containerisation, Android, network).

**Home-page structure**

- **The four-number strip is gone.** Rank, automated tests, the Fall 2026
  deployment and the tutoring attendance figures no longer appear as tiles.
  Research Interests moved into that slot, directly under the hero and above the
  bio; the duplicate section at the foot of the page was removed. `build.py` no
  longer builds the strip and the `.highlights`/`.highlight` rules were deleted
  from `styles.css`. Rank now survives only in the education line.
- Experience and Leadership entries no longer carry bullet highlights. The
  `highlights` blocks were removed from `data/profile.yaml` and the template
  now renders the list only if one exists.
- The Skills section is no longer rendered. `skills` and `languages` stay in
  `data/profile.yaml` (facts are kept, nothing is invented); the section can be
  restored by re-adding it to `templates/home.html`.
- Honors and Awards reworded: the Universiade scholarship now names its
  foundation and the 105-overseas-students-a-year basis, the Guangdong and
  International Star entries lost their qualifiers, and "Academic Scholarship"
  became "HITSZ Major Award Academic Scholarship". Award separators are now
  language-aware (`，`/`。` on the Chinese page).
- The footer stays. `docs/index.html` had lost it along with its closing tags,
  which read as an unfinished hand edit rather than a decision.

**Third pass (same day)**

- The bio has its own heading (`Bio` / `简介`) and now sits above Research
  Interests, which moved down from the strip's old slot.
- The bio is two paragraphs. `home.html` splits `basics.summary` on blank lines
  and emits one `<p class="lede">` per paragraph; the Chinese side switched to a
  literal block (`|-`) so the paragraph break survives without a stray space.
- Selected Projects: the double rule under the "Selected Projects" heading is
  gone (`.project-list` no longer draws a top border) and the last project
  (Aegis) no longer draws a bottom rule.
- The gap between an entry's bold title line and the line beneath it (Education,
  Experience, Leadership) went from 0.8 rem to 0.15 rem.

**Recovered:** the owner's second edit began from an older copy of
`profile.yaml`, which silently reverted the awards wording, the three research
directions and the bullet removals. He confirmed that was not intended; the
newer content was restored from the previous commit and his new label and bio
re-applied on top.

**English fixes** (typos only, meaning untouched): *delibrately → deliberately*,
*accross → across*, *inspirted → inspired*, *Most notibly → Most notably*,
*full stack → full-stack*, *the HIT's → HIT's*, *Docker contained → Docker
containerised*, missing trailing newline in `nomin.md`.

**Known inconsistency, not resolved by this pass:** the FaceMeta case study now
says the system was *tested live* for international students in Fall 2026, while
its tagline and metric still describe the deployment as official. Only the prose
was rewritten; the numbers were left alone rather than guessed. The NOMIN page
has the mirror-image problem: its case study now claims the full stack and the
UI/UX, but `role` in `profile.yaml` still says "Backend and retrieval pipeline".

`python build.py` emits 11 pages; `python scripts/check_site.py` passes.

## 2026-12-03 — Demo videos, and a split size budget

The FaceMeta recording arrived as a 159 MB GIF; it was shrunk to a 1.75 MB GIF
and published, then replaced by the owner's MP4s (`facemeta.mp4`,
`nomin.mp4`), which are smoother and smaller per second.

- `build.py` now looks for `assets/img/<slug>.mp4`, then `.webm`, then `.gif`,
  and `templates/project.html` renders a `<video controls preload="metadata"
  loop muted playsinline>` when a video exists.
- `check_site.py` splits the weight gate: **page weight 2.5 MB** (HTML, CSS,
  images — everything a reader downloads) and **media 25 MB** (mp4/webm/gif).
  Counting a 15 MB video inside the old 2.5 MB total would have failed every
  build; the split keeps the intent of the gate instead of raising it wholesale.
- README's "add a demo" section now leads with video and treats GIF as a
  fallback.

## 2026-12-02 — The CV removed entirely

The owner found sensitive information in his CV document after it had been
published, and asked for the CV to be gone from the site and from history.

**What was removed**

- `assets/cv/enkhtur-yalalt-cv.pdf` — deleted from the working tree.
- The `/cv/` and `/cv/print/` pages, the CV templates and the CV nav item.
- Every "CV (PDF)" download link, and the "Full CV" link on the home page.
- `scripts/check_site.py` used to hold the phone number and student ID as a
  literal blocklist. That was itself a disclosure, so it now checks patterns
  instead: any 11-digit run, any `20XXXXXXXX` number, any `wxid_` handle. No
  private value appears anywhere in the repository.

**History.** Deleting the file is not enough: it stayed fetchable in every
previous commit. As with the earlier project withdrawal, the repository was
deleted and re-created, and a single clean commit was pushed. No object from
the old history exists on the remote.

**Verified:** `python build.py` emits 11 pages; no `.pdf` exists in the
repository or in `docs/`; a full-tree scan for the phone number and student ID
returns nothing outside the pattern guards; `/cv/` on the live site returns 404.

If a CV is ever wanted again, it must be redacted first — no phone number, no
student ID, no WeChat handle.

## 2026-12-02 — Simplification pass

Owner feedback: the classical dressing read as pretentious, the type was too
small, the page too airy, and the projects carried too much text.

- Times New Roman only; the Chinese pages use SimSun beside it.
- Removed: small caps, letter-spacing, roman numerals, bronze accents, the
  lozenge ornament. Rules are the only decoration left.
- Body text is 18 px; nothing renders below 17 px.
- Section spacing roughly halved; the page is tighter.
- Case studies cut from ~600 words to **two paragraphs**: *What I did* and
  *What I learned*. The results table, figure placeholder, TL;DR, context,
  approach, challenges and limitations sections are gone.
- Each project page now carries a bordered **GIF demo** slot. Drop
  `assets/img/<slug>.gif` in and the build swaps the placeholder for the
  animation.
- The masthead no longer repeats the name; it is just the nav.

Nothing else changed: still zero JavaScript, no web fonts, same routes, same
data file.

## 2026-12-02 — Visual pass: white paper, classical serif, ornament

Superseded by the simplification pass above. Kept for the record: small-caps
section labels with roman numerals, a lozenge ornament, a four-number
highlights strip and a ruled project list. `build.py` also gained a resilient
`clean_output()` in this pass — Windows occasionally keeps a lock on freshly
written files, which made `shutil.rmtree(docs)` fail and left builds
half-finished.

## 2026-12-02 — Redesign: printed-CV layout, serif, no JavaScript

The first build looked like a generated product page — cards, pills, metric
tiles, an icon button, two-column education/awards. It was replaced with a
single column of serif text modelled on the academic pages the owner pointed
at (<https://shuoyang-1998.github.io/>).

**What changed**

- `assets/css/styles.css` rewritten: Times New Roman for Latin, Song/SimSun for
  Chinese, 17px, one 46rem column, thin rule under each `h2`, no cards, badges,
  shadows, icons or accent blocks.
- Home page now follows the CV order: Short Bio, Education, Experience,
  Leadership, Selected Projects, Honors and Awards, Research Interests, Skills.
  Education and awards are plain single-column lists.
- The top of the page carries name, degree, affiliation, portrait, and one line
  of links: **CV (PDF) · GitHub · LinkedIn · Email**.
- The theme toggle, `assets/js/theme.js` and the Inter webfont were deleted.
  **The site now ships zero JavaScript** and no font files; transfer dropped
  from 1091 KB to 708 KB.
- Navigation reduced to three plain text links plus the language link.

**Fixes found by rendering it**

- Chinese degree lines read "工学学士 in 计算机科学与技术"; the connector is now
  language-aware ("计算机科学与技术 · 工学学士").
- Folded YAML scalars (`>-`) were inserting a space mid-sentence in Chinese
  prose. The three affected `zh` strings are single-line now, and `README.md`
  warns about it.
- A duplicated "Shenzhen" in the experience block (company name plus location).

## 2026-12-02 — FaceMeta corrected to semester re-registration

The case study originally said the system was adopted for the Fall 2026
"international intake", which is wrong: it is for **semester re-registration**,
which every student must complete at the start of each semester even if they
never left campus. It is not an admissions or orientation step for complete
newcomers. Fall 2026 covered international students; from Spring 2027 it covers
all students, local and international. TL;DR, tagline, summary, metric context,
home-page highlight and both case studies were rewritten accordingly.

## 2026-12-02 — One project withdrawn and purged

**Decision:** one project was removed from the site at the owner's request,
because it handles student imagery. It is not named here, and its case studies,
metrics, images and routes no longer exist anywhere in this repository or in its
history. Only the remaining projects are published.

**How the purge was done.** Rewriting history in place leaves unreachable
objects on the server that stay fetchable by SHA until GitHub garbage-collects.
So the repository was deleted and re-created, and a single clean commit was
pushed. No object from the previous history exists on the remote.

**What changed in the content:**

- `data/profile.yaml` — the withdrawn project's entry deleted; `aegis` promoted
  to featured so the home page keeps three cards; the summary and the role
  highlight now describe one shipped system, not two.
- `content/projects/{en,zh}/` — that project's case studies deleted.
- Home "Highlights" — a pipeline-performance card was replaced by the
  registration match gate (≤ 0.60 cosine, 0.10 margin).
- The FaceMeta case study no longer compares itself to an earlier system; the
  contrast is now stated generally.

**Verified:** `python build.py` emits 15 pages (was 17); the withdrawn project's
route directory does not exist; a scan of every generated `.html`, `.xml` and
`.txt`, and of every source file, for the withdrawn project's name and metric
strings returns zero matches; `python scripts/check_site.py` passes.

## 2026-12-02 — Site built and deployed

Live: <https://yangaote.github.io> — repository `YangAoTe/YangAoTe.github.io`,
GitHub Pages, branch `main`, folder `/docs`, HTTPS enforced.

### What exists

15 pages, both languages, generated from one data file:

| Route | EN | ZH |
|---|---|---|
| Home | `/` | `/zh/` |
| Projects index | `/projects/` | `/zh/projects/` |
| Case study × 3 | `/projects/<slug>/` | `/zh/projects/<slug>/` |
| CV (HTML) | `/cv/` | `/zh/cv/` |
| CV (print) | `/cv/print/` | `/zh/cv/print/` |
| 404 | `/404.html` | — |

Slugs: `facemeta`, `nomin`, `aegis`.

Also generated: `sitemap.xml` (with `xhtml:link` alternates), `robots.txt`,
`site.webmanifest`, `favicon.svg` + PNG fallbacks, and 10 Open Graph images
(1200×630, one per page per language).

### Verified by running it

```
$ python build.py
  CV PDF: 655 KB
Built 15 pages + 404 into ...\docs

$ python scripts/check_site.py
Checked 15 pages
  · TODO markers in output: 4
  · total output: 1734 KB (excluding the CV PDF: 1079 KB)
  · JavaScript shipped: 1530 bytes (theme toggle only)
All checks passed.
```

Per page the checker asserts: exactly one `<h1>`; `<title>` 15–75 chars; meta
description ≤ 160 chars; absolute canonical; `hreflang` en + zh-Hans + x-default,
all absolute; `<html lang>`; skip link; every `<img>` has `alt` and no external
origin; no external subresource of any kind; every internal link resolves to a
file; no non-allowlisted external origin; and none of the banned private strings
(phone number, student ID, WeChat ID).

Rendered and inspected headlessly at 375 px, 1100 px and 1280 px, both themes,
English and Chinese: home, projects index, a case study, the CV page and 404.
Three bugs were found this way and fixed: a raw dict printed as a heading on the
CV page, the header not fitting at 375 px, and a table header duplicating the
section heading.

### Decisions and deviations from the brief

1. **Astro → plain static HTML.** The brief specifies Astro + Playwright +
   Lighthouse CI. `pnpm install` did not complete on this machine: native
   `sharp`/`esbuild` binaries stalled for over 30 minutes with 21 of 23 packages
   downloaded. Lighthouse CI and Playwright would have inherited the problem.
   The site is 15 static pages, so a generator dependency added build risk
   rather than removing it. Replacement: `build.py` (Jinja2 + PyYAML +
   Python-Markdown) renders `data/` + `templates/` + `content/` into `docs/`,
   and `scripts/check_site.py` enforces the metadata, link, privacy and weight
   gates. Recorded here before the change, per the brief.
2. **No automated axe or Lighthouse run.** Both need Node/Chromium tooling that
   could not be installed. Contrast was designed against WCAG AA values in both
   themes, every page was rendered and visually checked, and the static checker
   enforces the structural rules. This is weaker than a real axe run and is
   stated plainly rather than claimed.
3. **MDX → Markdown** for case studies.
4. **The CV PDF is shipped, not generated.** The owner asked that the download
   be his own `CV_RESUME.pdf`, so `assets/cv/enkhtur-yalalt-cv.pdf` is served
   byte-for-byte and the print route remains an HTML view. No PDF is produced by
   the build, so the download cannot drift from the document he maintains.
5. **Repository is `YangAoTe.github.io`, not `YALALT.GITHUB.IO`.** GitHub Pages
   serves a *user* site at the root only from `<username>.github.io`; the account
   is `YangAoTe` and the `yalalt` username belongs to someone else. Confirmed
   with the owner, so `https://yangaote.github.io` is a root site with no base
   path.
6. **No Mermaid architecture diagrams.** Diagrams are described in prose; the
   figure slot holds a labelled placeholder. A renderer would reintroduce the
   dependency the pivot removed.
7. **OG images are generated at build time with Pillow**, not at request time.

### Open facts (deliberately left out, not estimated)

| Where | What is missing | Source |
|---|---|---|
| NOMIN case study | Final placement, number of teams, size of the indexed corpus. The owner's CV says "top X of X teams". | Owner |
| FaceMeta case study | Deployed accuracy and usage counts (students registered, terminals in service). Not finalised when the CV was written. | Owner |
| All three projects | Screenshots. All figures are labelled placeholders. | Owner — see shot list |

Nothing on the site shows a number that is not traceable to `data/profile.yaml`,
and every entry there came from: `CV_RESUME.pdf` (the newest file), the Chinese
backend CV (GPA, coursework, project detail, Chinese name 杨特), the LinkedIn
journey archive (programme outcomes and dates), the verified FaceMeta facts
supplied in the brief, or `photo.jpg`.

### Media still needed (shot list)

1. **FaceMeta** — terminal capture screen at 1080×1920 with the student's face
   blurred, plus one photo of a registration terminal in place.
2. **NOMIN** — the assistant answering a Computer Networks question, bilingual
   answer visible, 1440 px wide.
3. **Aegis** — architecture diagram, or the Yellow-tier approval prompt, 1440 px
   wide, no account numbers visible.

### Next

- Replace the three placeholders as screenshots become available.
- Fill the two open facts in `data/profile.yaml` when known.
- Optional: a Bilibili/YouTube demo link for FaceMeta (click-to-load facade only).

## 2026-12-02 — Discovery (superseded by the entries above)

Read `CV_RESUME.pdf`, the Chinese backend CV, the LinkedIn archive, the
`photo.jpg` portrait and the media tree. Confirmed with the owner: Chinese name
杨特; ranking 2/137 (top 1.5%), which supersedes the older "ranked #1 for three
semesters" note in the archive; portrait use approved; positioning line approved.

Privacy decision taken at this point: the media tree contains named student
rosters and photographs (`FACE/`, `Detection/`, `学生照片/`). None of it is used.
Only the owner's portrait is published.
