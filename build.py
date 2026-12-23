#!/usr/bin/env python3
"""Static site generator for Humanoid News (humanoidbeat.com).

Run:  python3 build.py        (needs Pillow; cairosvg only for the site icons)
Content: content/articles.json   Source images: src-img/   Output: docs/ (GitHub Pages)
See README.md for the daily routine (adding articles, images, 'why it's trending' posts).
"""
import json, os, html, datetime, shutil, re, csv

# ---------------------------------------------------------------- config
SITE_URL = "https://humanoidbeat.com"  # <-- ONLY place to change the domain
NAME = "Humanoid News"; LLC = "Joshua Israel Ventures LLC"; EMAIL = ""  # set a real address here when available; while empty the site shows the GitHub issues link instead
FORM_TO = "4497ee41a1200e746e967998473d21da"  # FormSubmit random alias (activated 23 Oct 2026); used ONLY on contact.html
ISSUES = "https://github.com/joshuaofisrael/humanoid-news/issues"; BUILD_DATE = "2026-10-23"
CF_BEACON_TOKEN = os.environ.get("CF_BEACON_TOKEN", "c57c4cfd589c401789eda8ad19dece62")  # Cloudflare Web Analytics token; "" = disabled
INDEXNOW_KEY = "7f3c2a9e4b1d4e8a9c6f0b2d5e7a1c34"
DESC = "Independent, answer-first news on humanoid robots: Tesla Optimus, Figure, Agility, Boston Dynamics, Unitree, 1X and more."
OUT = "docs"; ASSET_VER = "10"
# ----------------------------------------------------------------

TODO_IMAGES = []
SAME_AS = ["https://x.com/TheCharismaCat1"]  # verified real profiles only (Tech Beat Daily on X, the news account that posts HumanoidBeat stories)
A = json.load(open("content/articles.json", encoding="utf-8"))
# ---- LEGAL-HOLD GATE (Joshua's global rule, 27 Oct 2026; see legal_gate.py + README). Fails closed: if the gate
# cannot run, the build stops and nothing deploys. HOLD_REVIEW items are removed here and never rendered.
import legal_gate
legal_gate.mirror_approvals()
A, LEGAL_REPORT = legal_gate.apply(A)
HELD = {s for s, _, _ in LEGAL_REPORT["held"]}

def _parse_utc(s):
    when = datetime.datetime.fromisoformat(s)
    if when.tzinfo is None:
        when = when.replace(tzinfo=datetime.timezone.utc)
    return when.astimezone(datetime.timezone.utc)

def publish_clock():
    """Real UTC now, or PUBLISH_AS_OF (ISO-8601) when previewing a later build."""
    override = os.environ.get("PUBLISH_AS_OF", "").strip()
    return _parse_utc(override) if override else datetime.datetime.now(datetime.timezone.utc)

PUBLISH_NOW = publish_clock()

def article_due(a):
    raw = (a.get("publish_at") or "").strip()
    return True if not raw else _parse_utc(raw) <= PUBLISH_NOW

_scheduled = [a for a in A if not article_due(a)]
A = [a for a in A if article_due(a)]
def article_sort_key(a):
    raw = (a.get("publish_at") or "").strip() or a.get("date") or ""
    if "T" not in str(raw):
        raw = f"{raw}T00:00:00+00:00"
    try:
        return _parse_utc(str(raw))
    except Exception:
        return datetime.datetime.min.replace(tzinfo=datetime.timezone.utc)
A.sort(key=article_sort_key, reverse=True)
for a in _scheduled:
    print(f"  [scheduled] {a['slug']} waits until {a['publish_at']} (clock {PUBLISH_NOW.isoformat(timespec='minutes')})")

def published_html(a):
    """Visible published time. Articles with publish_at show the UTC clock; others stay date-only."""
    raw = (a.get("publish_at") or "").strip()
    if not raw:
        return f'<time datetime="{a["date"]}">{fd(a["date"])}</time>'
    when = _parse_utc(raw)
    stamp = when.strftime("%Y-%m-%dT%H:%M:%S+00:00")
    label = f"{fd(when.date().isoformat())}, {when.strftime('%H:%M')} UTC"
    return f'<time datetime="{stamp}">{label}</time>'

def published_iso(a):
    raw = (a.get("publish_at") or "").strip()
    return _parse_utc(raw).strftime("%Y-%m-%dT%H:%M:%S+00:00") if raw else a["date"]
PUB = {"@type": "Organization", "name": "HumanoidBeat", "url": SITE_URL + "/", "logo": {"@type": "ImageObject", "url": SITE_URL + "/logo.png", "width": 512, "height": 512}, "sameAs": SAME_AS}

def esc(s): return html.escape(s, quote=True)
def fd(d): return datetime.date.fromisoformat(d).strftime("%-d %B %Y")

MARK = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="14" fill="#0a0e14"/><rect x="1.5" y="1.5" width="61" height="61" rx="12.5" fill="none" stroke="#22d3ee" stroke-opacity=".35"/><path d="M20 22a6 6 0 0 1 6-6h12a6 6 0 0 1 6 6v14a6 6 0 0 1-6 6H26a6 6 0 0 1-6-6z" fill="none" stroke="#22d3ee" stroke-width="3"/><rect x="24" y="25" width="16" height="6" rx="3" fill="#a3e635"/><path d="M32 16v-5M26 42v6h12v-6M14 30h6M44 30h6" stroke="#22d3ee" stroke-width="3" stroke-linecap="round"/><circle cx="32" cy="10" r="2.5" fill="#22d3ee"/></svg>'

HERO_SVG = '''<svg class="hero-fx" viewBox="0 0 1200 520" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">
<g fill="none" stroke="#22d3ee" stroke-opacity=".55" stroke-width="2" class="flow"><path d="M560 60h180l40 40h160"/><path d="M1200 140h-160l-40 40h-90"/><path d="M620 470h160l50-50h140"/><path d="M1200 400h-120l-40-40h-80"/></g>
<g fill="#22d3ee"><circle class="pulse" cx="740" cy="60" r="5"/><circle class="pulse" cx="1000" cy="180" r="5" style="animation-delay:.6s"/><circle class="pulse" cx="780" cy="470" r="5" style="animation-delay:1.2s"/><circle class="pulse" cx="1040" cy="360" r="5" style="animation-delay:1.8s"/></g></svg>'''

# ---------------------------------------------------------------- images
IMG_DIRS_READY = False
def make_images(name, spec):
    """Create docs/img/<name>.jpg (1200x630, og), <name>-1200.webp, <name>-600.webp from a photo spec or generated art."""
    from PIL import Image
    os.makedirs(OUT + "/img", exist_ok=True)
    if True:
        im = Image.open(spec["src"]).convert("RGB"); W, H = im.size
        l, t, w = spec.get("crop", [0, 0, 1.0])
        cw = int(W * w); ch = int(cw * 630 / 1200); x = int(W * l); y = int(H * t)
        im = im.crop((x, y, x + cw, min(y + ch, H))).resize((1200, 630), Image.LANCZOS)
    im.save(f"{OUT}/img/{name}.jpg", "JPEG", quality=82, optimize=True, progressive=True)
    im.save(f"{OUT}/img/{name}-1200.webp", "WEBP", quality=76, method=6)
    im.resize((600, 315), Image.LANCZOS).save(f"{OUT}/img/{name}-600.webp", "WEBP", quality=74, method=6)

def clean_alt(s):
    return re.sub(r"\s*\(AI-generated image\)", "", s or "").strip()

def img_tag(name, alt, eager=False, sizes="(max-width:760px) 100vw, 520px", r=""):
    ld = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<img src="{r}img/{name}-1200.webp" srcset="{r}img/{name}-600.webp 600w, {r}img/{name}-1200.webp 1200w" sizes="{sizes}" '
            f'width="1200" height="630" alt="{esc(clean_alt(alt))}" {ld} decoding="async">')


# ---------------------------------------------------------------- inline images
ASSETS_DIR = "/workspace/humanoid-assets"
def make_inline(slug, n, spec):
    """Convert one inline_images entry. Returns dict(w,h,name) or None when the source file has not been supplied yet."""
    import shutil
    from PIL import Image
    f = spec["file"]
    p = f if os.path.isabs(f) else os.path.join(ASSETS_DIR, f)
    keep = os.path.join("src-img", "inline", os.path.basename(f))
    if os.path.exists(p):
        os.makedirs("src-img/inline", exist_ok=True)
        if os.path.abspath(p) != os.path.abspath(keep): shutil.copyfile(p, keep)
    elif os.path.exists(keep): p = keep
    else:
        print(f"  [inline pending] {slug}-{n}: {f} not found"); return None
    im = Image.open(p).convert("RGB"); W, H = im.size
    name = f"{slug}-{n}"; w = 1200; h = round(H * w / W)
    os.makedirs(OUT + "/img", exist_ok=True)
    im.resize((w, h), Image.LANCZOS).save(f"{OUT}/img/{name}-1200.webp", "WEBP", quality=76, method=6)
    im.resize((600, round(H * 600 / W)), Image.LANCZOS).save(f"{OUT}/img/{name}-600.webp", "WEBP", quality=74, method=6)
    return {"name": name, "w": w, "h": h, "w6": 600, "h6": round(H * 600 / W), "src": p, "srcw": W}

def inline_fig(m, spec):
    cap = f'<a class="src" href="{SITE_URL}/image-policy/">Source</a>'
    return (f'<figure class="inl"><img src="../img/{m["name"]}-1200.webp" srcset="../img/{m["name"]}-600.webp 600w, ../img/{m["name"]}-1200.webp 1200w" '
            f'sizes="(max-width:760px) 100vw, 720px" width="{m["w"]}" height="{m["h"]}" alt="{esc(clean_alt(spec["alt"]))}" loading="lazy" decoding="async">'
            f'<figcaption>{cap}</figcaption></figure>')

def is_ai(im): return bool(im.get("ai"))
AI_LICENCE = "generated; rights held by the site owner (see terms.html)"
def credit_html(im):
    if is_ai(im): return f'<a class="src" href="{SITE_URL}/image-policy/">Source</a>'
    s = f'Photo: {esc(im["credit"])}'
    if im.get("source_url"): s += f' · <a href="{esc(im["source_url"])}" rel="noopener">Source</a>'
    return s + f' · {esc(im["license"])}'

# ---------------------------------------------------------------- page shell
def page(path, title, desc, content, depth=0, ld=None, typ="website", image=None, base=None, extra_head=""):
    if path.startswith("news/") and path[5:-5] in HELD:
        raise SystemExit(f"LEGAL GATE: refusing to render held item {path}")
    r = base if base is not None else "../" * depth
    url = SITE_URL + "/" + (path[:-10] if path.endswith("index.html") else path)
    og = image or {"url": f"{SITE_URL}/img/og-default.jpg", "alt": NAME + ": humanoid robot news"}
    more_ld = ld if isinstance(ld, list) else ([ld] if ld else [])
    lds = [{"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": SITE_URL + "/", "publisher": PUB}] + more_ld
    beacon = f'<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon=\'{{"token": "{CF_BEACON_TOKEN}"}}\'></script>' if CF_BEACON_TOKEN else ""
    robots = "noindex" if path == "404.html" else "index,follow,max-image-preview:large,max-snippet:-1"
    h = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><link rel="canonical" href="{url}">
<meta name="robots" content="{robots}"><meta name="theme-color" content="#0a0e14">
<meta property="og:type" content="{typ}"><meta property="og:site_name" content="{NAME}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{og['url']}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{esc(og['alt'])}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc)}"><meta name="twitter:image" content="{og['url']}"><meta name="twitter:image:alt" content="{esc(og['alt'])}">
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('consent','default',{{'analytics_storage':'denied','ad_storage':'denied','ad_user_data':'denied','ad_personalization':'denied','wait_for_update':500}});gtag('js',new Date());gtag('config','G-4Q07ZSQ88T');</script><script async src="https://www.googletagmanager.com/gtag/js?id=G-4Q07ZSQ88T"></script>
{extra_head}<link rel="icon" href="{r}favicon.svg" type="image/svg+xml"><link rel="icon" href="{r}favicon-32.png" sizes="32x32" type="image/png"><link rel="apple-touch-icon" href="{r}apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="{NAME}" href="{r}feed.xml"><link rel="stylesheet" href="{r}assets/style.css?v={ASSET_VER}">
""" + "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in lds) + f"""</head><body>
<a class="skip" href="#main">Skip to content</a><div class="progress" aria-hidden="true"></div>
<header class="site-h"><div class="w"><a class="logo" href="{SITE_URL}/" aria-label="{NAME} home">{MARK}<span>Humanoid<b>News</b></span></a><nav aria-label="Main"><a href="{SITE_URL}/">News</a><a href="{r}topics/">Topics</a><a href="{r}about.html">About</a><a href="{r}contact.html">Contact</a><a href="{r}feed.xml">RSS</a></nav></div></header>
<main id="main">{content}</main>
<footer class="site-f"><div class="w"><p class="byline">By <a rel="author" href="{r}about.html">{NAME} Staff</a></p><p><a href="{r}about.html">About</a> · <a href="{r}topics/">Topics</a> · <a href="{r}standards.html">Editorial standards</a> · <a href="{r}corrections.html">Corrections</a> · <a href="{r}contact.html">Contact</a> · <a href="{r}terms.html">Terms</a> · <a href="{r}privacy.html">Privacy</a> · <a href="{r}disclaimer.html">Disclaimer</a> · <a href="{r}image-policy/">Image policy</a> · <a href="{r}feed.xml">RSS</a></p>
</div></footer>
<script defer src="{r}assets/app.js?v={ASSET_VER}"></script>{beacon}</body></html>"""
    p = os.path.join(OUT, path); os.makedirs(os.path.dirname(p) or OUT, exist_ok=True); open(p, "w", encoding="utf-8").write(h)

# ---------------------------------------------------------------- build
shutil.rmtree(OUT + "/img", ignore_errors=True); os.makedirs(OUT + "/news", exist_ok=True); os.makedirs(OUT + "/assets", exist_ok=True)
for f in ("style.css", "app.js"): shutil.copy("assets/" + f, f"{OUT}/assets/{f}")

# site-level images
open(OUT + "/favicon.svg", "w").write(MARK.replace(' aria-hidden="true"', ""))
try:
    import cairosvg
    cairosvg.svg2png(bytestring=MARK.encode(), write_to=OUT + "/favicon-32.png", output_width=32, output_height=32)
    cairosvg.svg2png(bytestring=MARK.encode(), write_to=OUT + "/apple-touch-icon.png", output_width=180, output_height=180)
    cairosvg.svg2png(bytestring=MARK.encode(), write_to=OUT + "/logo.png", output_width=512, output_height=512)
except ImportError:
    print("WARN: cairosvg missing; kept existing icon PNGs")
HERO_SPEC = {"src": "src-img/humanoid-hero-photo.jpg", "crop": [0, 0.05, 1.0], "ai": True, "alt": "Dark metallic humanoid robot with glowing cyan eyes in a factory"}
make_images("og-default", HERO_SPEC)
from PIL import Image as _I
_h = _I.open(HERO_SPEC["src"]).convert("RGB")
_h.resize((1920, 1080), _I.LANCZOS).save(OUT + "/img/hero-1920.webp", "WEBP", quality=70, method=6)
_h.resize((1200, 675), _I.LANCZOS).save(OUT + "/img/hero-1200.webp", "WEBP", quality=74, method=6)
_h.save(OUT + "/img/hero.jpg", "JPEG", quality=76, optimize=True, progressive=True)
if os.path.exists(OUT + "/og.svg"): os.remove(OUT + "/og.svg")

def has_img(a): return bool(a.get("image"))
for a in A:
    if has_img(a): make_images(a["slug"], a["image"])
    a["_og"] = {"url": f"{SITE_URL}/img/{a['slug']}.jpg", "alt": clean_alt(a["image"]["alt"])} if has_img(a) else None

def card(a, feat=False, eager=False):
    im = ""
    if has_img(a):
        sizes = "(max-width:760px) 100vw, 620px" if feat else "(max-width:760px) 100vw, 520px"
        cap = f'<figcaption><a class="src" href="{SITE_URL}/image-policy/">Source</a></figcaption>'
        im = f'<figure class="shot"><div class="im">{img_tag(a["slug"], a["image"]["alt"], eager, sizes)}</div>{cap}</figure>'
    tag = '<span class="tag trend">Trending</span> ' if a.get("kind") == "trending" else ""
    return (f'<article class="card reveal{" feat" if feat else ""}">{im}<div class="tx">{tag}<span class="tag">{esc(a["cat"])}</span>'
            f'<h3><a href="news/{a["slug"]}.html">{esc(a["title"])}</a></h3><p class="meta">{published_html(a)}</p><p>{esc(a["summary"])}</p></div></article>')

# ---------------------------------------------------------------- topic hubs, related links, SEO titles
HUB_DEFS = [  # (slug, name, h1, intro, regex on title+summary+cat). A hub is published only with >= 3 articles (no thin pages).
    ("unitree", "Unitree", "Unitree humanoid robot news", "Every HumanoidBeat story about Unitree, the Chinese maker of the H1, H2 and G1 humanoids: products, software, pilots and the attention its videos draw. Newest first; each story links to its sources.", r"Unitree"),
    ("figure", "Figure", "Figure AI humanoid robot news", "Every HumanoidBeat story about Figure and its Figure 03 and Figure 04 humanoids and Helix models. Newest first; each story links to its sources.", r"\bFigure( 0\d|'s| says| AI)|^Figure$"),
    ("agility-robotics", "Agility Robotics", "Agility Robotics news: Digit, Digit 5 and AGLT listing", "Agility Robotics and its Digit humanoid: who uses it, GXO and AGCO deployments, Digit 5 timing and orders, the Churchill XI merger and AGLT Nasdaq listing, and every story, each linked to its sources.", r"Agility|\bDigit\b"),
    ("nvidia", "NVIDIA", "NVIDIA and humanoid robots", "HumanoidBeat coverage of NVIDIA's role in humanoid robotics, including its Isaac platform and IGX Thor compute, and the robot makers building on them. Newest first; each story links to its sources.", r"NVIDIA"),
    ("china", "China", "Humanoid robots in China", "HumanoidBeat coverage of China's humanoid robot industry: output forecasts, national standards, and companies such as Unitree, XPENG, AiMOGA and Alibaba's Amap team. Newest first; each story links to its sources.", r"China|Chinese|Unitree|XPENG|Alibaba|AiMOGA|Taicang|UBTECH"),
    ("south-korea", "South Korea", "Humanoid robots in South Korea", "HumanoidBeat coverage of humanoid robots in South Korea: Samsung's robotics push, safety-rule exemptions for factory pilots, and Chinese makers seeking Korean trials. Newest first; each story links to its sources.", r"Korea"),
    ("europe", "Europe", "Humanoid robots in Europe", "HumanoidBeat coverage of humanoid robots in Europe: NEURA and Agile Robots in Germany, a Danish supermarket pilot, and research and start-ups in Switzerland, Italy and the UK. Newest first; each story links to its sources.", r"Europe|European|German|Munich|Berlin|Ingolstadt|Ital|Denmark|Danish|Føtex|NEURA|Imperial College|London|Zürich|Swiss|Switzerland|France|French|Spain|Netherlands|Dutch"),
    ("research", "Research", "Humanoid robot research and AI models", "HumanoidBeat coverage of humanoid robot research: control methods, robot foundation models and new training approaches, as described by their authors. Newest first; each story links to its sources.", r"^Research$|SuperMimic|λ0|PhoneBot|Rehearsal|Helix|VLA"),
    ("deployments", "Pilots and deployments", "Humanoid robots at work: pilots and deployments", "HumanoidBeat coverage of humanoid robots being trialled or used in factories, shops and warehouses, and of companies' delivery targets. Newest first; each story links to its sources.", r"pilot|Pilot|factor|restock|deliveries|trials|Deployments"),
    ("funding-policy", "Funding and policy", "Humanoid robot funding, regulation and standards", "HumanoidBeat coverage of money and rules in humanoid robotics: funding rounds as announced by the companies, and government standards and safety decisions. Newest first; each story links to its sources. Nothing here is investment or legal advice.", r"^Funding$|^Policy$|Series A|pre-seed|standards|safety-rule"),
]
HUB_GUIDE = {  # optional evergreen overview per hub: every fact comes from a linked HumanoidBeat story (which cites its sources)
    "unitree": {
        "asof": "21 November 2026",
        "facts": [
            'Unitree launched the H2-X on 21 October 2026 with a "Kung Fu Legend: Guardian" teaser showing martial-arts moves and staged security and rescue scenes. Unitree gave a maximum endurance of about eight hours (the on-screen text calls it standing time), but no price or release date, and outlets noted it had not said whether the demos were autonomous, remote-controlled or pre-programmed. <a href="https://www.techradar.com/ai-platforms-assistants/unitree-reveals-its-h2-x-bodyguard-robot-a-kung-fu-humanoid-with-an-8-hour-battery-life-and-some-serious-martial-arts-skills" rel="noopener">TechRadar\'s 21 October report</a>, opened again on 21 November 2026, still gives that eight-hour standing figure and still has no price or on-sale date (<a href="../news/why-unitree-h2-x-guardian-video-is-trending.html">H2-X video report</a>).',
            'At the World Physical AI Conference in Hangzhou, an H2-X lost its balance landing a side flip and its right lower leg came off at the joint. <a href="https://technode.com/2026/10/26/unitrees-newly-launched-h2-x-robot-loses-a-leg-in-public-demonstration/" rel="noopener">TechNode\'s 26 October report</a>, still online with the same account when opened on 21 November 2026, said Unitree had not issued a public response or explained the cause (<a href="../news/unitree-h2-x-loses-leg-side-flip-hangzhou.html">Hangzhou demo report</a>).',
            'The H2-X is based on the full-size H2. Opened on 21 November 2026, <a href="https://www.unitree.com/H2/" rel="noopener">Unitree\'s H2 page</a> listed a standing height of 1,820 mm, a weight of about 70 kg, battery life of about 3 hours, a 15 Ah pack rated at 0.972 kWh, a maximum voltage of 75.6 V, a quick-release battery and a charger, and a price of $29,900 before tax and shipping. A footnote says some of those parameters may vary with the scenario and the configuration. The same battery and price figures are in our <a href="../news/published-humanoid-runtimes-and-recharge-times.html">runtime comparison</a>.',
            'The smaller G1 is the model labs usually publish on. Opened the same day, <a href="https://www.unitree.com/g1" rel="noopener">Unitree\'s G1 page</a> listed it from $13,500 (shown as $13.5K), before tax and shipping, with a standing height of 1,320 mm, a weight of about 35 kg, 23 degrees of freedom on the base model and 23 to 43 on the G1 EDU, and battery life of about 2 hours. G1, H1 and H1-2 figures sit side by side in our <a href="../news/unitree-g1-vs-h1-specs-compared.html">spec comparison</a>.',
            'Founder Wang Xingxing said on 22 October that Unitree is developing "Unitree Rehearsal", a loop in which AI would write robot code, test it in simulation and then try it on real robots. He called it the company\'s most important project of the year. <a href="https://www.scmp.com/tech/tech-trends/article/3371818/unitree-developing-ai-system-let-humanoid-robots-improve-themselves" rel="noopener">The South China Morning Post account</a>, opened again on 21 November 2026, still gives no results, technical specification or release date (<a href="../news/unitree-rehearsal-self-evolving-robot-ai.html">Rehearsal report</a>).',
            'In Denmark, Føtex is piloting humanoids built on Unitree hardware, with HIVE Robots software, to restock shelves after closing time at a store in Lyngby. HIVE is targeting commercial deployment by early 2027. <a href="https://www.esmmagazine.com/technology/salling-groups-fotex-pilots-humanoid-robots-via-multi-year-hive-partnership-324091" rel="noopener">ESM Magazine\'s 22 October report</a>, opened again on 21 November 2026, still describes that pilot and that target (<a href="../news/fotex-unitree-hive-grocery-restocking-pilot.html">Føtex pilot report</a>).',
            'The G1 is also a common research platform: ETH Zürich (<a href="../news/eth-zurich-acp-humanoid-climbing-contact-planning.html">ladder climbing</a>), an Amazon-led team (<a href="../news/amazon-whole-body-dexterity-humanoid-torso-carrying.html">whole-body carrying</a>) and Alibaba\'s Amap team (<a href="../news/alibaba-amap-lambda0-humanoid-model-human-video.html">λ0 model</a>) all tested new methods on it. Their results are the authors\' own, from preprints. Later G1 reporting is in <a href="../news/apple-halo-unitree-g1-simulation-trained-humanoid.html">Apple\'s HALO tests</a>, the <a href="../news/movens-5m-dataset-zhejiang-unitree-g1-5-million-motions-10000-hours-movens-zero.html">Movens-5M release</a> and <a href="../news/nvidia-motionbricks-open-source-real-time-motion-model-unitree-g1-soma.html">NVIDIA MotionBricks</a>. A November delivery of a compute module to Unitree is in our <a href="../news/joyson-delivers-first-robot-brain-backpack-to-unitree.html">Joyson report</a>.',
        ],
        "faq": [
            ("How much does a Unitree humanoid cost?", "Opened on 21 November 2026, Unitree's G1 page lists the G1 from $13,500 (shown as $13.5K) and the H2 page lists the H2 at $29,900, both before tax and shipping. Unitree has not published a price for the H2-X."),
            ("Can you buy the Unitree H2-X?", "Not from anything Unitree has published on the pages we checked. TechRadar's 21 October 2026 report, opened again on 21 November 2026, still says Unitree gave no price or release date for the H2-X."),
            ("How long does a Unitree humanoid's battery last?", "On the product pages opened 21 November 2026, Unitree lists about 2 hours for the G1 and about 3 hours for the H2, and says parameters may vary with the scenario and configuration. For the H2-X it gave about eight hours, which TechRadar says the video's on-screen text describes as standing time."),
            ("What happened to the Unitree H2-X in Hangzhou?", "During a demonstration at the World Physical AI Conference in Hangzhou, an H2-X fell while landing a side flip and its right lower leg detached at the joint, TechNode reported on 26 October 2026. That report, still unchanged when opened on 21 November 2026, said Unitree had not explained the cause."),
            ("Where are Unitree robots being used?", "Beyond research labs, the deployment we have reported is a multi-year pilot at a Føtex supermarket in Lyngby, Denmark, where Unitree hardware running HIVE Robots software is being trained to restock shelves after closing time. Research use of the G1, including later Apple, Movens and NVIDIA MotionBricks reports, is linked in the list above."),
        ],
    },
    "agility-robotics": {
        "asof": "31 October 2026 for the deployment figures below; listing status updated 20 November 2026",
        "facts": [
            'Agility announced on 5 November 2026 that it had completed its business combination with Churchill Capital Corp XI and that its common stock had begun trading on Nasdaq as AGLT. The company said the combination and related financings represented about $465 million in gross capital before expenses. That is the company\'s account, in its <a href="https://www.agilityrobotics.com/content/agility-becomes-first-u-s-publicly-listed-pure-play-humanoid-robotics-company-begins-trading-today-on-nasdaq-as-aglt" rel="noopener">5 November release</a> (<a href="../news/agility-nasdaq-debut-aglt-first-us-pure-play-humanoid.html">our listing report</a>). The October announcement of the expected close is still linked from <a href="../news/agility-robotics-churchill-xi-465m-raise-nasdaq-aglt.html">our earlier AGLT report</a>. This is not investment advice.',
            'Agility says Digit already works with GXO, Schaeffler and Toyota Motor Manufacturing Canada, and that it has added four customers in automotive, consumer goods and agriculture (<a href="../news/agility-digit-5-nvidia-igx-thor-pittsburgh-hub.html">Digit 5 and Pittsburgh report</a>).',
            'GXO, Agility\'s first commercial customer, has used Digit at Flowery Branch, Georgia, under a multi-year agreement that began in June 2024, and Agility says Digit has moved more than 100,000 totes there. GXO plans two more US sites, Statesville, North Carolina, and Lebanon, Tennessee, from early 2027 (<a href="../news/gxo-agility-digit-two-more-sites-three-manufacturing-customers.html">GXO expansion report</a>).',
            'AGCO plans a Digit pilot at its Hesston, Kansas, factory from 2027, starting with sorting and stacking parts and placing totes for storage (<a href="../news/agco-agility-digit-pilot-hesston-kansas.html">AGCO pilot report</a>).',
            'Digit 5, the next version, will run on NVIDIA IGX Thor onboard computing. Agility says early-access deliveries should begin in the first half of 2027, and its 30 October announcement targets general availability for the end of 2027.',
            'Agility says the Digit 5 battery, supplied by Nyobolt, will run for 90 minutes and recharge in 9 minutes, which it says lets the robot work more than 20 hours in a 24-hour day across repeated charges (<a href="https://www.agilityrobotics.com/content/agility-robotics-selects-nyobolt-as-its-ultra-fast-charging-battery-technology-partner-for-digit-5" rel="noopener">Agility, 15 October</a>; <a href="../news/published-humanoid-runtimes-and-recharge-times.html">runtime comparison</a>).',
            'Agility says it holds more than $300 million in committed multi-year Digit 5 orders, subject to contractual milestones and without naming the customers. It describes the figure as potential multi-year value, not current revenue.',
            'Three more manufacturers, none named, are in paid programs, and Agility says it has a pipeline of more than 30 prospective customers across manufacturing, automotive, aerospace, defense, logistics and consumer products.',
        ],
        "faq": [
            ("What does the Digit humanoid robot do?", "In the deployments Agility has announced, Digit handles repetitive material handling: moving totes in GXO's e-commerce fulfilment sites, and, in AGCO's planned pilot, sorting and stacking parts and placing totes for storage."),
            ("When will Digit 5 be available?", "Agility says early-access deliveries of Digit 5 should begin in the first half of 2027, and its 30 October 2026 announcement targets general availability for the end of 2027. These are the company's targets."),
            ("Is Agility Robotics a public company?", "Agility announced on 5 November 2026 that its common stock had begun trading on Nasdaq as AGLT after it completed the combination with Churchill Capital Corp XI. That is the company's account of the listing. This is not investment advice."),
            ("What is the AGLT ticker?", "AGLT is the Nasdaq ticker Agility announced for its common stock when trading began on 5 November 2026. The company said the combination and related financings were about $465 million in gross capital before expenses. Warrants trade as AGLTW, according to the same release. This is not investment advice."),
            ("How long does Digit 5's battery last?", "Agility says Digit 5's Nyobolt battery will run for 90 minutes and recharge in 9 minutes. These are the company's own figures, not an independent test."),
            ("How many Digit robots are deployed?", "Agility has not published a robot count in the announcements we have covered, and GXO's expansion did not say how many robots will go to the new sites."),
        ],
    },
}
META_DESC = {  # hand-written <=155-char meta/og descriptions where the on-page summary runs long (summary text itself is unchanged)
    "tesla-optimus-deliveries-late-2027": "Elon Musk told Tesla's Q3 2026 earnings call that Optimus deliveries to outside customers should start around the end of 2027, Electrek reports.",
    "fotex-unitree-hive-grocery-restocking-pilot": "Føtex and HIVE Robots are piloting Unitree humanoids that restock supermarket shelves after closing time in Lyngby, Denmark, ESM Magazine reports.",
    "nvidia-isaac-agile-one-sn-reference-humanoid": "At GTC Berlin on 21 October 2026, NVIDIA added to its Isaac robotics platform and Agile Robots unveiled the Agile ONE SN reference humanoid.",
    "korea-safety-rules-robros-humanoids-factories": "A Korean regulatory sandbox lets 20 Robros humanoids work near people at four companies' sites, under conditions, Seoul Economic Daily reports.",
    "minerva-humanoids-10m-pre-seed-general-catalyst": "San Francisco start-up Minerva Humanoids says it raised about $10 million in pre-seed funding led by General Catalyst, per its 6 October release.",
    "agility-digit-5-nvidia-igx-thor-pittsburgh-hub": "Agility says Digit 5 will run on NVIDIA IGX Thor, it is opening a 50,000 sq ft Pittsburgh hub, and it holds over $300M in multi-year Digit 5 orders.",
    "agco-agility-digit-pilot-hesston-kansas": "AGCO and Agility Robotics have signed an agreement to pilot the Digit humanoid at AGCO's Hesston, Kansas, plant from 2027, the companies say.",
    "figure-04-design-lock-index-data-helix-3": "Figure CEO Brett Adcock says Figure 04 has reached design lock and its Index app holds 37.5 million human videos, and he previewed Helix 3.0.",
    "alibaba-amap-lambda0-humanoid-model-human-video": "Alibaba's Amap team released λ0, a whole-body humanoid model trained on 500 hours of human video, reporting 62.5% success on a Unitree G1.",
    "xpeng-iron-vla-2-gesture-demo": "XPENG's IRON humanoid adapts as a tester changes gestures mid-move in a new video; XPENG credits its VLA 2.0 model, which re-checks the scene every 0.2s.",
    "eth-zurich-acp-humanoid-climbing-contact-planning": "ETH Zürich's Attention-based Contact Planning policy lets a Unitree G1 humanoid climb ladders, vault obstacles and get back up after falls.",
    "agibot-110-a3-humanoids-guinness-dance-record": "AgiBot ran 110 Expedition A3 humanoids through one routine in Jinan on 24 October, setting a Guinness record for most humanoid robots dancing at once.",
    "amazon-whole-body-dexterity-humanoid-torso-carrying": "Amazon, UC San Diego and Michigan researchers built Whole-Body Dexterity, letting a teleoperated Unitree G1 carry objects against its arms and torso.",
    "rokae-10000th-humanoid-force-controlled-arm": "ROKAE Robotics says it has delivered 10,000 humanoid force-controlled arms, and five of its Helios humanoids work on Schaeffler's Taicang line.",
    "yaskawa-humanoid-launch-within-two-years-tokyo-robotics": "Yaskawa Electric plans to bring a humanoid robot to market within one to two years, building on its Tokyo Robotics acquisition, per Nikkei reporting.",
    "realbotix-echo-companion-humanoid-line-2027": "Realbotix's Echo companion humanoids: $11,950 tabletop and $59,950 full-body models, with a first run of 250 units planned for the second half of 2027.",
    "toyota-honda-humanoid-factory-trials-japan": "Toyota and Honda are trialling humanoid robots in Japanese car plants on wire-harness installation and final inspection, Automotive News reports.",
    "faw-volkswagen-ubtech-humanoid-logistics-trials": "FAW-Volkswagen and UBTECH will develop and test humanoids for factory logistics after Walker S Lite inspection trials at the Qingdao plant.",
    "gxo-agility-digit-two-more-sites-three-manufacturing-customers": "GXO plans to deploy Agility's Digit humanoid in Statesville, NC, and Lebanon, TN, from early 2027; three unnamed manufacturers join paid programs.",
    "casbot-a-plus-plus-round-shoemaking-mining-robots": "Beijing's CASBOT closed an A++ round worth several hundred million yuan and says it holds over RMB 400 million in 2026 shoemaking-robot orders.",
    "mosense-rmb100m-angel-plus-robot-electronic-skin": "Shanghai's MoSense, which makes whole-body tactile skin for robots, raised about RMB 100 million in an angel-plus round led by CDH and Oasis Capital.",
    "noetix-robotics-hong-kong-ipo-filing-report": "Noetix Robotics, maker of the RMB 9,998 Bumi humanoid, has confidentially filed for a Hong Kong listing, Bloomberg reports via TechNode.",
    "unitree-h2-x-loses-leg-side-flip-hangzhou": "A Unitree H2-X humanoid lost a lower leg after a side flip at a Hangzhou conference, TechNode reports; Unitree had not publicly commented.",
    "google-gemini-robotics-er-2-public-preview-google-cloud": "Google's Gemini Robotics ER 2 model, which plans and checks tasks for robot arms and humanoids, is in public preview for enterprise developers.",
    "samsung-five-finger-humanoid-hands-rx-division": "Samsung's new robotics division is building a humanoid with cable-driven five-fingered hands, The Hankyoreh reports, as Korean groups eye CES 2027.",
    "machenta-40m-seed-robots-learn-from-one-demonstration": "Imperial College spinout Machenta says its simulation-trained model lets robots, including humanoids, learn a new task after seeing it done once.",
    "why-reward-ai-om-1-humanoid-delivery-demo-is-trending": "Reward AI's video of humanoids running its OM-1 model, carrying parcels and handling objects on stairs, passed 300,000 views on X in a day.",
    "agibot-worken-robot-work-metric-aha3-go-3-g2-max": "At Innovation Day 2026 AGIBOT proposed Worken, a robot productivity metric, and showed its AHA3 humanoid architecture, new AI models and the G2 Max.",
    "why-tau-robotics-humanoid-home-cleaning-subscription-is-trending": "Tau Robotics' post announcing recurring bookings for supervised humanoid home cleaners in San Francisco passed 670,000 views on X in a day.",
    "us-section-232-robotics-imports-national-security-negotiations-no-new-tariffs": "A 28 October US proclamation names humanoid robots among advanced robots that support the military and orders robotics trade talks, not new tariffs.",
    "audi-agile-robots-mobile-humanoids-parts-sequencing-ingolstadt": "Audi, Agile Robots, Dassault Systèmes and NVIDIA are testing mobile humanoids that pick car parts and place them in assembly order for Ingolstadt.",
    "x-era-e0-5-open-source-3d-world-action-model-zerith-h1-humanoid": "X-Era AI's open-source E0.5 builds robot control on a 3D foundation model that predicts scene geometry, tested on a Zerith H1 humanoid.",
}
HUB_EXCLUDE = {  # regex false positives (e.g. non-Chinese labs testing on a Unitree G1 are not China-industry stories)
    "deployments": ("generative-bionics-amd-physical-ai-data-factory-italy", "amazon-whole-body-dexterity-humanoid-torso-carrying", "realbotix-echo-companion-humanoid-line-2027"),
    "china": ("eth-zurich-acp-humanoid-climbing-contact-planning", "amazon-whole-body-dexterity-humanoid-torso-carrying", "fotex-unitree-hive-grocery-restocking-pilot", "published-humanoid-runtimes-and-recharge-times"),
}
HUB_META = {  # hand-written hub meta descriptions (<=155 chars) so search snippets are not cut mid-sentence
    "unitree": "Unitree H2, H2-X and G1 humanoid news: prices, battery life, the Hangzhou side-flip fall, Rehearsal AI and pilots, each story linked to its sources.",
    "agility-robotics": "Agility Robotics news: the $465M Churchill XI deal and AGLT Nasdaq listing, Digit 5 timing, GXO and AGCO deployments and orders, all sourced.",
    "nvidia": "NVIDIA's role in humanoid robots: Isaac platform updates, IGX Thor compute and the robot makers building on them, each story linked to its sources.",
    "china": "China's humanoid robot industry: output forecasts, national standards, factory trials and makers such as Unitree, UBTECH, XPENG and AiMOGA, with sources.",
    "south-korea": "Humanoid robots in South Korea: Samsung's robotics division, safety-rule exemptions for factory pilots and Chinese makers seeking Korean trials.",
    "europe": "Humanoid robots in Europe: NEURA and Agile Robots in Germany, a Danish supermarket pilot, Swiss research and UK and Italian start-ups, with sources.",
    "research": "Humanoid robot research: control methods, robot foundation models and training approaches, as reported by their authors, with links to papers.",
    "deployments": "Where humanoid robots are being trialled or used in factories, warehouses and shops, and companies' delivery targets, each linked to its sources.",
    "funding-policy": "Humanoid robot funding rounds, IPO filings, government standards and safety rules, as announced and reported. Not investment or legal advice.",
}
def _hay(a): return f'{a["title"]} {a["summary"]}\n{a["cat"]}'
HUBS = []
for hs, hn, h1, intro, rx in HUB_DEFS:
    items = [a for a in A if re.search(rx, _hay(a), re.M) and a["slug"] not in HUB_EXCLUDE.get(hs, ())]
    if len(items) >= 3: HUBS.append({"slug": hs, "name": hn, "h1": h1, "intro": intro, "items": items})
for a in A: a["_hubs"] = [h for h in HUBS if a in h["items"]]
_TRK_EARLY = {t["story"] for t in json.load(open("content/tracker.json"))} if os.path.exists("content/tracker.json") else set()
BROAD_HUBS = {"deployments", "research", "funding-policy", "china", "europe", "south-korea"}
def related(a, n=4):
    sc = []
    for b in A:
        if b is a: continue
        specific = broad = 0
        for h in a["_hubs"]:
            if b in h["items"]:
                if h["slug"] in BROAD_HUBS:
                    broad += 1
                else:
                    specific += 1
        # A named company or robot hub outranks a catch-all such as "deployments".
        k = specific * 5 + min(broad, 1) * 2 + (b["cat"] == a["cat"]) * 3
        if k: sc.append((k, b["date"], b))
    sc.sort(key=lambda x: (x[0], x[1]), reverse=True)
    out = [x[2] for x in sc[:n]]
    for b in A:
        if len(out) >= n: break
        if b is not a and b not in out: out.append(b)
    return out

def crumbs_html(pairs):
    """pairs: (name, href or None). The last item is the current page."""
    bits = []
    for i, (name, href) in enumerate(pairs):
        if i:
            bits.append('<span class="sep" aria-hidden="true">/</span>')
        if href and i < len(pairs) - 1:
            bits.append(f'<a href="{href}">{esc(name)}</a>')
        else:
            bits.append(f'<span aria-current="page">{esc(name)}</span>')
    return f'<nav class="crumbs" aria-label="Breadcrumb">{"".join(bits)}</nav>'

def crumbs_ld(pairs):
    """pairs: (name, absolute url)."""
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": name, "item": url} for i, (name, url) in enumerate(pairs, 1)]}

def next_reads(items, heading, img_prefix, href_for):
    lis = []
    cap = f'<figcaption><a class="src" href="{SITE_URL}/image-policy/">Source</a></figcaption>'
    for b in items:
        thumb = ""
        if has_img(b):
            thumb = f'<img src="{img_prefix}{b["slug"]}-600.webp" width="600" height="315" alt="" loading="lazy" decoding="async">'
        photo = cap if thumb else ""
        lis.append(f'<li><figure><a class="story" href="{href_for(b)}">{thumb}<span>{esc(b["title"])}</span></a>{photo}</figure></li>')
    if not lis:
        return ""
    return f'<aside class="next-reads"><h2>{esc(heading)}</h2><ul>{"".join(lis)}</ul></aside>'

def compare_box(heading, links):
    if not links:
        return ""
    lis = "".join(f'<li><a href="{href}">{esc(text)}</a></li>' for href, text in links)
    return f'<aside class="compare"><h2>{esc(heading)}</h2><ul>{lis}</ul></aside>'

def link_first_term(html, term, href):
    """Link the first plain-text mention of term that is not already inside an anchor."""
    if not term or href in html:
        return html
    parts = re.split(r'(<[^>]+>)', html)
    in_a = False
    pat = re.compile(r'(?<!\w)' + re.escape(term) + r'(?!\w)')
    for i, part in enumerate(parts):
        if part.startswith("<"):
            low = part.lower()
            if low.startswith("<a ") or low == "<a>" or low.startswith("<a\n"):
                in_a = True
            elif low.startswith("</a"):
                in_a = False
            continue
        if in_a:
            continue
        m = pat.search(part)
        if not m:
            continue
        parts[i] = part[:m.start()] + f'<a href="{href}">{part[m.start():m.end()]}</a>' + part[m.end():]
        return "".join(parts)
    return html

def explainer_compare(a, used):
    """Lookup pages get a compare box of other explainers, not a repeat of the next-read list."""
    if a.get("cat") != "Explainers":
        return ""
    skip = {id(b) for b in used}
    pool = [b for b in A if b.get("cat") == "Explainers" and b is not a and id(b) not in skip]
    pool.sort(key=lambda b: sum(1 for h in a.get("_hubs", []) if b in h["items"]), reverse=True)
    return compare_box("Compare with", [(f'{b["slug"]}.html', b["title"]) for b in pool[:3]])

GENERIC_CATS = {"Funding", "Policy", "Industry", "Research", "Deployments", "Explainers", "Companion robots"}

def news_context(a):
    """What happened next, and the background, for a news story.

    A follow-up has to be about the same company or robot. A broad hub such as
    Europe or funding is only the topic link, not a list of unrelated later stories.
    Explainers keep the compare box instead.
    """
    if a.get("cat") == "Explainers":
        return "", []
    hubs = list(a.get("_hubs") or [])
    specific = [h for h in hubs if h["slug"] not in BROAD_HUBS]
    broad = [h for h in hubs if h["slug"] in BROAD_HUBS]
    cat = a.get("cat") or ""

    def hub_rank(h):
        name = h["name"].lower()
        c = cat.lower()
        return 0 if (name in c or c in name) else 1

    specific.sort(key=hub_rank)
    label = (specific or broad or [None])[0]
    if specific:
        pool = [b for b in specific[0]["items"] if b is not a]
    elif cat not in GENERIC_CATS:
        pool = [b for b in A if b is not a and b.get("cat") == cat]
    else:
        # One-off funding or industry items: only stories that name the same thing.
        words = re.findall(r"[A-Z][A-Za-z0-9-]{2,}", a["title"])
        skip_words = {"The", "How", "Why", "What", "When", "New", "First", "Open", "Humanoid", "Robot", "Robots", "News", "After", "With"}
        token = next((w for w in words if w not in skip_words), "")
        pool = [b for b in A if b is not a and token and token.lower() in (b["title"] + " " + b["summary"] + " " + b["cat"]).lower()]
    if label:
        hub_line = f'<p class="meta">More {esc(label["name"])} coverage is on the <a href="../topics/{label["slug"]}.html">{esc(label["name"])} topic page</a>.</p>'
    else:
        hub_line = f'<p class="meta">Background: browse every story on the <a href="{SITE_URL}/topics/">topics page</a>.</p>'
    me = article_sort_key(a)
    explainers = [b for b in pool if b.get("cat") == "Explainers"]
    news = [b for b in pool if b.get("cat") != "Explainers"]
    later_all = sorted((b for b in news if article_sort_key(b) > me), key=article_sort_key)
    if specific:
        # Inside a company hub, "what happened next" has to name the same model.
        # A later G1 lab paper is not the sequel to an H2-X video.
        model_re = re.compile(r"\b(?:H2-X|H1-2|4NE1|Optimus|Digit|Apollo|Atlas|IRON|AGLT|NEO|G1|H2|H1)\b")
        toks = list(dict.fromkeys(model_re.findall(a["title"] + " " + a["summary"])))
        if toks:
            later_all = [b for b in later_all if any(t.lower() in (b["title"] + " " + b["summary"]).lower() for t in toks)]
        else:
            later_all = []
    later = []
    if later_all:
        later.append(later_all[0])
        if later_all[-1] is not later_all[0]:
            later.append(later_all[-1])
    earlier = sorted((b for b in news if article_sort_key(b) <= me and b not in later), key=article_sort_key, reverse=True)
    bg = []
    if explainers:
        bg.append(max(explainers, key=article_sort_key))
    for b in earlier:
        if len(bg) >= 2:
            break
        if b not in bg:
            bg.append(b)
    # No sequel and no earlier story: point at the closest stories on this beat, as background only.
    if not later and not bg:
        bg = [b for b in related(a, 4) if b is not a][:2]
    parts = []
    if later:
        parts.append(next_reads(later, "What happened next", "../img/", lambda b: b["slug"] + ".html"))
    if bg:
        parts.append(next_reads(bg, "Background reading", "../img/", lambda b: b["slug"] + ".html"))
    if not parts:
        return hub_line, []
    return "".join(parts) + hub_line, later + bg

def seo_title(a):
    t = a.get("seo_title") or a["title"]
    return t + " | HumanoidBeat" if len(t) + 15 <= 65 else t

trend = [a for a in A if a.get("kind") == "trending"][:4]
rest = [a for a in A if a not in trend]
sections = ""
sections += '<section class="sec" id="latest"><div class="w"><h2 class="sh">Latest news</h2><div class="grid">' + "".join(card(a, feat=(i == 0), eager=(i == 0)) for i, a in enumerate(rest)) + '</div></div></section>'
if trend: sections += '<section class="sec"><div class="w"><h2 class="sh">Why it\'s trending</h2><div class="grid">' + "".join(card(a) for a in trend) + '</div></div></section>'
_cohub = {"Figure": "figure", "Agility Digit": "agility-robotics", "Unitree": "unitree", "NVIDIA GR00T": "nvidia"}
cos = ["Tesla Optimus", "Figure", "Agility Digit", "Boston Dynamics Atlas", "Unitree", "1X NEO", "Apptronik", "UBTECH", "XPeng IRON", "NVIDIA GR00T"]
sections += '<section class="sec"><div class="w"><h2 class="sh">Companies we cover</h2><ul class="chips">' + "".join((f'<li><a href="topics/{_cohub[c]}.html">{c}</a></li>' if _cohub.get(c) in {h["slug"] for h in HUBS} else f"<li>{c}</li>") for c in cos) + "</ul></div></section>"
if HUBS: sections += '<section class="sec"><div class="w"><h2 class="sh">Browse by topic</h2><ul class="chips hubs">' + "".join(f'<li><a href="topics/{h["slug"]}.html">{esc(h["name"])} ({len(h["items"])})</a></li>' for h in HUBS) + (f'<li><a href="humanoid-robot-deployment-tracker.html">Deployment tracker ({len(_TRK_EARLY)} stories)</a></li>' if len(_TRK_EARLY) >= 5 else "") + "</ul></div></section>"
FAQ = [
    ("What does HumanoidBeat cover?", f"HumanoidBeat covers news about humanoid robots from any company or lab, including Tesla Optimus, Figure, Agility Robotics, Boston Dynamics, Unitree, 1X, XPENG and NVIDIA's robotics platforms. Stories cover new robots, AI models, factory and retail pilots, funding announcements, and government standards and safety rules."),
    ("Where do your facts come from?", "Every article lists its sources at the bottom with links, such as company announcements, regulator releases, research papers and reputable news outlets. We attribute company claims to the company, write in our own words, and leave out anything we cannot trace to a cited source."),
    ("How often do you publish?", "We publish new humanoid robotics stories on most days, usually several a day when there is real news. The newest stories are at the top of this page and in our RSS feed."),
    ("Are the images real photos?", "No. Images on HumanoidBeat are photorealistic illustrations made for the story, and each one carries a Source link to our image policy. They do not show real people or the actual events described."),
    ("What happens if you get something wrong?", "We correct it in the article, update its \"Last updated\" date, and log significant corrections on our corrections page. You can report an error through the contact page."),
    ("How can I contact HumanoidBeat?", "Use the contact form on our contact page for tips, corrections or other questions. Corrections can also be reported on our public issue tracker, which is linked from the contact page."),
    ("Is anything on HumanoidBeat investment advice?", "No. Articles about funding rounds or listed companies report what was announced. They are not recommendations to buy, sell or hold any security."),
]
FAQ_LINKS = {"What happens if you get something wrong?": ' See the <a href="corrections.html">corrections policy</a>.', "How can I contact HumanoidBeat?": ' Go to the <a href="contact.html">contact page</a>.', "Where do your facts come from?": ' Read our <a href="standards.html">editorial standards</a>.'}
sections += '<section class="sec faq" id="faq"><div class="w prose"><h2 class="sh">Frequently asked questions</h2>' + "".join(f'<details><summary><h3>{esc(q)}</h3></summary><p>{esc(ans)}{FAQ_LINKS.get(q, "")}</p></details>' for q, ans in FAQ) + "</div></section>"
FAQ_LD = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in FAQ]}
hero = (f'<section class="hero hero-photo"><picture><source type="image/webp" srcset="img/hero-1200.webp 1200w, img/hero-1920.webp 1920w" sizes="100vw">'
        f'<img class="hero-bg" src="img/hero.jpg" width="1920" height="1080" alt="Dark metallic humanoid robot with glowing cyan eyes in a factory" fetchpriority="high" decoding="async"></picture>'
        f'<div class="hero-shade"></div>{HERO_SVG}<div class="w"><div class="hero-tx"><span class="kicker">Humanoid robotics · daily</span><p class="byline">By <a rel="author" href="about.html">{NAME} Staff</a></p><h1>The humanoid robot race, <em>answered first.</em></h1><p>{esc(DESC)}</p><a class="btn" href="#latest">Read the latest</a><a class="btn ghost" href="feed.xml">RSS feed</a><p class="cap"><a href="{SITE_URL}/image-policy/">Source</a></p></div></div></section>')
page("index.html", f"{NAME}: Humanoid Robot News & Analysis", DESC, hero + sections, 0, ld=FAQ_LD, extra_head='<link rel="preload" as="image" type="image/webp" href="img/hero-1200.webp" imagesrcset="img/hero-1200.webp 1200w, img/hero-1920.webp 1920w" imagesizes="100vw" fetchpriority="high">')

COST_CALC = '''<section class="cost-calc" id="operating-cost">
<h2>Operating cost per productive hour</h2>
<p>A list price is not an operating cost. This worksheet turns figures you enter into a cost per productive hour. Every field is your assumption. The result is not a quote, a forecast, or a claim that a robot costs less than a person.</p>
<form id="cost-calc" class="calc" novalidate>
<div class="calc-grid">
<p><label for="cc-price">Robot purchase price (USD)</label><input id="cc-price" name="price" type="number" min="0" step="1" inputmode="decimal" value=""></p>
<p><label for="cc-deploy">One-time deployment cost (USD)</label><input id="cc-deploy" name="deploy" type="number" min="0" step="1" inputmode="decimal" value="0"></p>
<p><label for="cc-years">Years you spread the purchase over</label><input id="cc-years" name="years" type="number" min="0.1" step="0.1" inputmode="decimal" value=""></p>
<p><label for="cc-hours">Hours the robot is powered on, per year</label><input id="cc-hours" name="hours" type="number" min="0" step="1" inputmode="decimal" value=""></p>
<p><label for="cc-uptime">Share of those hours that count as productive work (%)</label><input id="cc-uptime" name="uptime" type="number" min="0" max="100" step="0.1" inputmode="decimal" value=""></p>
<p><label for="cc-maint">Maintenance and software, per year (USD)</label><input id="cc-maint" name="maint" type="number" min="0" step="1" inputmode="decimal" value=""></p>
<p><label for="cc-kwh">Energy use while powered on (kWh per hour)</label><input id="cc-kwh" name="kwh" type="number" min="0" step="0.01" inputmode="decimal" value=""></p>
<p><label for="cc-kwhprice">Electricity price (USD per kWh)</label><input id="cc-kwhprice" name="kwhprice" type="number" min="0" step="0.001" inputmode="decimal" value=""></p>
<p><label for="cc-suphours">Supervisor hours per robot hour</label><input id="cc-suphours" name="suphours" type="number" min="0" step="0.01" inputmode="decimal" value=""></p>
<p><label for="cc-supwage">Supervisor cost (USD per hour)</label><input id="cc-supwage" name="supwage" type="number" min="0" step="0.01" inputmode="decimal" value=""></p>
</div>
<p class="calc-actions"><button type="submit" class="btn">Calculate cost per productive hour</button> <button type="button" class="btn ghost" id="cc-share">Copy a link to these assumptions</button></p>
</form>
<p class="meta">Published list prices on this page can be typed in as a starting purchase price. They are still the companies' figures, and they exclude tax, shipping and duties. Leave a field blank if you do not have a number. A blank field is treated as zero only after you calculate, and the result will say which inputs were missing.</p>
<div id="cc-out" class="calc-out" hidden>
<p class="calc-result"><strong>Cost per productive hour:</strong> <span id="cc-rate"></span></p>
<ul id="cc-break"></ul>
<p id="cc-note" class="meta"></p>
</div>
<p class="note"><strong>What this does not do.</strong> It does not estimate labour savings, payback, or whether a robot should replace a person. Supervision, maintenance, uptime and energy often dominate the hourly figure. If a source has not published those numbers, treat them as unknown and test your own range.</p>
<p>See which deployments have published hours, units or supervision on the <a href="../humanoid-robot-deployment-tracker.html">humanoid robot deployment tracker</a>.</p>
</section>'''

_by_slug = {x["slug"]: x for x in A}
for a in A:
    u = f"{SITE_URL}/news/{a['slug']}.html"
    ld = {"@context": "https://schema.org", "@type": "NewsArticle", "headline": a["title"], "description": a["summary"], "datePublished": published_iso(a), "dateModified": a.get("updated", a["date"]),
          "mainEntityOfPage": u, "isAccessibleForFree": True, "inLanguage": "en", "author": {"@type": "Organization", "name": NAME + " Staff"}, "publisher": PUB, "isBasedOn": [s["url"] for s in a["sources"]]}
    ld["image"] = [{"@type": "ImageObject", "url": a["_og"]["url"], "width": 1200, "height": 630}] if a["_og"] else [SITE_URL + "/img/og-default.jpg"]
    fig = ""
    # (inline images are added to JSON-LD after they are built, below)
    if has_img(a):
        fig = f'<div class="a-hero"><figure>{img_tag(a["slug"], a["image"]["alt"], True, "(max-width:980px) 100vw, 980px", "../")}<figcaption>{credit_html(a["image"])}</figcaption></figure></div>'
    ins = {}
    a["_inl"] = []
    for n, sp in enumerate(a.get("inline_images", []), 1):
        m = make_inline(a["slug"], n, sp)
        if m: ins.setdefault(int(sp["insert_after_paragraph"]), []).append(inline_fig(m, sp)); a["_inl"].append((m, sp))
    follow_html, follow_used = news_context(a)
    rels = []
    seen = {b["slug"] for b in follow_used}
    for slug in re.findall(r'href="(?:\.\./news/)?([a-z0-9-]+)\.html"', " ".join(a["body"])):
        b = _by_slug.get(slug)
        if not b or slug in seen:
            continue
        seen.add(slug)
        rels.append(b)
    for b in related(a, 16):
        if b["slug"] in seen:
            continue
        seen.add(b["slug"])
        rels.append(b)
        if len(rels) >= 8:
            break
    rels = rels[:8]
    mid_items, end_items = rels[:4], (rels[4:8] or rels[:4])
    mid_at = min(max(2, len(a["body"]) // 2), len(a["body"]) - 1) if len(a["body"]) >= 2 else None
    hub_href = f'../topics/{a["_hubs"][0]["slug"]}.html' if a.get("_hubs") else ""
    linked_hub = False
    chunks = []
    for i, p in enumerate(a["body"]):
        para = f'<p{" class=lede" if i == 0 else ""}>{p}</p>' + "".join(ins.get(i + 1, []))
        if hub_href and not linked_hub:
            if hub_href in para:
                linked_hub = True
            else:
                new = link_first_term(para, a["_hubs"][0]["name"], hub_href)
                linked_hub = new != para
                para = new
        chunks.append(para)
        if mid_at and i + 1 == mid_at:
            chunks.append(next_reads(mid_items, "Related reading", "../img/", lambda b: b["slug"] + ".html"))
    body = "".join(chunks)
    if isinstance(ld.get("image"), list):
        ld["image"] += [{"@type": "ImageObject", "url": f"{SITE_URL}/img/{m['name']}-1200.webp", "width": m["w"], "height": m["h"], "caption": sp.get("caption") or sp["alt"]} for m, sp in a["_inl"]]
    upd = a.get("updated", a["date"])
    ana = "".join(f'<aside class="note analysis"><h2>Analysis</h2><p>{p}</p></aside>' for p in a.get("analysis", []))
    _dis = re.sub(r"\s*The image is an AI-generated illustration, not a photo of the Føtex trial\.", "", a.get("disclaimer") or "")
    dis = f'<aside class="note"><strong>Note:</strong> {_dis}</aside>' if _dis else ""
    why = ""
    if a.get("kind") == "trending" and a.get("why"):
        why = '<aside class="why"><h2>Why it\'s trending</h2><ul>' + "".join(f"<li>{w}</li>" for w in a["why"]) + "</ul></aside>"
    src = "".join(f'<li><a href="{esc(s["url"])}" rel="noopener">{esc(s["title"])}</a></li>' for s in a["sources"])
    tag = '<span class="tag trend">Trending</span> ' if a.get("kind") == "trending" else ""
    rel = next_reads(end_items, "Read next", "../img/", lambda b: b["slug"] + ".html")
    if a["slug"] in _TRK_EARLY: rel += '<p class="meta">This story is part of our <a href="../humanoid-robot-deployment-tracker.html">humanoid robot deployment tracker</a>.</p>'
    if a["_hubs"]: rel += '<p class="meta">More on: ' + " · ".join(f'<a href="../topics/{h["slug"]}.html">{esc(h["name"])}</a>' for h in a["_hubs"]) + "</p>"
    if a["_hubs"]:
        hub = a["_hubs"][0]
        trail = [("News", f"{SITE_URL}/", f"{SITE_URL}/"), (hub["name"], f"../topics/{hub['slug']}.html", f"{SITE_URL}/topics/{hub['slug']}.html"), (a["title"], None, u)]
    else:
        trail = [("News", f"{SITE_URL}/", f"{SITE_URL}/"), ("Topics", "../topics/", f"{SITE_URL}/topics/"), (a["title"], None, u)]
    crumbs = crumbs_html([(name, href) for name, href, _abs in trail])
    bld = crumbs_ld([(name, absu) for name, _href, absu in trail])
    cmp = explainer_compare(a, rels)
    byline = f'<p class="byline">By <a rel="author" href="{SITE_URL}/about.html">{NAME} Staff</a> · Published {published_html(a)} · Last updated <time datetime="{upd}">{fd(upd)}</time></p>'
    extra = COST_CALC if a["slug"] == "humanoid-robot-prices-compared-2026" else ""
    c = f'{fig}<article class="prose art">{crumbs}<p style="margin:18px 0 0">{tag}<span class="tag">{esc(a["cat"])}</span></p><h1>{esc(a["title"])}</h1>{byline}{body}{ana}{why}{dis}{extra}{follow_html}{cmp}<div class="src"><h2>Sources</h2><p class="meta">Every factual claim above comes from these sources. See our <a href="../standards.html">editorial standards</a> and <a href="../corrections.html">corrections policy</a>.</p><ul>{src}</ul></div>{rel}<p><a href="{SITE_URL}/">← All news</a></p></article>'
    page(f"news/{a['slug']}.html", seo_title(a), META_DESC.get(a["slug"], a["summary"]), c, 1, [ld, bld], "article", a["_og"])

L = f"<strong>{LLC}</strong>"
CORRECTIONS = [  # (date, article slug, text) - newest first; add an entry for every significant correction
    ("2026-10-23", "nvidia-isaac-agile-one-sn-reference-humanoid", "Corrected the publication date to 21 October 2026 (NVIDIA's press release date; it was previously given as 20 October). Replaced an unsourced opinion sentence with attributed details from the press release."),
    ("2026-10-23", "korea-safety-rules-robros-humanoids-factories", "Removed a claim, not supported by the cited source, that this was one of the first such regulatory moves anywhere. Clarified that this is a demonstration exemption for one Robros project, not a general rule change."),
    ("2026-10-23", "tesla-optimus-deliveries-late-2027", "Reworded the headline and text to attribute all statements to Tesla management as reported by Electrek, and added a note that the dates are targets."),
    ("2026-10-23", "fotex-unitree-hive-grocery-restocking-pilot", "Reworded for attribution to ESM Magazine and added details reported by it (rollout targets, staffing aim)."),
    ("2026-10-23", "minerva-humanoids-10m-pre-seed-general-catalyst", "Reworded the headline and text to attribute all claims to the company's press release and added a note that they are unverified."),
]
CLOG = "<ul>" + "".join(f'<li><time datetime="{d}">{fd(d)}</time> · <a href="news/{sl}.html">{sl.replace("-", " ")}</a>: {esc(t)}</li>' for d, sl, t in CORRECTIONS) + "</ul>"
CONTACT = (f'<p>Email: <a href="mailto:{EMAIL}">{EMAIL}</a></p>' if EMAIL else '') + f'<p>Open an issue on our public tracker: <a href="{ISSUES}" rel="noopener">{ISSUES}</a></p>'
analytics = "We use Cloudflare Web Analytics, a privacy-focused service that measures page views without cookies or cross-site tracking. " if CF_BEACON_TOKEN else ""
FORM = f'''<h2>Send us a message</h2><div id="thanks" class="note" role="status" tabindex="-1" hidden><h2>Thank you</h2><p>Your message has been sent. We will reply if a response is needed.</p></div><form id="cf" class="cf" method="POST" action="https://formsubmit.co/{FORM_TO}" data-ajax="https://formsubmit.co/ajax/{FORM_TO}"><p><label for="cf-name">Name</label><input id="cf-name" name="name" type="text" autocomplete="name" required maxlength="120"></p><p><label for="cf-email">Email</label><input id="cf-email" name="email" type="email" autocomplete="email" required maxlength="200"></p><p><label for="cf-msg">Message</label><textarea id="cf-msg" name="message" rows="6" required maxlength="4000"></textarea></p><input type="text" name="_honeypot" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px;opacity:0"><input type="hidden" name="_subject" value="HumanoidBeat contact"><input type="hidden" name="_captcha" value="false"><input type="hidden" name="_template" value="table"><input type="hidden" name="_next" value="{SITE_URL}/contact.html?sent=1#thanks"><p><button type="submit" class="btn">Send message</button></p><p id="cf-err" role="alert" hidden>Sorry, the message could not be sent. Please try again, or use the GitHub link below.</p><p class="fine">Messages are emailed to the site owner only so we can respond. They are not shared or sold. See our <a href="privacy.html">privacy policy</a>.</p></form>'''
legal = {
"about.html": ("About", f"<h1>About {NAME}</h1><p>{NAME} is an independent publication covering humanoid robots: the companies, the technology, the deployments and the policy. Every story is written originally, leads with the answer, and links to the sources its facts come from. We do not invent facts or quotes. See our <a href=\"standards.html\">editorial standards</a>, <a href=\"corrections.html\">corrections policy</a> and <a href=\"contact.html\">contact page</a>.</p><h2>Who writes the stories</h2><p class=\"byline\">By <a rel=\"author\" href=\"about.html\">{NAME} Staff</a></p><p>Humanoid News Staff is the editorial desk for this site. Every story uses that byline. We do not publish staff biographies or personal credentials. The desk follows the <a href=\"standards.html\">editorial standards</a> and logs meaningful fixes on the <a href=\"corrections.html\">corrections</a> page.</p><h2>Images</h2><p>Most images on {NAME} are photorealistic illustrations made for the story. Each one has a small <a href=\"image-policy/\">Source</a> link to the image policy. They are generic and do not depict real people or real news events.</p>"),
"contact.html": ("Contact", f"<h1>Contact</h1>{FORM}<h2>Alternative: public issue tracker</h2>{CONTACT}<p>For corrections, please include the article link, the sentence in question, and a source that supports the fix. Please do not post private personal information in a public issue. See our <a href=\"corrections.html\">corrections policy</a>.</p>"),
"corrections.html": ("Corrections Policy", f"<h1>Corrections Policy</h1><p>We aim to be accurate. If we get something wrong, we fix it and say so.</p><h2>How we correct</h2><ul><li>Factual errors are corrected in the article as soon as they are verified, and the article's <strong>Last updated</strong> date changes.</li><li>Significant corrections are logged below with the date and what changed.</li><li>If a claim cannot be verified against a cited source, we soften it or remove it.</li><li>We will review and, where justified, remove or amend content about a named person or company on request, once the concern is identified and the sources checked.</li></ul><h2>How to report an error</h2>{CONTACT}<h2>Corrections log</h2>{CLOG}"),
"standards.html": ("Editorial Standards", f"<h1>Editorial Standards: Sources and Ethics</h1><h2>Sourcing</h2><ul><li>Every factual claim must trace to a named, linkable source (company announcement, regulator or government release, filing, or reputable news outlet) listed at the bottom of the article.</li><li>We prefer primary sources and say when a claim is only a company's own statement (\"according to the company\").</li><li>We do not publish unsourced numbers, dates, or quotes. If we cannot verify something, we leave it out.</li></ul><h2>Original writing</h2><ul><li>Articles are written in our own words. We use only brief, attributed quotations.</li></ul><h2>Fairness</h2><ul><li>We do not state or imply wrongdoing by any person or company unless an authoritative source reports it, and then we attribute it.</li><li>We do not speculate about individuals.</li></ul><h2>Opinion and analysis</h2><ul><li>Analysis and opinion are clearly labelled as such and kept separate from reported facts.</li></ul><h2>Company announcements vs. verified claims</h2><ul><li>Statements, figures and timelines that come from a company's own announcement are attributed to that company, and we say when they have not been independently verified.</li><li>We describe something as confirmed only where an independent source we cite supports it.</li><li>Targets, forecasts and roadmaps stated by companies are reported as their targets, not as outcomes. We do not promise or imply any result for readers, customers or investors.</li></ul><h2>Images</h2><ul><li>Images are photorealistic illustrations. Each has a small <a href=\"image-policy/\">Source</a> link to the image policy page. They do not depict real identifiable people or real news events.</li></ul><h2>Not advice</h2><ul><li>Nothing on the site is investment, legal, medical or other professional advice. Articles about funding or listed companies are reports of announcements, not recommendations.</li></ul><h2>Updates</h2><ul><li>Each article shows its published and last-updated dates. See the <a href=\"corrections.html\">corrections policy</a>.</li><li>Stories are bylined Humanoid News Staff, the site's editorial desk. That byline links to the about page. It is not a personal biography.</li></ul><p>Independence: {NAME} is not affiliated with the companies it covers unless stated. Ownership details are in our <a href=\"terms.html\">Terms of Use</a>.</p><p><em>Last updated: 20 November 2026.</em></p>"),
"terms.html": ("Terms of Use", f"<h1>Terms of Use</h1><p>These Terms govern your use of {NAME}, owned and operated by {L} (\"we\"). By using the site you agree to them.</p><h2>Content</h2><p>All original content is © 2026 {LLC}. You may share links and brief quotations with attribution. Third-party trademarks belong to their owners and are used for identification only.</p><h2>No warranty</h2><p>The site is provided \"as is\" without warranties of any kind. To the fullest extent permitted by law, {LLC} is not liable for any damages arising from your use of the site.</p><h2>Governing law</h2><p>These Terms are governed by the laws of the State of Florida, USA, and any dispute shall be resolved in the state or federal courts located in Florida.</p><h2>Changes</h2><p>We may update these Terms; continued use means acceptance.</p>"),
"privacy.html": ("Privacy Policy", f"<h1>Privacy Policy</h1><p>This policy explains how {L}, operator of {NAME}, handles information.</p><h2>What we collect</h2><p>{analytics}Our hosting provider may log standard technical data (such as IP address and browser type) for security and operations. If you contact us through the contact form, your name, email address and message are sent by email to the site owner via the FormSubmit.co form service, and we keep them only to respond.</p><h2>Google Analytics 4</h2><p>We use Google Analytics 4, a web analytics service provided by Google, to understand how visitors use this site. It collects information such as pages viewed, time on page, referring site, approximate location (country or city, derived from IP address, which Google Analytics 4 does not store), device, browser and operating system. Where you consent, it sets first-party cookies (such as _ga and _ga_*) to distinguish visits. Analytics and advertising storage are set to denied by default using Google Consent Mode, and analytics cookies are only set after you give consent through the consent choice delivered by Google; without consent, Google may receive limited cookieless signals. Learn how Google uses data at <a href=\"https://policies.google.com/technologies/partner-sites\" rel=\"noopener\">policies.google.com/technologies/partner-sites</a>. You can opt out of Google Analytics with the <a href=\"https://tools.google.com/dlpage/gaoptout\" rel=\"noopener\">Google Analytics opt-out browser add-on</a>.</p><h2>Advertising</h2><p>This site uses Google AdSense. Google and its advertising partners use cookies and similar technologies to serve and measure ads, including ads based on your previous visits to this or other websites. You can learn how Google uses data from sites that use its services, and manage ad personalisation, at <a href=\"https://policies.google.com/technologies/ads\" rel=\"noopener\">policies.google.com/technologies/ads</a>. Visitors in the EU and UK are shown a consent choice delivered by Google. We do not run a separate consent banner.</p><h2>Google advertising cookies and your choices</h2><p>Third-party vendors, including Google, use cookies to serve ads based on a user’s prior visits to this website or other websites. Google’s use of advertising cookies enables it and its partners to serve ads based on your visit to this site and/or other sites on the Internet. You may opt out of personalized advertising by visiting <a href=\"https://adssettings.google.com/\" rel=\"nofollow noopener\">Google Ads Settings</a>. Alternatively, you can opt out of a third-party vendor’s use of cookies for personalized advertising at <a href=\"https://www.aboutads.info/choices/\" rel=\"nofollow noopener\">aboutads.info/choices</a>. For more information, see <a href=\"https://policies.google.com/technologies/partner-sites\" rel=\"nofollow noopener\">how Google uses information from sites or apps that use its services</a>.</p><h2>Sharing</h2><p>We do not sell personal information.</p><h2>Your rights</h2><p>You may request access to or deletion of information you sent us through our <a href=\"contact.html\">contact page</a>.</p><h2>Governing law</h2><p>This policy is governed by the laws of the State of Florida, USA.</p>"),
"disclaimer.html": ("Disclaimer", f"<h1>Disclaimer</h1><p>Content on {NAME} is for general information only and is not investment, legal or professional advice. We work to verify facts against cited sources but cannot guarantee completeness or accuracy. Reports of funding, earnings or company plans are summaries of announcements, not recommendations to buy, sell or hold any security. Images are illustrations and not photographs of real events. {NAME} is not affiliated with any company it covers unless stated. Company names, product names and logos are trademarks of their owners. {NAME} is owned and operated by {L}, and this disclaimer is governed by the laws of the State of Florida, USA.</p>"),
}
CR = "<p>© 2026 Joshua Israel Ventures LLC. All rights reserved. HumanoidBeat is a trade name of Joshua Israel Ventures LLC, a Florida limited liability company.</p>"
for f in ("terms.html", "privacy.html", "disclaimer.html"): legal[f] = (legal[f][0], legal[f][1] + CR)
for f, (t, c) in legal.items(): page(f, f"{t} | {NAME}", (f"{t} for {NAME}, operated by {LLC}." if f in ("terms.html","privacy.html","disclaimer.html") else f"{t} for {NAME}."), f'<div class="prose page">{c}</div>', 0)
os.makedirs(OUT + "/topics", exist_ok=True)
for h in HUBS:
    hu = f"{SITE_URL}/topics/{h['slug']}.html"
    others = " · ".join(f'<a href="{o["slug"]}.html">{esc(o["name"])}</a>' for o in HUBS if o is not h)
    lst = "".join(f'<li><a href="../news/{a["slug"]}.html"><strong>{esc(a["title"])}</strong></a><br><span class="meta"><time datetime="{a["date"]}">{fd(a["date"])}</time></span> {esc(a["summary"])}</li>' for a in h["items"])
    hld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": h["h1"], "url": hu, "description": h["intro"], "publisher": PUB,
           "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE_URL}/news/{a['slug']}.html", "name": a["title"]} for i, a in enumerate(h["items"])]}}
    g = HUB_GUIDE.get(h["slug"]); gh = ""
    if g:
        gh = f'<h2>What we know so far</h2><p class="meta">As of {g["asof"]}, based on the stories below and their cited sources.</p><ul>' + "".join(f"<li>{x}</li>" for x in g["facts"]) + "</ul><h2>Questions readers ask</h2>" + "".join(f"<h3>{esc(q)}</h3><p>{esc(ans)}</p>" for q, ans in g["faq"]) + "<h2>All stories</h2>"
        hld = {"@context": "https://schema.org", "@graph": [{k: v for k, v in hld.items() if k != "@context"}, {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in g["faq"]]}]}
    ht = f"{h['h1']} | HumanoidBeat"
    hub_crumbs = crumbs_html([("News", f"{SITE_URL}/"), ("Topics", f"{SITE_URL}/topics/"), (h["name"], None)])
    hub_bld = crumbs_ld([("News", f"{SITE_URL}/"), ("Topics", f"{SITE_URL}/topics/"), (h["name"], hu)])
    latest = next_reads(h["items"][:4], "Latest in this topic", "../img/", lambda b: "../news/" + b["slug"] + ".html")
    cmp = compare_box("Check another topic", [(o["slug"] + ".html", o["name"]) for o in HUBS if o is not h][:3])
    byline = f'<p class="byline">By <a rel="author" href="{SITE_URL}/about.html">{NAME} Staff</a></p>'
    page(f"topics/{h['slug']}.html", ht if len(ht) <= 65 else h["h1"], HUB_META.get(h["slug"]) or ((h["intro"][:155].rsplit(" ", 1)[0] + "…") if len(h["intro"]) > 158 else h["intro"]),
         f'<div class="prose page hub">{hub_crumbs}<h1>{esc(h["h1"])}</h1>{byline}<p>{esc(h["intro"])}</p><p class="meta">{len(h["items"])} stories · last updated <time datetime="{h["items"][0]["date"]}">{fd(h["items"][0]["date"])}</time></p>{latest}{gh}{('<p>See every pilot side by side in our <a href="../humanoid-robot-deployment-tracker.html">humanoid robot deployment tracker</a>.</p>' if h["slug"] == "deployments" and len(_TRK_EARLY) >= 5 else "")}<ul class="hub-list">{lst}</ul>{cmp}<h2>Other topics</h2><p>{others}</p></div>', 1, [hld, hub_bld])
# Topic index
if HUBS:
    lis = "".join(f'<li><a href="{h["slug"]}.html"><strong>{esc(h["name"])}</strong></a> <span class="meta">({len(h["items"])} stories)</span><br>{esc(h["intro"])}</li>' for h in HUBS)
    ild = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Humanoid robot topics", "url": f"{SITE_URL}/topics/", "description": "Browse HumanoidBeat by company and theme. Each hub lists matching stories, newest first, with sources on the article.", "publisher": PUB,
           "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE_URL}/topics/{h['slug']}.html", "name": h["name"]} for i, h in enumerate(HUBS)]}}
    topics_crumbs = crumbs_html([("News", f"{SITE_URL}/"), ("Topics", None)])
    topics_bld = crumbs_ld([("News", f"{SITE_URL}/"), ("Topics", f"{SITE_URL}/topics/")])
    page("topics/index.html", "Humanoid robot topics | HumanoidBeat",
         "Browse HumanoidBeat by company and theme: Figure, Unitree, Agility, NVIDIA, deployments, research, funding and regional coverage.",
         f'<div class="prose page">{topics_crumbs}<h1>Topics</h1><p class="byline">By <a rel="author" href="{SITE_URL}/about.html">{NAME} Staff</a></p><p>These pages group our humanoid robot reporting by company and theme. The sources for each claim live on the story.</p><ul class="hub-list">{lis}</ul></div>', 1, [ild, topics_bld])

# ---------------------------------------------------------------- deployment tracker (evergreen, linkable; every row links to a sourced story)
TRK = json.load(open("content/tracker.json")) if os.path.exists("content/tracker.json") else []
_bys = {a["slug"]: a for a in A}
TRK = [t for t in TRK if t["story"] in _bys]
TRK_SLUGS = {t["story"] for t in TRK}
TRK_PATH = "humanoid-robot-deployment-tracker.html"
TRK_CSV = "humanoid-robot-deployment-tracker.csv"
TRK_CARD = "img/deployment-matrix-summary.png"
STAGE_LABEL = {"announced": "Announced", "pilot": "Pilot", "operating": "Operating"}
CONF_LABEL = {"customer-confirmed": "Customer-confirmed", "vendor-only": "Vendor-only"}

def _trk_counts(rows):
    stages = {k: sum(1 for t in rows if t.get("stage") == k) for k in STAGE_LABEL}
    confs = {k: sum(1 for t in rows if t.get("confirmation") == k) for k in CONF_LABEL}
    hours_known = sum(1 for t in rows if t.get("known_hours") and not str(t.get("known_hours")).lower().startswith("unknown"))
    return stages, confs, hours_known

def write_tracker_csv(rows):
    path = os.path.join(OUT, TRK_CSV)
    fields = ["id", "robot", "where", "stage", "confirmation", "tasks", "units", "supervision", "known_hours", "unknowns", "status", "evidence_date", "evidence", "story_url"]
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for t in rows:
            w.writerow({
                "id": t.get("id", ""),
                "robot": t["robot"],
                "where": t["where"],
                "stage": t.get("stage", ""),
                "confirmation": t.get("confirmation", ""),
                "tasks": t["tasks"],
                "units": t.get("units", "Unknown"),
                "supervision": t.get("supervision", "Unknown"),
                "known_hours": t.get("known_hours", "Unknown"),
                "unknowns": t.get("unknowns", ""),
                "status": t["status"],
                "evidence_date": t.get("evidence_date", _bys[t["story"]]["date"]),
                "evidence": t.get("evidence", ""),
                "story_url": f"{SITE_URL}/news/{t['story']}.html",
            })

def write_tracker_card(rows, updated):
    from PIL import Image, ImageDraw, ImageFont
    stages, confs, hours_known = _trk_counts(rows)
    im = Image.new("RGB", (1200, 630), "#0a0e14")
    d = ImageDraw.Draw(im)
    try:
        font_lg = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 42)
        font_md = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 26)
        font_sm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    except OSError:
        font_lg = font_md = font_sm = ImageFont.load_default()
    d.rectangle((0, 0, 1200, 8), fill="#22d3ee")
    d.text((48, 36), "HumanoidBeat deployment matrix", fill="#e8eef5", font=font_lg)
    d.text((48, 96), f"{len(rows)} sourced entries  ·  updated {fd(updated)}", fill="#9fb0c3", font=font_md)
    boxes = [
        (48, 160, 270, "Announced", str(stages["announced"])),
        (334, 160, 270, "Pilot", str(stages["pilot"])),
        (620, 160, 270, "Operating", str(stages["operating"])),
        (906, 160, 246, "Hours known", str(hours_known)),
        (48, 360, 540, "Customer-confirmed", str(confs["customer-confirmed"])),
        (612, 360, 540, "Vendor-only", str(confs["vendor-only"])),
    ]
    for x, y, w, label, value in boxes:
        d.rounded_rectangle((x, y, x + w, y + 160), radius=16, fill="#111823", outline="#1f2b3a")
        d.text((x + 20, y + 24), label, fill="#9fb0c3", font=font_sm)
        d.text((x + 20, y + 68), value, fill="#22d3ee", font=font_lg)
    d.text((48, 560), "humanoidbeat.com/humanoid-robot-deployment-tracker.html", fill="#9fb0c3", font=font_sm)
    os.makedirs(OUT + "/img", exist_ok=True)
    im.save(os.path.join(OUT, TRK_CARD), "PNG", optimize=True)

if len(TRK) >= 5:
    _tu = f"{SITE_URL}/{TRK_PATH}"
    _upd = "2026-12-23"
    write_tracker_csv(TRK)
    write_tracker_card(TRK, _upd)
    _stages, _confs, _hours_known = _trk_counts(TRK)
    def _pill(kind, value):
        label = STAGE_LABEL.get(value) or CONF_LABEL.get(value) or value
        return f'<span class="pill {esc(kind)} {esc(value)}">{esc(label)}</span>'
    _rows = "".join(
        f'<tr data-stage="{esc(t.get("stage",""))}" data-confirmation="{esc(t.get("confirmation",""))}">'
        f'<td><strong>{esc(t["robot"])}</strong><br><span class="meta">{esc(t["where"])}</span></td>'
        f'<td>{_pill("stage", t.get("stage",""))}</td>'
        f'<td>{_pill("conf", t.get("confirmation",""))}</td>'
        f'<td>{esc(t["tasks"])}</td>'
        f'<td>{esc(t.get("units","Unknown"))}</td>'
        f'<td>{esc(t.get("supervision","Unknown"))}</td>'
        f'<td>{esc(t.get("known_hours","Unknown"))}</td>'
        f'<td>{esc(t.get("unknowns",""))}</td>'
        f'<td><a href="news/{t["story"]}.html">Our report</a><br><span class="meta"><time datetime="{esc(t.get("evidence_date", _bys[t["story"]]["date"]))}">{fd(t.get("evidence_date", _bys[t["story"]]["date"]))}</time></span>'
        f'<br><span class="meta">{esc(t.get("evidence",""))}</span></td></tr>'
        for t in TRK)
    _cards = (
        f'<div class="sum-cards" id="summary-cards">'
        f'<article class="sum-card"><h2>Entries</h2><p class="sum-n">{len(TRK)}</p><p>Each row is tied to a dated HumanoidBeat report.</p></article>'
        f'<article class="sum-card"><h2>Announced</h2><p class="sum-n">{_stages["announced"]}</p><p>A plan, order, exemption or target. Work has not been shown as under way.</p></article>'
        f'<article class="sum-card"><h2>Pilot</h2><p class="sum-n">{_stages["pilot"]}</p><p>A trial, proof of concept or training run, as the cited source describes it.</p></article>'
        f'<article class="sum-card"><h2>Operating</h2><p class="sum-n">{_stages["operating"]}</p><p>The source says the robots are working. That is still the source\'s claim.</p></article>'
        f'<article class="sum-card"><h2>Customer-confirmed</h2><p class="sum-n">{_confs["customer-confirmed"]}</p><p>A named customer, or the site operator, is on the record in the cited reporting.</p></article>'
        f'<article class="sum-card"><h2>Vendor-only</h2><p class="sum-n">{_confs["vendor-only"]}</p><p>The claim rests on the robot maker or a partner, without a customer confirmation in our sources.</p></article>'
        f'<article class="sum-card"><h2>Hours published</h2><p class="sum-n">{_hours_known}</p><p>Rows where a source gave a visit length or a claimed task duration. Most rows have no hours.</p></article>'
        f'</div>'
    )
    _share = (
        '<div class="share-bar">'
        f'<p><a class="btn" href="{TRK_CSV}" download>Download CSV</a> '
        f'<a class="btn ghost" href="{TRK_CARD}" download>Download summary card</a> '
        '<button type="button" class="btn ghost" id="trk-copy">Copy summary</button></p>'
        f'<figure class="share-card"><img src="{TRK_CARD}" width="1200" height="630" alt="Summary card showing announced, pilot, operating, customer-confirmed and vendor-only counts from the HumanoidBeat deployment matrix" loading="lazy" decoding="async"><figcaption>Shareable summary card, generated from the matrix on this page.</figcaption></figure>'
        '</div>'
    )
    _filters = (
        '<form class="trk-filters" id="trk-filters">'
        '<p><label for="flt-stage">Stage</label> <select id="flt-stage"><option value="">All stages</option><option value="announced">Announced</option><option value="pilot">Pilot</option><option value="operating">Operating</option></select></p>'
        '<p><label for="flt-conf">Confirmation</label> <select id="flt-conf"><option value="">All rows</option><option value="customer-confirmed">Customer-confirmed</option><option value="vendor-only">Vendor-only</option></select></p>'
        '<p class="meta" id="flt-count"></p>'
        '</form>'
    )
    _intro = "Which humanoid robots are announced, in a pilot, or operating, and who actually confirmed it? This matrix lists every pilot, trial and deployment HumanoidBeat has reported. Each row separates announced work from pilots and operating claims, customer confirmation from vendor-only claims, and records the task, units, human supervision, known hours and the unknowns, with the date of the evidence."
    _how = ("<h2>How this matrix works</h2><ul>"
            "<li>Each row comes from a HumanoidBeat report, and each report links to its original sources at the bottom.</li>"
            "<li><strong>Announced</strong> means a plan, order, exemption or target. <strong>Pilot</strong> means a trial or proof of concept. <strong>Operating</strong> means the cited source says the robots are working. Those labels follow the source; they are not our inspection of the site.</li>"
            "<li><strong>Customer-confirmed</strong> means a named customer or the site operator is on the record in the reporting we cite. <strong>Vendor-only</strong> means the claim rests on the robot maker or a partner.</li>"
            "<li>Units, supervision and hours are filled only when a source gives them. If the source is silent, the cell says Unknown.</li>"
            "<li>Company targets stay targets. Robot counts appear only where a source gives them. Spot something missing or out of date? <a href=\"contact.html\">Tell us</a>.</li></ul>")
    _tfaq = [("Where are humanoid robots being used today?", "In the reports we track, humanoid robots are being trialled or used mainly in car and parts factories, in logistics, in a Danish supermarket restocking pilot, in a supervised home-cleaning service in San Francisco, and in a handful of company-run factory trials. Most rows are announcements or pilots rather than large-scale deployments."),
             ("What is the difference between announced, pilot and operating?", "Announced means a plan, order or target. Pilot means a trial or proof of concept. Operating means the cited source says the robots are working. A company can call a project a deployment while the published evidence still describes a pilot."),
             ("Why do so many cells say Unknown?", "Most announcements do not publish robot counts, supervision ratios or hours worked. The matrix records that gap instead of filling it with an estimate."),
             ("Are these robots replacing workers?", "The companies in these reports describe the robots as taking on repetitive or physically demanding tasks. None of the sources we cite report specific job losses, and most projects are still at the pilot stage."),
             ("How often is the tracker updated?", "We update it when we publish a new report on a humanoid pilot or deployment, or when we recode the evidence fields. The date at the top shows the latest matrix update.")]
    _faqh = "<h2>Common questions</h2>" + "".join(f"<h3>{esc(q)}</h3><p>{esc(x)}</p>" for q, x in _tfaq)
    _tld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Humanoid robot deployment tracker", "url": _tu, "description": _intro, "dateModified": _upd, "publisher": PUB,
             "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": f'{t["robot"]}: {t["where"]}', "url": f"{SITE_URL}/news/{t['story']}.html"} for i, t in enumerate(TRK)]}},
            {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": x}} for q, x in _tfaq]},
            {"@context": "https://schema.org", "@type": "Dataset", "name": "HumanoidBeat deployment matrix", "description": _intro, "url": _tu, "dateModified": _upd, "creator": PUB,
             "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": f"{SITE_URL}/{TRK_CSV}"}]}]
    _hubl = " · ".join(f'<a href="topics/{h["slug"]}.html">{esc(h["name"])}</a>' for h in HUBS)
    _trk_sorted = sorted({t["story"]: _bys[t["story"]] for t in TRK}.values(), key=lambda a: a.get("date", ""), reverse=True)
    _reads = next_reads(_trk_sorted[:4], "Read a deployment report", "img/", lambda b: "news/" + b["slug"] + ".html")
    _cmp = compare_box("Check another", [
        ("topics/deployments.html", "Pilots and deployments"),
        ("news/published-humanoid-runtimes-and-recharge-times.html", "Published runtimes and recharge times"),
        ("news/humanoid-robot-prices-compared-2026.html#operating-cost", "Operating cost per productive hour"),
    ])
    _trk_crumbs = crumbs_html([("News", f"{SITE_URL}/"), ("Deployment tracker", None)])
    _trk_bld = crumbs_ld([("News", f"{SITE_URL}/"), ("Deployment tracker", _tu)])
    _summary_text = f"HumanoidBeat deployment matrix, updated {fd(_upd)}: {len(TRK)} entries; {_stages['announced']} announced, {_stages['pilot']} pilot, {_stages['operating']} operating; {_confs['customer-confirmed']} customer-confirmed, {_confs['vendor-only']} vendor-only. {_tu}"
    page(TRK_PATH, "Humanoid Robot Deployment Tracker | HumanoidBeat",
         "Evidence matrix of humanoid robot deployments: announced, pilot or operating, customer-confirmed or vendor-only, with tasks, units, supervision, hours and unknowns.",
         f'<div class="prose page hub tracker">{_trk_crumbs}<h1>Humanoid robot deployment tracker</h1><p class="byline">By <a rel="author" href="{SITE_URL}/about.html">{NAME} Staff</a></p><p>{esc(_intro)}</p><p class="meta">{len(TRK)} entries · last updated <time datetime="{_upd}">{fd(_upd)}</time></p>'
         f'{_cards}{_share}{_filters}'
         f'<div class="tbl matrix"><table><thead><tr><th scope="col">Robot and site</th><th scope="col">Stage</th><th scope="col">Confirmation</th><th scope="col">Task</th><th scope="col">Units</th><th scope="col">Human supervision</th><th scope="col">Known hours</th><th scope="col">Unknowns</th><th scope="col">Dated evidence</th></tr></thead><tbody>{_rows}</tbody></table></div>'
         f'<p class="meta" id="trk-summary" hidden>{esc(_summary_text)}</p>'
         f'{_reads}{_how}{_faqh}{_cmp}<h2>Browse by topic</h2><p>{_hubl}</p></div>', 0, [_tld[0], _tld[2], _trk_bld], extra_head=f'<script type="application/ld+json">{json.dumps(_tld[1], ensure_ascii=False)}</script>',
         image={"url": f"{SITE_URL}/{TRK_CARD}", "alt": "HumanoidBeat deployment matrix summary card"})
else:
    TRK_PATH = None
page("404.html", f"Page not found | {NAME}", "Page not found.", f'<div class="prose page"><h1>Page not found</h1><p>That page does not exist. <a href="{SITE_URL}/">Go to the latest news</a>.</p></div>', 0, base=SITE_URL + "/")

# sitemap (with image extension), robots, llms, feed, indexnow key

# Image policy (Joshua 9 Nov 2026): /image-policy/ with Source captions
_img_pol = """<h1>Image policy</h1><p class="byline">By <a rel="author" href="../about.html">Humanoid News Staff</a></p><p>Most images on HumanoidBeat are illustrations made for the story. They do not show real events, real photographs or real people as they actually appeared, and they are not photos of the events we report. Under each one, a small Source link opens this page.</p><p>Some articles use Creative Commons photographs. These are credited under the image with the photographer, the licence and a link to the original.</p>"""
page("image-policy/index.html", f"Image policy | {NAME}", f"Image policy for {NAME}: how illustrations and Creative Commons images are credited.", f'<div class="prose page">{_img_pol}</div>', 1)

LEGAL_LASTMOD = {"about.html": "2026-12-23", "standards.html": "2026-12-23"}
urls = [("", max(a.get("updated", a["date"]) for a in A), None)] + [(f"news/{a['slug']}.html", "2026-12-23" if a["slug"] == "humanoid-robot-prices-compared-2026" else a.get("updated", a["date"]), a["_og"]) for a in A] + ([("topics/", max(h["items"][0].get("updated", h["items"][0]["date"]) for h in HUBS), None)] if HUBS else []) + [(f"topics/{h['slug']}.html", h["items"][0].get("updated", h["items"][0]["date"]), None) for h in HUBS] + ([(TRK_PATH, _upd, None)] if TRK_PATH else []) + [(f, LEGAL_LASTMOD.get(f, BUILD_DATE), None) for f in legal] + [("image-policy/", "2026-12-23", None)]
def sm(u, d, im):
    x = f"<url><loc>{SITE_URL}/{u}</loc><lastmod>{d}</lastmod>"
    if im: x += f"<image:image><image:loc>{im['url']}</image:loc></image:image>"
    return x + "</url>"
open(OUT + "/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">' + "".join(sm(*x) for x in urls) + "</urlset>\n")
_newest = max(a["date"] for a in A); _cut = (datetime.date.fromisoformat(_newest) - datetime.timedelta(days=2)).isoformat()
open(OUT + "/news-sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">' + "".join(f'<url><loc>{SITE_URL}/news/{a["slug"]}.html</loc><news:news><news:publication><news:name>HumanoidBeat</news:name><news:language>en</news:language></news:publication><news:publication_date>{published_iso(a)}</news:publication_date><news:title>{esc(a["title"])}</news:title></news:news></url>' for a in A if a["date"] >= _cut) + "</urlset>\n")
bots = ["Googlebot", "Bingbot", "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-Web", "anthropic-ai", "PerplexityBot", "CCBot", "Google-Extended", "Applebot", "Applebot-Extended", "Bytespider", "Amazonbot", "Meta-ExternalAgent"]
open(OUT + "/ads.txt", "w").write("")  # AdSense detached 21 Nov 2026 until the account is approved (see seo-central/site-seo-rules.md). Do not re-add.
open(OUT + "/robots.txt", "w").write("".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots) + f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\nSitemap: {SITE_URL}/news-sitemap.xml\n")
open(OUT + f"/{INDEXNOW_KEY}.txt", "w").write(INDEXNOW_KEY)
open(OUT + "/llms.txt", "w").write(f"# {NAME}\n\n> {DESC}\n\n## Articles\n" + "".join(f"- [{a['title']}]({SITE_URL}/news/{a['slug']}.html): {a['summary']}\n" for a in A) + "\n## Topics\n- [Topics](" + SITE_URL + "/topics/): Hubs by company and theme\n" + "".join(f"- [{h['h1']}]({SITE_URL}/topics/{h['slug']}.html)\n" for h in HUBS) + (f"\n## Resources\n- [Humanoid robot deployment tracker]({SITE_URL}/{TRK_PATH}): evidence matrix of announced, pilot and operating humanoid deployments, with a CSV download\n- [Operating cost per productive hour]({SITE_URL}/news/humanoid-robot-prices-compared-2026.html#operating-cost): worksheet using your own supervision, maintenance, uptime and energy assumptions\n" if TRK_PATH else "") + f"\n## About\n- [About]({SITE_URL}/about.html)\n- [Editorial standards]({SITE_URL}/standards.html)\n- [Corrections]({SITE_URL}/corrections.html)\n- [Contact]({SITE_URL}/contact.html)\n- [Image policy]({SITE_URL}/image-policy/)\n- [RSS]({SITE_URL}/feed.xml)\n")
def rfc(d): return datetime.datetime.fromisoformat(d + "T12:00:00+00:00").strftime("%a, %d %b %Y %H:%M:%S +0000")
def rfc_article(a):
    raw = (a.get("publish_at") or "").strip()
    if not raw:
        return rfc(a["date"])
    return _parse_utc(raw).strftime("%a, %d %b %Y %H:%M:%S +0000")
open(OUT + "/feed.xml", "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:media="http://search.yahoo.com/mrss/"><channel><title>{NAME}</title><link>{SITE_URL}/</link><description>{esc(DESC)}</description><language>en</language><atom:link href="{SITE_URL}/feed.xml" rel="self" type="application/rss+xml"/>' + "".join(f"<item><title>{esc(a['title'])}</title><link>{SITE_URL}/news/{a['slug']}.html</link><guid>{SITE_URL}/news/{a['slug']}.html</guid><pubDate>{rfc_article(a)}</pubDate><description>{esc(a['summary'])}</description>" + (f'<media:content url="{a["_og"]["url"]}" type="image/jpeg" medium="image" width="1200" height="630"/>' if a["_og"] else "") + "</item>" for a in A) + "</channel></rss>\n")
open(OUT + "/.nojekyll", "w").write("")
if os.path.exists("docs/CNAME") is False and SITE_URL.startswith("https://") and "github.io" not in SITE_URL:
    open("docs/CNAME", "w").write(SITE_URL.split("//")[1] + "\n")

# images.md: source + licence per image
L2 = ["# Image credits and licences", "", "Generated by `build.py` from `content/articles.json`. Do not edit by hand; add a `note` in the article's `image` object instead.", "",
      "House rule: imagery is AI-generated hyper-realistic photography (supplied as files via /workspace) with the caption 'AI-generated image'.", "",
      "| Image | Used in | Type | Credit | Licence | Source | Note |", "|---|---|---|---|---|---|---|",
      f"| hero.jpg, hero-1200/1920.webp, og-default.jpg | Homepage hero + default og:image | AI-generated photo | AI-generated image | {AI_LICENCE} | src-img/humanoid-hero-photo.jpg | 1280x720 source; 1920 variant is upscaled |",
      f"| favicon, logo, icons | Site-wide | Generated | Humanoid News original artwork | {AI_LICENCE} | n/a | |"]
for a in A:
    if not has_img(a): continue
    im = a["image"]
    if is_ai(im): L2.append(f"| {a['slug']}.jpg | {a['slug']} | {'AI-generated photo' if 'src' in im else 'Generated illustration'} | AI-generated image | {AI_LICENCE} | {im.get('src','n/a')} | {im.get('note','')} |")
    else: L2.append(f"| {a['slug']}.jpg | {a['slug']} | {im.get('kind','photo')} | {im['credit']} | {im['license']} | {im.get('source_url','')} | {im.get('note','')} |")
for a in A:
    for m, sp in a["_inl"]:
        L2.append(f"| {m['name']}-600/1200.webp | {a['slug']} (inline, after paragraph {sp['insert_after_paragraph']}) | AI-generated photo | AI-generated image | {AI_LICENCE} | {os.path.basename(sp['file'])} | {m['srcw']}px-wide source; {sp.get('note','')} |")
pending = [f"Generate `{sp['file']}` in /workspace/humanoid-assets/ for `{a['slug']}` (inline image {n}, after paragraph {sp['insert_after_paragraph']}): {sp.get('brief', sp['alt'])}"
           for a in A for n, sp in enumerate(a.get("inline_images", []), 1) if sp not in [x[1] for x in a["_inl"]]]
L2 += ["", "## TODO (images)", ""] + [f"- [ ] {t}" for t in pending + TODO_IMAGES]
open("images.md", "w").write("\n".join(L2) + "\n")
print("built", len(A), "articles")

# Guard: no internal link may point at an index.html / www / http variant (GSC "alternate"/"redirect" issues)
import re as _re, glob as _g
for _f in _g.glob(OUT + "/**/*.html", recursive=True) + [OUT + "/feed.xml", OUT + "/sitemap.xml", OUT + "/news-sitemap.xml"]:
    _t = open(_f).read()
    _bad = _re.findall(r'(?:href|src|<loc>|<link>)="?(?:[^"<]*index\.html|https?://www\.humanoidbeat\.com[^"<]*|http://humanoidbeat\.com[^"<]*)', _t)
    assert not _bad, (_f, _bad[:3])
