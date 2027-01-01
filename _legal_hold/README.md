# Legal hold notes (reversible)

This folder records reversible holds for the 2027-01 legal-gate sprint on humanoidbeat.com.
Nothing here deletes published URLs. Live Cloudflare Pages content that is ahead of this repo
must be ported separately after owner approval (do not deploy from this PR).

## Active holds / gates

| Flag / hold | Default | Effect |
|---|---|---|
| `LEGAL_HOLD_TRACKING_UNTIL_CONSENT` | true | GA4, AdSense and Cloudflare beacon scripts are not fetched until Accept (`assets/app.js`). |
| `LEGAL_HOLD_ADSENSE` | false | After Accept, AdSense may load as **non-personalized only** (no certified CMP yet). Set `true` to keep ads fully off. |
| `LEGAL_HOLD_THIRD_PARTY_MEDIA` | true | Third-party photos/logos/footage without `credit` + `license` + `source_url` are not credited as cleared; AI captions stay mandatory. |

## Live-only media (not in this repo)

Sampled 2027-01-01 from the live top 20:

- Most live article captions are a bare **"Source"** link (AI label missing in context). Repo generator restored **"AI-generated image · Image policy"**. Port required on live.
- `metasoul-sim-early-access-january-4-robot-personalities-simulated-homes` embeds YouTube footage captioned "courtesy of MetaSoul Inc." Licence proof is not in this repo → treat as held until a written licence is filed in `license-manifest.csv` / image provenance.
- Absolute phrasing on live stories (e.g. AGIBOT "world's first", Moonshot "confirmed"/"officially") needs Announced/Reported relabel when ported.

## Overlapping open PRs (do not merge this one)

- #54 Count GA4 visits with Consent Mode v2 — less conservative (still loads gtag before choice; analytics granted outside EEA by default).
- #53 Fix GA4 recording / content quality
- #55 Expand thin pages
- #56 Deployment tracker / cost tool
