#!/usr/bin/env python3
"""axe-core accessibility scan on home + 2 key pages (local docs/)."""
from __future__ import annotations
import json, threading, http.server, socketserver, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
PAGES = ["/", "/privacy.html", "/news/nvidia-isaac-gr00t-explained.html"]

def main():
    os.chdir(DOCS)
    httpd = socketserver.TCPServer(("127.0.0.1", 0), http.server.SimpleHTTPRequestHandler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{port}"
    from playwright.sync_api import sync_playwright
    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        # inject axe from CDN for each page
        for path in PAGES:
            page.goto(base + path, wait_until="domcontentloaded", timeout=60000)
            page.add_script_tag(url="https://cdnjs.cloudflare.com/ajax/libs/axe-core/4.10.2/axe.min.js")
            page.wait_for_function("() => typeof axe !== 'undefined'")
            data = page.evaluate("""async () => await axe.run(document, { resultTypes: ['violations'] })""")
            viol = [{
                "id": v["id"], "impact": v.get("impact"), "description": v.get("description"),
                "nodes": len(v.get("nodes") or []),
                "help": v.get("help"),
            } for v in data.get("violations", [])]
            results.append({"path": path, "violations": viol, "count": len(viol)})
            print(path, "violations", len(viol))
            for v in viol:
                print(" ", v["impact"], v["id"], v["help"])
        browser.close()
    httpd.shutdown()
    out = ROOT / "ci" / "a11y_results.json"
    out.write_text(json.dumps(results, indent=2), encoding="utf-8")
    # Fail only on serious/critical
    bad = [v for r in results for v in r["violations"] if v.get("impact") in ("critical", "serious")]
    print("serious_or_critical", len(bad))
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
