"""Serve the concept folder on 127.0.0.1 and save full-page PNGs (desktop 1440x900, mobile 390x844).

Run: PYTHONIOENCODING=utf-8 python _tools/shoot.py [page ...]
"""
from __future__ import annotations

import socket
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT: Path = Path(__file__).resolve().parent.parent
OUT: Path = ROOT / "_shots"
PAGES: list[str] = ["index", "catalog", "object"]
VIEWPORTS: dict[str, dict[str, int]] = {"desktop": {"width": 1440, "height": 900}, "mobile": {"width": 390, "height": 844}}


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main() -> None:
    pages: list[str] = sys.argv[1:] or PAGES
    OUT.mkdir(exist_ok=True)
    port: int = free_port()
    server = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1", "--directory", str(ROOT)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        time.sleep(0.8)
        with sync_playwright() as p:
            browser = p.chromium.launch()
            for vp_name, vp in VIEWPORTS.items():
                ctx = browser.new_context(viewport=vp, device_scale_factor=1, is_mobile=vp_name == "mobile", has_touch=vp_name == "mobile")
                page = ctx.new_page()
                for name in pages:
                    page.goto(f"http://127.0.0.1:{port}/{name}.html", wait_until="networkidle")
                    page.evaluate("document.fonts.ready")
                    # Trigger lazy images before the full-page capture
                    page.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i => i.loading = 'eager')")
                    page.wait_for_timeout(600)
                    overflow: int = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
                    path: Path = OUT / f"{name}-{vp_name}.png"
                    page.screenshot(path=str(path), full_page=True)
                    # Also a first-screen crop for above-the-fold review
                    page.screenshot(path=str(OUT / f"{name}-{vp_name}-fold.png"))
                    print(f"{path.name}: horizontal overflow {overflow}px")
                if vp_name == "mobile" and "catalog" in pages:
                    # Filter sheet state
                    page.goto(f"http://127.0.0.1:{port}/catalog.html", wait_until="networkidle")
                    page.click("[data-open-filters]")
                    page.wait_for_timeout(300)
                    page.screenshot(path=str(OUT / "catalog-mobile-filters.png"))
                    print("catalog-mobile-filters.png")
                ctx.close()
            browser.close()
    finally:
        server.terminate()
        server.wait(timeout=5)


if __name__ == "__main__":
    main()
