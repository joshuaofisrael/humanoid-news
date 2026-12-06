# Humanoid News (humanoidbeat.com)

Static humanoid-robotics news site, owned and operated by Joshua Israel Ventures LLC.
GitHub Pages serves `docs/` from `main`. `docs/` is **generated** — never edit it by hand.

```
build.py                 generator (python3 build.py; needs Pillow + cairosvg)
content/articles.json    all articles (the only content file the daily routine edits)
src-img/                 source photos (originals; only the processed versions are published)
assets/                  style.css, app.js (copied to docs/assets)
images.md                auto-generated: source + licence per image
docs/                    published site (built output, plus CNAME)
```

Setup once: `python3 -m venv v && v/bin/pip install pillow cairosvg && v/bin/python build.py`

## Config (top of build.py)
- `SITE_URL` – the one place for the domain (currently `https://humanoidbeat.com`, no trailing slash). `docs/CNAME` must match.
- `EMAIL` – public contact address. **Empty on purpose** until Joshua supplies one: while empty, the Contact/Corrections pages show only the GitHub issues link (`ISSUES`). Never publish a placeholder address.
- `FORM_TO` – recipient of the contact form (FormSubmit.co). Used only on `contact.html` (form `action` + `data-ajax`). The plain address is in page source until FormSubmit's random alias is available after activation; then replace the value of `FORM_TO` with the alias (alias works at both `https://formsubmit.co/<alias>` and `/ajax/<alias>`). Do not put this address anywhere else on the site.
- `CF_BEACON_TOKEN` – Cloudflare Web Analytics token. Set the constant or the env var `CF_BEACON_TOKEN=xxxx python3 build.py`. When set, every page gets the beacon script before `</body>` and the Privacy page mentions it. Empty = no analytics.
- `INDEXNOW_KEY` – matches the key file in `docs/`; `ci/indexnow_ping.py` reads it (and `SITE_URL`) straight from this file, no separate config.

## Daily routine

### 1. Add a news article
Append an object to `content/articles.json` (newest order is handled automatically):
```json
{"slug":"short-kebab-slug","date":"2026-10-23","updated":"2026-10-23","cat":"Figure",
 "title":"...","summary":"One-sentence answer, <=160 chars, attributed ('according to X').",
 "body":["<strong>Short answer:</strong> ...","Paragraph 2 ...","..."],
 "analysis":["Optional. Clearly labelled opinion/analysis paragraph(s)."],
 "disclaimer":"Required for funding/stock/earnings/regulatory items; optional otherwise.",
 "sources":[{"title":"Publisher: headline","url":"https://..."}],
 "publish_at":"2026-10-29T11:00:00+00:00",
 "image":{ ... see below ... }}
```
Topic hubs in `build.py` (`HUB_DEFS`) stay indexable only when a hub matches at least three stories. A hub that matches exactly one story is still written, with `noindex`, and it is left off the topics index and the sitemap.

`publish_at` is optional. When it is set (ISO-8601, UTC), `build.py` keeps the article out of the site until that instant. The GitHub Actions workflow `.github/workflows/publish-scheduled.yml` runs at 11:05, 15:05 and 19:05 UTC, rebuilds, and commits `docs/` only if a due article is not on the site yet. On 29 October 2026 London is UTC+0, so those runs are five minutes after 11:00, 15:00 and 19:00 UK time, late enough that the post is due and not early. Preview a later clock locally with `PUBLISH_AS_OF=2026-10-29T19:30:00+00:00 python3 build.py` (do not commit that preview output).
**Editorial rules (mandatory; also shown on /standards.html):**
1. **Fetch the real sources first** (open every URL; don't rely on search snippets). Every fact, number, date and quote must appear in a cited source. Use the source's publication date (not an estimate) and the event date as stated.
2. Prefer primary sources (company/regulator release, filing, research paper, or a first party demonstration) plus one reputable outlet. When one of those exists, cite it ahead of a post on X or an aggregator rewrite. Say who said it: "according to X", "X said", "the company says". Mark company claims as the company's own. The public byline is `Humanoid Beat editorial team` (set as `BYLINE` in `build.py`). Do not use a personal name.
3. Original wording; never copy or closely paraphrase a source. At most one brief quote (about 15 words or fewer), attributed.
4. No stated or implied wrongdoing, fault or incompetence about any named person or company unless an authoritative source says it, and then attribute it. No speculation about individuals.
5. Opinion/analysis/speculation goes only in `analysis` (rendered under an "Analysis" label). Never mix it into `body`. If it isn't in a source and isn't labelled analysis, leave it out. When in doubt, leave it out.
6. Funding, earnings, stock or regulatory items need a `disclaimer` (company's own claims, not independently verified; not investment/legal advice). No health/legal/financial advice stated as fact.
7. Every article must have `sources` (rendered as the Sources section) and `updated` (rendered as "Last updated"; set it to the date of every later change, and describe significant fixes on the Corrections page).
8. Images: AI-generated photoreal, generic, no real identifiable people or real news events, captioned "AI-generated image" (see below). No third-party images.
9. Contact: `contact.html` has a working contact form (name, email, message; honeypot `_honeypot`; `_captcha=false`; subject "HumanoidBeat contact"; AJAX submit with on-page thank-you, plain POST + `_next` fallback), plus the GitHub-issues link. Never remove the form, the honeypot, or the privacy line; don't add the form address to other pages.
10. Before pushing, re-read the article against its sources one last time. Remove anything you cannot trace.

### 2. Add a "why it's trending" post
Same as an article plus two fields:
```json
"kind":"trending",
"why":["Bullet: what happened and who is driving attention (cite a source)","Bullet: what to watch next"]
```
It gets a "Trending" tag, a highlighted "Why it's trending" box on the page, and appears in the "Why it's trending" section on the home page (latest 4). Bullets must be verifiable from `sources`; don't invent metrics (views, searches) you haven't seen.

### 3. Images (house rule: AI-generated hyper-realistic photos)
Every article gets one AI-generated, hyper-realistic 16:9 photo, supplied as a file via `/workspace` (e.g. `/workspace/humanoid-assets/<name>.jpg`, ideally 1920x1080 or at least 1280x720). Steps:
1. Copy it into `src-img/` (e.g. `cp /workspace/humanoid-assets/x.jpg src-img/<slug>.jpg`).
2. Add to the article in `content/articles.json`:
   `"image":{"src":"src-img/<slug>.jpg","crop":[0,0.05,1.0],"ai":true,"alt":"Describe what is visible","note":"Generic AI-generated scene; not a photo of the actual product/event"}`
   `crop` = `[left, top, width]` as fractions of the source; height is derived (1200:630). Check the crop visually.
3. The build outputs a 1200x630 JPEG (og:image/twitter), plus 600w/1200w WebP (lazy-loaded, width/height set) and shows the caption **"AI-generated image"** under the picture. Captions are automatic for `"ai":true`; never remove them.
4. `images.md` is regenerated on every build with the licence note "generated; rights held by the site owner (see terms.html)". Open items go in `TODO_IMAGES` at the top of `build.py` (they print under "TODO" in `images.md`).
- AI photos must depict generic scenes: don't depict real people, real logos or a specific real product/event as if it were a photograph of it. Say so in `note` when the article is about a specific robot.
- **All images must be photoreal** (no cartoons, vector art or illustrations). The old generated-illustration (`art`) option has been removed from `build.py`; if no photo has been supplied yet, publish the article without an image rather than using an illustration. Third-party images are not used (no stock-agency, press or CC images).
- Homepage hero: `src-img/humanoid-hero-photo.jpg` (1200/1920 WebP + JPEG, preloaded for LCP) and also the default og:image. To change it, replace that file and rebuild.

### 3b. Inline images (AI-generated, throughout each article)
House rule for every news article: a hero plus an AI-generated inline image roughly every 2-3 paragraphs (short articles: at least one, after paragraph 2).
1. Grok Bot generates the picture and saves it as `/workspace/humanoid-assets/<article-slug>-N.jpg` (N = 1, 2, ...; 16:9, at least 1280 px wide). Never generate or use images of real people, real logos on products, or fabricated events; keep scenes generic and say so in `note`.
2. In the article in `content/articles.json` add (one object per image):
   `"inline_images":[{"file":"<slug>-1.jpg","alt":"Descriptive alt text of what is visible","caption":"Scene: ... (optional)","insert_after_paragraph":2,"brief":"prompt/scene description for the generator","note":"Generic illustration; not a photo of ..."}]`
   - `file`: name inside `/workspace/humanoid-assets/` (or an absolute path).
   - `insert_after_paragraph`: 1-based; `2` puts the figure after the second paragraph of `body`. Several images may use different numbers.
   - `alt`: required, descriptive, plain text. `caption`: optional description; the build always appends **"AI-generated image"**.
   - `brief`: optional, only used for the TODO list in `images.md`.
3. Run the build. It copies the source to `src-img/inline/`, writes `docs/img/<slug>-N-600.webp` and `-1200.webp` (width 1200, height from the source aspect), emits `<figure class="inl">` with srcset, `width`/`height`, `loading="lazy"`, the caption, and adds the image to the article's JSON-LD.
4. `images.md` lists every built inline image with licence "generated; rights held by the site owner (see terms.html)". Entries whose file is not there yet are skipped (the site still builds) and listed under "TODO (images)" in `images.md`; the build prints `[inline pending]`.
5. Check the figure visually, then commit including `src-img/inline/`.

### 4. Build, commit, deploy, ping
```bash
python3 build.py
git add -A && git commit -m "Add: <title>" && git push
```
Pages redeploys in about a minute. Pushing to `main` with changes under `docs/` fires `.github/workflows/indexnow-on-push.yml`, which runs `ci/indexnow_ping.py` to POST the changed URLs plus both sitemaps to IndexNow (`api.indexnow.org/indexnow`, using the key file above). `publish-scheduled.yml` pings the same way after its own commits (bot-token pushes don't trigger `on: push`, so it can't rely on that workflow). To ping by hand: `python3 ci/indexnow_ping.py` (auto-detects changed `docs/*.html` vs `HEAD`), or add `--dry-run` to see the payload without sending it.

## Changing the domain
Edit `SITE_URL`, run `python3 build.py`, update `docs/CNAME`, push, set the domain in repo Settings → Pages, enforce HTTPS, resubmit sitemap/IndexNow.

## Accessibility / performance notes
Dark theme tuned for WCAG AA contrast, visible focus rings, skip link, `prefers-reduced-motion` disables all animation, no external fonts or libraries, ~3 KB JS, external cached CSS.

## Legal-hold gate (mandatory, since 27 Oct 2026)

`build.py` runs `legal_gate.py` before rendering anything, and `ci/legal-gate.yml` is a ready GitHub Actions check (move it to `.github/workflows/` to activate; the bot token lacks the workflow scope). Full rule: `/workspace/content-review/RULE.md`.

- Every article needs at least one real http(s) source URL, or it is held (rule 4).
- Every image needs a record in `content/image-provenance.json` whose sha256 matches the file. For a new own AI image, record it with its generation prompt straight after generating it:
  `python3 legal_gate.py record-image src-img/<slug>-hero.jpg "<the exact prompt used>"`. (Inline images: run it on `src-img/inline/<file>` after the first build copies it.) An image with no record, a changed file, or a third-party image without documented permission is held (rule 3). Hero images must keep `"ai": true` so the "AI-generated image" caption renders.
- Pattern flags for allegations (1), personal/sensitive info (2), high-impact advice (5), election info (6), misleading headlines (7) and legal complaints or restrictions (8).
- A flagged item gets status HOLD_REVIEW: it is not rendered, a draft goes to `/workspace/content-review/drafts/humanoidbeat/`, and one line is appended to `/workspace/content-review/queue.jsonl`. It publishes only once Joshua approves that exact version (sha256 record in `approvals.jsonl`), or, for moderate-only holds (rules 3, 4, 5, 7), after a proper fix plus a SAFE independent ChatGPT review logged in `moderate-clearances.jsonl`. Bots never write approvals. Do not soften an allegation to get past the gate.
- `content/legal-baseline.json` lists the articles that were live when the gate went in; unchanged ones keep rendering even if a pattern changes (flags are logged, nothing is unpublished automatically). Editing one re-checks it.
- `python3 legal_gate.py scan` lists flags for every article without building.
