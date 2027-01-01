# Legal gate report — humanoidbeat.com (2027-01-01)

Branch: `legal-gate-2027-01` · Draft PR only · **Do not merge · Do not deploy**

Operator: Joshua Israel Ventures LLC. Live site (Cloudflare Pages) is **ahead** of this repo (daily news generated elsewhere). All 20 most recent live articles sampled for this report are **live-only** (not in `content/articles.json` as of this branch). Repo-side fixes are in the generator; live ports remain for Joshua.

## Overlapping open PRs

| PR | Title | Overlap |
|---|---|---|
| [#54](https://github.com/joshuaofisrael/humanoid-news/pull/54) | Count GA4 visits with Consent Mode v2 | Consent/GA4 — less conservative than this PR (still loads gtag before choice; analytics granted outside EEA by default) |
| [#53](https://github.com/joshuaofisrael/humanoid-news/pull/53) | Fix GA4 recording, noindex one-story topics, stronger sources | Analytics / sourcing |
| [#55](https://github.com/joshuaofisrael/humanoid-news/pull/55) | Expand thin pages and add three sourced guides | Content (low overlap) |
| [#56](https://github.com/joshuaofisrael/humanoid-news/pull/56) | Evidence matrix / cost-per-hour tool | Tracker wording |

## Issue table

| domain | exact URL | observed issue | priority | current evidence | fix made | test results | unresolved / owner |
|---|---|---|---|---|---|---|---|
| humanoidbeat.com | https://humanoidbeat.com/ (live head) | GA4 `gtag.js` + AdSense `adsbygoogle` + CF beacon load before consent; live banner grants analytics by default outside EEA | P0 | Live first-load: 27 tracking requests in US Playwright context before interaction; head includes `pagead2` + `gtag/js` | Repo: removed hard-coded tracking tags; Accept/Reject banner + Cookie settings + GPC=reject; scripts inject only after Accept; `page_location` stripped of query; ads after Accept requested as NPA only | Local consent test **pass** (US + EEA-like locales); live still fails until deploy | Deploy approval: **Joshua**; Google-certified CMP for personalized EEA/UK/CH ads: **Joshua** |
| humanoidbeat.com | Live top-20 `/news/*` (Dec 2025–31 sample) | AI captions reduced to bare **Source** (212 Source-only captions across sample); AI label missing in context | P0 | Live figcaptions = `Source` only; image-policy FAQ says Source link | Generator captions restored to **AI-generated image · Image policy**; image-policy text updated; legal_gate requires `ai:true` for AI heroes | Built article checks pass (`ci/legal_pages_check.py`) | Live-only port: **Joshua** / publishing bot |
| humanoidbeat.com | Live articles (all sampled) | No Announced / Reported / Confirmed evidence UI | P0 | No `ev-*` badges; incidental words only | Added `evidence_status` on all 121 repo articles; badge + plain-language note on cards/pages; standards page defines labels; legal_gate requires status | Build + legal_pages_check pass | Live articles need field when ported: **Joshua** |
| humanoidbeat.com | Live sources blocks | Source links often lack explicit timestamps in listing | P0 | e.g. Tesla Gen3 sources are titles without machine dates; MetaSoul better (dated press release) | Source renderer shows Source date / Accessed; backfilled `date`/`accessed` on repo sources; legal_gate flags undated source sets | legal_pages_check pass | Live port + primary-source dating: **Joshua** |
| humanoidbeat.com | https://humanoidbeat.com/news/agibot-unveils-nora-… ; moonshot-kimi-… ; robbyant-… ; ubtech-molly-… | Absolute / overconfident phrasing (`world's first`, `officially`, `confirmed`) on live copy | P0 | Live sample abs hits on those slugs | Repo: softened Xinhua/NVIDIA “world's first” to attributed company claims + Announced; standards forbid absolute guarantees; gate tightens headline absolute language | Repo articles rebuilt | Live story rewrites: **Joshua** / editorial |
| humanoidbeat.com | https://humanoidbeat.com/news/metasoul-sim-early-access-january-4-robot-personalities-simulated-homes | YouTube footage embed (“courtesy of MetaSoul Inc.”) without licence proof in repo | P0 | Live embed `youtube-nocookie.com`; courtesy caption ≠ licence | `_legal_hold/README.md` + `license-manifest.csv` row **none found**; `LEGAL_HOLD_THIRD_PARTY_MEDIA`; image-policy forbids logos/footage without proof | Manifest includes hold row | Written licence or remove embed: **Joshua** / counsel |
| humanoidbeat.com | Company logos / press photos / drone footage generally | Live image policy allows press/CC photos; risk of unlicensed republication | P0 | Live image-policy text mentions press/CC; sample alts often AI but captions unclear | Policy tightened; provenance remains 100% `ai-generated` in repo; hold for third-party media without proof | `license-manifest.csv` 161 rows | Any live non-AI asset audit: **Joshua** |
| humanoidbeat.com | Article pages | Corrections notice not prominent on every story | P0 | Footer + sources mention only | On-article corrections aside + contact path; corrections page text updated; two accuracy corrections logged 2027-01-01 | legal_pages_check pass | Live port: **Joshua** |
| humanoidbeat.com | https://humanoidbeat.com/privacy.html | Policy text did not match actual pre-consent script loading / claimed Google-only banner | P0 | Live privacy: GA loads every visit; analytics on by default outside EEA; AdSense after Accept | Privacy rewritten to match conservative Accept-only script loading, GPC, NPA, CMP gap | legal_pages_check pass | Certified CMP decision: **Joshua** |
| humanoidbeat.com | https://humanoidbeat.com/ads.txt | Must keep publisher line intact while gating ads | P0 | Live has `pub-5681559774142917`; repo had emptied ads.txt | Restored ads.txt publisher line; script still gated | legal_pages_check pass | no finding beyond deploy |
| humanoidbeat.com | Home / privacy / sample article | WCAG 2.2 AA target | P1 | axe on local home+privacy: 0 violations; article: 1 moderate landmark nested aside | No serious/critical axe findings | `ci/a11y_scan.py` pass | Manual keyboard/SR review: **Joshua**; nested `<aside>` cleanup optional |
| humanoidbeat.com | Legal pages inventory | Terms, privacy, disclaimer, corrections, standards, contact, image-policy present | monitor | Crawl of named legal URLs 200 | Left intact; accuracy/consent/AI text updated only where needed | legal_pages_check: **no finding** on missing pages | Monitored contact inbox / FormSubmit: **Joshua** |
| humanoidbeat.com | Repo AI image corpus | Rights evidence for illustrations | monitor | `content/image-provenance.json` 157/157 `ai-generated` | Manifest lists each with proof pointer; no third-party photo in repo | license-manifest generated | Prompt/legacy gaps remain documented in provenance: monitor |
| humanoidbeat.com | COPPA / child-directed | N/A for this news domain (not an animal/classroom site) | monitor | Adult tech news positioning | no change | — | **no finding** for child-directed scope on this domain |
| humanoidbeat.com | Hazardous how-to / clinical outputs | N/A focus | monitor | News site; legal_gate rule 5 patterns remain | no change | — | **no finding** for MortarSmash-class tools (not present) |

## Live top-20 sample (2027-01-01)

Fetched lightly with identifying UA; robots.txt allow. All 20 absent from this repo checkout:

1. metasoul-sim-early-access-january-4-robot-personalities-simulated-homes  
2. tesla-reveals-optimus-gen-3-autonomous-soccer-no-teleop  
3. xiaomi-robotics-2-humanoids-fold-3294-boxes-20-hours  
4. zeroth-m1-5000-consumer-humanoid-robots-suzhou-factory  
5. 1x-starts-neo-home-humanoid-deliveries-friends-family-developers-2027  
6. china-legged-robot-export-licences-take-effect-december-29  
7. agibot-unveils-nora-humanoid-embodied-ai-idol-commercial-2027  
8. robbyant-ant-group-raises-6-billion-yuan-series-a-embodied-ai  
9. unitree-open-sources-dex5-s-pen-spinning-teleoperation-skills-github-supermimic  
10. samsung-first-in-house-humanoid-robots-ces-2027-jan-4-human-reference-humanoid-extreme  
11. soop-unveils-supers-humanoid-robot-films-livestreams-dances-viewer-donations-streamer-awards  
12. ubtech-industrial-humanoid-cumulative-rollout-exceeds-5000-one-year-after-1000th  
13. kawasaki-ceo-yasuhiko-hashimoto-factory-humanoids-almost-meaningless-mass-production-ft  
14. ubtech-molly-tea-robot-tea-shop-shenzhen-opens-december-28-walker-c1-robotic-arms  
15. agibot-chimelong-daily-robot-parade-101-robot-finale-33-x2-humanoids  
16. magiclab-denies-dreame-sale-rumors-operations-financing-continue-jdcom  
17. moonshot-kimi-embodied-ai-team-about-10-people-robotic-arms-latepost  
18. bundeskartellamt-clears-tesla-acquire-parts-emag-humanoid-robot-production  
19. xpeng-robotics-rd-team-exceed-1000-2027-jacky-gu-hardware-mass-production  
20. knr-systems-super-humanoid-2-9-meters-2-tons-600-kg-two-arm-lift  

**live-only content, fix must be ported** after approval.

## Tests actually run

| Test | Result |
|---|---|
| `python3 build.py` | Pass — 121 articles, legal gate 0 held |
| `python3 ci/consent_test.py` | Local **pass** (en-US + de-DE; GPC). Live before_interaction tracked_count=**27** (expected until deploy) |
| `python3 ci/a11y_scan.py` (axe-core) | Home 0, privacy 0, sample article 1 moderate (`landmark-complementary-is-top-level`); 0 serious/critical |
| `python3 ci/legal_pages_check.py` | Pass — consent markers, AI labels, evidence badges, corrections notice, ads.txt, local links |
| `license-manifest.csv` | 161 asset rows written |

## Unverified / remains open

- Real EEA geo-IP behaviour (locale/timezone only).  
- Google-certified CMP for personalized ads in EEA/UK/CH.  
- Written licences for any live third-party footage/photos/logos.  
- Port of generator fixes onto live-only Dec 2026+ articles.  
- Counsel review of Terms / advertising disclosures.  
- This PR does **not** claim zero risk or legal compliance.
