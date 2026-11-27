"""Full-page screenshots of the skills-run site copy at desktop and mobile widths."""
import sys
import subprocess
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

SITE_ROOT: Path = Path(r"C:\Users\Asmodeus\Clodoeb\Личное\exen\skills-run")
PAGES: list[tuple[str, str]] = [
    ("home", "exen-real-estate/index.html"),
    ("catalog", "exen-real-estate/nedvizhimost.html"),
    ("object", "exen-real-estate/obekt-2-1-v-alim-palace-50-m-do-morya-ayash.html"),
]
VIEWPORTS: list[tuple[str, int, int]] = [("desk", 1440, 900), ("mob", 390, 844)]


def main(out_dir: str, port: int = 8093) -> None:
    out: Path = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    server = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"],
        cwd=SITE_ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        time.sleep(1.5)
        with sync_playwright() as p:
            browser = p.chromium.launch()
            for vp_name, w, h in VIEWPORTS:
                ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1)
                page = ctx.new_page()
                for name, path in PAGES:
                    page.goto(f"http://127.0.0.1:{port}/{path}", wait_until="networkidle")
                    # Reveal-on-scroll animations stay hidden in a static capture; scroll through first.
                    page.evaluate("""async () => { for (let y = 0; y < document.body.scrollHeight; y += 600) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 60)); } window.scrollTo(0, 0); }""")
                    page.wait_for_timeout(600)
                    page.screenshot(path=str(out / f"{name}_{vp_name}.png"), full_page=True)
                ctx.close()
            browser.close()
    finally:
        server.terminate()


if __name__ == "__main__":
    main(sys.argv[1])
