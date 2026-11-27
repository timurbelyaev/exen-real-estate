"""Screenshot the v2 site at desktop and phone widths, walk the quiz, report console errors and overflow.

Run: python _tools/check.py [out_dir]   (default: _shots next to the site)
"""
from __future__ import annotations

import socket
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

ROOT: Path = Path(__file__).resolve().parent.parent
PAGES: list[tuple[str, str]] = [
    ("home", "index.html"),
    ("catalog", "catalog.html"),
    ("object", "obekt-2-1-v-alim-palace-50-m-do-morya-ayash.html"),
    ("object-noarea", "obekt-dupleks-1-1-v-tece-prime-tedzhe.html"),
]
VIEWPORTS: list[tuple[str, int, int]] = [("desk", 1440, 900), ("mob", 390, 844)]


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def settle(page: Page) -> None:
    page.evaluate("""async () => { for (let y = 0; y < document.body.scrollHeight; y += 700) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 40)); } window.scrollTo(0, 0); }""")
    page.wait_for_timeout(400)


def walk_quiz(page: Page, scope: str) -> None:
    root = page.locator(scope)
    for _ in range(4):  # goal, budget, pay, rooms: single choice auto-advances
        root.locator(".q-o").first.click()
        page.wait_for_timeout(450)
    root.locator(".q-o").nth(0).click()
    root.locator(".q-o").nth(4).click()
    root.locator("[data-next]").click()
    page.wait_for_timeout(300)
    root.locator(".q-o").nth(1).click()
    page.wait_for_timeout(450)


def main(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    port: int = free_port()
    server = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"], cwd=ROOT,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    errors: list[str] = []
    try:
        time.sleep(1.2)
        base: str = f"http://127.0.0.1:{port}/"
        with sync_playwright() as p:
            browser = p.chromium.launch()
            for vp, w, h in VIEWPORTS:
                ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1)
                page = ctx.new_page()
                page.on("console", lambda m: errors.append(f"{vp}: {m.text}") if m.type == "error" else None)
                page.on("pageerror", lambda e: errors.append(f"{vp}: {e}"))
                for name, path in PAGES:
                    page.goto(base + path, wait_until="networkidle")
                    settle(page)
                    page.screenshot(path=str(out / f"{name}_{vp}.png"), full_page=True)
                    page.screenshot(path=str(out / f"{name}_{vp}_fold.png"))
                    sw = page.evaluate("document.documentElement.scrollWidth")
                    if sw > w:
                        errors.append(f"{vp} {name}: horizontal overflow {sw}px")
                # Quiz: inline on desktop, dialog on phone
                page.goto(base + "index.html", wait_until="networkidle")
                page.evaluate("localStorage.clear()")
                page.reload(wait_until="networkidle")
                if vp == "desk":
                    page.locator("#quiz").scroll_into_view_if_needed()
                    page.wait_for_timeout(300)
                    page.locator("#quiz").screenshot(path=str(out / "quiz_step1_desk.png"))
                    walk_quiz(page, "#quiz .quiz")
                    page.locator("#quiz").screenshot(path=str(out / "quiz_form_desk.png"))
                    form = page.locator("#quiz .q-form")
                    form.locator("[name=name]").fill("Анна")
                    form.locator("[name=phone]").fill("+7 900 123-45-67")
                    form.locator("button[type=submit]").click()
                    page.wait_for_timeout(400)
                    page.locator("#quiz").screenshot(path=str(out / "quiz_done_desk.png"))
                else:
                    page.locator(".dock [data-quiz]").click()
                    page.wait_for_timeout(400)
                    page.screenshot(path=str(out / "quiz_dialog_mob.png"))
                    walk_quiz(page, "#quiz-dialog .quiz")
                    page.screenshot(path=str(out / "quiz_dialog_form_mob.png"))
                    page.keyboard.press("Escape")
                    # Lead form
                    page.goto(base + "obekt-2-1-v-alim-palace-50-m-do-morya-ayash.html", wait_until="networkidle")
                    f = page.locator("#view-form")
                    f.locator("button[type=submit]").click()
                    f.screenshot(path=str(out / "form_error_mob.png"))
                    f.locator("[name=name]").fill("Анна")
                    f.locator("[name=phone]").fill("+7 900 123-45-67")
                    f.locator("button[type=submit]").click()
                    f.screenshot(path=str(out / "form_done_mob.png"))
                    href = f.locator("[data-wa-send]").get_attribute("href") or ""
                    if "wa.me/905315985770?text=" not in href:
                        errors.append("lead form: WhatsApp link not filled")
                ctx.close()
            browser.close()
    finally:
        server.terminate()
    print("\n".join(errors) if errors else "no console errors, no overflow")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "_shots")
