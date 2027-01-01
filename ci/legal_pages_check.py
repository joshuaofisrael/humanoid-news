#!/usr/bin/env python3
"""Link / content checks for legal pages after legal-gate changes."""
from __future__ import annotations
import re, sys
from pathlib import Path
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
PAGES = [
    "index.html", "privacy.html", "terms.html", "disclaimer.html", "corrections.html",
    "standards.html", "about.html", "contact.html", "image-policy/index.html",
    "news/nvidia-isaac-gr00t-explained.html", "news/xinhua-ubtech-humanoid-news-anchors.html",
]

class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__(); self.hrefs = []
    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href")
            if href: self.hrefs.append(href)

def resolve(base: Path, href: str) -> Path | None:
    if href.startswith(("http://", "https://", "mailto:", "#")):
        return None
    href = href.split("#")[0].split("?")[0]
    if not href:
        return None
    return (base.parent / href).resolve()

def main():
    issues = []
    ok = []
    for rel in PAGES:
        path = DOCS / rel
        if not path.exists():
            issues.append(f"missing {rel}"); continue
        text = path.read_text(encoding="utf-8")
        # Required legal-gate markers
        if "cookie-banner" not in text and rel.endswith(".html"):
            issues.append(f"{rel}: missing cookie-banner")
        if "cookie-settings" not in text:
            issues.append(f"{rel}: missing Cookie settings link")
        if "googletagmanager.com/gtag/js" in text or "pagead2.googlesyndication.com" in text:
            issues.append(f"{rel}: tracking script still hard-coded in HTML (should load only after Accept)")
        if rel.startswith("news/"):
            if "AI-generated image" not in text:
                issues.append(f"{rel}: missing in-context AI-generated image label")
            if "Evidence label" not in text and "ev-announced" not in text and "ev-reported" not in text and "ev-confirmed" not in text:
                issues.append(f"{rel}: missing evidence status badge")
            if "corrections.html" not in text or "Corrections:" not in text:
                issues.append(f"{rel}: missing corrections notice")
            if "Source date:" not in text and "Accessed:" not in text:
                issues.append(f"{rel}: missing timestamped source metadata")
        if rel == "privacy.html":
            for needle in ("not</strong> loaded until you click Accept", "Global Privacy Control", "non-personalized", "certified CMP"):
                if needle not in text:
                    issues.append(f"privacy.html missing: {needle}")
        if rel == "standards.html":
            for needle in ("Announced", "Reported", "Confirmed", "timestamped primary"):
                if needle not in text:
                    issues.append(f"standards.html missing: {needle}")
        p = LinkParser(); p.feed(text)
        for href in p.hrefs:
            target = resolve(path, href)
            if target is None:
                continue
            if not str(target).startswith(str(DOCS.resolve())):
                continue
            if not target.exists() and not (target.with_suffix(".html").exists() if not target.suffix else False):
                # allow directory indexes
                if not ((target / "index.html").exists()):
                    issues.append(f"{rel}: broken local link {href}")
        ok.append(rel)
        print("checked", rel)
    ads = (DOCS / "ads.txt").read_text(encoding="utf-8").strip()
    if "pub-5681559774142917" not in ads:
        issues.append("ads.txt missing AdSense publisher id")
    else:
        ok.append("ads.txt")
    print("OK pages", len(ok))
    print("ISSUES", len(issues))
    for i in issues:
        print(" -", i)
    Path(ROOT / "ci" / "legal_pages_results.json").write_text(
        json_dumps := __import__("json").dumps({"ok": ok, "issues": issues}, indent=2), encoding="utf-8")
    sys.exit(1 if issues else 0)

if __name__ == "__main__":
    main()
