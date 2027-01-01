#!/usr/bin/env python3
"""Consent network test for humanoidbeat.com (legal-gate brief).

Runs Playwright against LIVE and an optional local docs/ root.
Records third-party tracking requests, cookies and localStorage:
  (1) first load before interaction
  (2) after Reject
  (3) after withdrawing via Cookie settings then Reject
  (4) after Accept
Also tests Sec-GPC: 1.
Note: real geo-IP cannot be simulated; US (en-US, America/New_York) and
EEA-like (de-DE, Europe/Berlin) contexts are emulated via locale/timezone only.
"""
from __future__ import annotations

import json, os, sys, tempfile, threading, http.server, socketserver
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIVE = os.environ.get("CONSENT_LIVE_URL", "https://humanoidbeat.com/")
LOCAL_ROOT = Path(os.environ.get("CONSENT_LOCAL_ROOT", ROOT / "docs"))
TRACK = (
    "googletagmanager", "google-analytics", "google.com/ccm", "pagead2", "adsbygoogle",
    "doubleclick", "fundingchoices", "googlesyndication", "cloudflareinsights.com/beacon",
)

def is_track(url: str) -> bool:
    u = url.lower()
    return any(t in u for t in TRACK)

def serve_local(directory: Path):
    os.chdir(directory)
    handler = http.server.SimpleHTTPRequestHandler
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, f"http://127.0.0.1:{port}/"

def run_scenario(browser, url: str, locale: str, tz: str, gpc: bool = False):
    from playwright.sync_api import sync_playwright
    ctx = browser.new_context(
        locale=locale,
        timezone_id=tz,
        extra_http_headers={"Sec-GPC": "1"} if gpc else {},
    )
    page = ctx.new_page()
    reqs = []
    page.on("request", lambda r: reqs.append(r.url) if is_track(r.url) else None)

    def snap(label):
        cookies = ctx.cookies()
        try:
            ls = page.evaluate("() => { const o={}; for (let i=0;i<localStorage.length;i++){const k=localStorage.key(i); o[k]=localStorage.getItem(k);} return o; }")
        except Exception:
            ls = {}
        tracked = [u for u in reqs if is_track(u)]
        # reset request log for next phase but keep cumulative too
        return {
            "label": label,
            "tracked_requests": tracked[:50],
            "tracked_count": len(tracked),
            "cookies": [{"name": c["name"], "domain": c.get("domain")} for c in cookies],
            "localStorage": ls,
        }

    page.goto(url, wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(2500)
    phases = [snap("before_interaction")]
    # Reject if banner present
    rej = page.locator("#cookie-reject")
    if rej.count():
        if page.locator("#cookie-banner").is_hidden():
            page.locator("#cookie-settings").click()
            page.wait_for_timeout(300)
        rej.click()
        page.wait_for_timeout(1500)
        phases.append(snap("after_reject"))
        # withdraw then reject again
        page.locator("#cookie-settings").click()
        page.wait_for_timeout(300)
        page.locator("#cookie-reject").click()
        page.wait_for_timeout(1000)
        phases.append(snap("after_withdraw_reject"))
        # Accept
        page.locator("#cookie-settings").click()
        page.wait_for_timeout(300)
        page.locator("#cookie-accept").click()
        page.wait_for_timeout(2500)
        phases.append(snap("after_accept"))
    else:
        phases.append({"label": "no_banner_controls", "tracked_requests": [u for u in reqs if is_track(u)][:50],
                       "tracked_count": len([u for u in reqs if is_track(u)]), "cookies": [], "localStorage": {}})
    # Equal prominence check
    eq = None
    if page.locator("#cookie-accept").count() and page.locator("#cookie-reject").count():
        page.locator("#cookie-settings").click()
        page.wait_for_timeout(200)
        eq = page.evaluate("""() => {
          const a=document.getElementById('cookie-accept');
          const r=document.getElementById('cookie-reject');
          if(!a||!r) return null;
          const ar=a.getBoundingClientRect(); const rr=r.getBoundingClientRect();
          return {accept:{w:ar.width,h:ar.height}, reject:{w:rr.width,h:rr.height},
                  bothVisible: !!(ar.width&&rr.width)};
        }""")
    ctx.close()
    return {"url": url, "locale": locale, "timezone": tz, "gpc": gpc, "phases": phases, "accept_reject_geometry": eq}

def main():
    from playwright.sync_api import sync_playwright
    out = {"note": "Real geo-IP cannot be simulated; locale/timezone only.", "targets": []}
    httpd = None
    local_url = None
    if LOCAL_ROOT.exists():
        httpd, local_url = serve_local(LOCAL_ROOT)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        targets = [("live", LIVE)]
        if local_url:
            targets.append(("local", local_url))
        for name, url in targets:
            for locale, tz in (("en-US", "America/New_York"), ("de-DE", "Europe/Berlin")):
                out["targets"].append({"name": name, **run_scenario(browser, url, locale, tz, gpc=False)})
            out["targets"].append({"name": name, **run_scenario(browser, url, "en-US", "America/New_York", gpc=True)})
        browser.close()
    if httpd:
        httpd.shutdown()
    # Pass criteria for LOCAL branch build: zero tracking before consent / after reject / with GPC
    failures = []
    for t in out["targets"]:
        if t["name"] != "local":
            continue
        for ph in t["phases"]:
            if ph["label"] in ("before_interaction", "after_reject", "after_withdraw_reject") and ph.get("tracked_count", 0) > 0:
                failures.append(f"{t['locale']} {ph['label']}: {ph['tracked_count']} tracking requests")
        if t.get("gpc"):
            # after load with GPC, should not have accepted tracking
            first = t["phases"][0]
            if first.get("tracked_count", 0) > 0:
                failures.append(f"GPC still saw tracking: {first['tracked_count']}")
        geo = t.get("accept_reject_geometry") or {}
        if geo and not geo.get("bothVisible"):
            failures.append(f"{t['locale']}: Accept/Reject not both visible")
    out["local_failures"] = failures
    out["local_pass"] = not failures
    path = ROOT / "ci" / "consent_test_results.json"
    path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps({"local_pass": out["local_pass"], "failures": failures, "wrote": str(path)}, indent=2))
    # Also print live first-load tracked counts for the report
    for t in out["targets"]:
        if t["name"] == "live" and t["locale"] == "en-US" and not t.get("gpc"):
            print("LIVE before_interaction tracked:", t["phases"][0].get("tracked_count"))
    sys.exit(0 if out["local_pass"] else 1)

if __name__ == "__main__":
    main()
