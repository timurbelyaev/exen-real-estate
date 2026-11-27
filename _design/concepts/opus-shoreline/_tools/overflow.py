"""List elements wider than the mobile viewport (debug helper)."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
root = Path(__file__).resolve().parent.parent
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 360, "height": 800})
    for name in sys.argv[1:] or ["index", "catalog", "object"]:
        pg.goto((root / f"{name}.html").as_uri()); pg.wait_for_timeout(800)
        res = pg.evaluate("""() => [...document.querySelectorAll('body *')].filter(e => { const r = e.getBoundingClientRect(); return r.right > innerWidth + 1 && r.width > 0; })
          .slice(0, 12).map(e => e.tagName + '.' + e.className + ' right=' + Math.round(e.getBoundingClientRect().right))""")
        print(name, pg.evaluate("document.documentElement.scrollWidth"), res)
    b.close()
