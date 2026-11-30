"""End-to-end tests of the generated site: what a visitor clicks must work at phone and desktop widths.

Run: python -m pytest _tools/test_site.py -q
Needs: pip install pytest playwright && python -m playwright install chromium
"""
from __future__ import annotations

import re
import socket
import subprocess
import sys
import time
from collections.abc import Iterator
from pathlib import Path
from urllib.parse import unquote

import pytest
from playwright.sync_api import Browser, BrowserContext, Page, sync_playwright

ROOT: Path = Path(__file__).resolve().parent.parent
# Russian pages at the root, Turkish ones in tr/
PAGES: list[str] = sorted(p.relative_to(ROOT).as_posix() for p in [*ROOT.glob("*.html"), *ROOT.glob("tr/*.html")])
TR_PAGES: list[str] = [p for p in PAGES if p.startswith("tr/")]
CHEAP_OBJECT: str = "obekt-1-1-v-tomyuke-za-38-000-tomyuk.html"
TR_CHEAP_OBJECT: str = "tr/ilan-tomuk-te-38-000-ya-1-1-tomuk.html"
CYRILLIC = re.compile(r"[А-Яа-яЁё]")
PHONE_VP: dict = {"viewport": {"width": 390, "height": 844}, "is_mobile": True, "has_touch": True, "device_scale_factor": 2}
DESK_VP: dict = {"viewport": {"width": 1440, "height": 900}}


@pytest.fixture(scope="session")
def base() -> Iterator[str]:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port: int = s.getsockname()[1]
    server = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"], cwd=ROOT,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    yield f"http://127.0.0.1:{port}/"
    server.terminate()


@pytest.fixture(scope="session")
def browser() -> Iterator[Browser]:
    with sync_playwright() as p:
        b: Browser = p.chromium.launch()
        yield b
        b.close()


def open_page(browser: Browser, base: str, path: str, vp: dict) -> tuple[BrowserContext, Page, list[str]]:
    ctx: BrowserContext = browser.new_context(**vp)
    page: Page = ctx.new_page()
    errors: list[str] = []
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(base + path, wait_until="networkidle")
    return ctx, page, errors


@pytest.fixture()
def phone(browser: Browser, base: str) -> Iterator[Page]:
    ctx: BrowserContext = browser.new_context(**PHONE_VP)
    yield ctx.new_page()
    ctx.close()


@pytest.fixture()
def desk(browser: Browser, base: str) -> Iterator[Page]:
    ctx: BrowserContext = browser.new_context(**DESK_VP)
    yield ctx.new_page()
    ctx.close()


# ---------------------------------------------------------------- static checks
@pytest.mark.parametrize("name", PAGES)
def test_local_links_and_assets_exist(name: str) -> None:
    html: str = (ROOT / name).read_text(encoding="utf-8")
    missing: list[str] = []
    for ref in re.findall(r'(?:href|src)="([^"#?]+)', html):
        if re.match(r"^(https?:|mailto:|tel:|data:)", ref):
            continue
        if not ((ROOT / name).parent / unquote(ref)).exists():
            missing.append(ref)
    assert not missing, f"{name}: broken local references {missing}"


@pytest.mark.parametrize("name", PAGES)
def test_every_page_has_a_phone_link_and_one_h1(name: str) -> None:
    html: str = (ROOT / name).read_text(encoding="utf-8")
    assert 'href="tel:' in html, f"{name}: no tap-to-call link"
    assert html.count("<h1") == 1, f"{name}: expected exactly one h1"


# ---------------------------------------------------------------- render checks
@pytest.mark.parametrize("width", [360, 390, 768, 1440])
@pytest.mark.parametrize("name", ["index.html", "catalog.html", CHEAP_OBJECT, "politika.html", "404.html",
                                  "tr/index.html", "tr/catalog.html", TR_CHEAP_OBJECT])
def test_no_errors_no_horizontal_scroll(browser: Browser, base: str, name: str, width: int) -> None:
    ctx, page, errors = open_page(browser, base, name, {"viewport": {"width": width, "height": 800}})
    scroll_width: int = page.evaluate("document.documentElement.scrollWidth")
    ctx.close()
    assert not errors, f"console errors: {errors}"
    assert scroll_width <= width, f"horizontal scroll: {scroll_width}px at {width}px"


@pytest.mark.parametrize("name", ["index.html", "catalog.html", CHEAP_OBJECT, "tr/index.html", "tr/catalog.html", TR_CHEAP_OBJECT])
def test_large_text_does_not_break_layout(browser: Browser, base: str, name: str) -> None:
    ctx, page, _ = open_page(browser, base, name, {"viewport": {"width": 360, "height": 740}, "is_mobile": True})
    page.evaluate("document.documentElement.style.fontSize = '125%'")
    page.wait_for_timeout(200)
    scroll_width: int = page.evaluate("document.documentElement.scrollWidth")
    ctx.close()
    assert scroll_width <= 360, f"125% text causes horizontal scroll: {scroll_width}px"


TAP_TARGETS_JS = """() => {
  const out = [];
  const els = document.querySelectorAll('a[href], button, input:not([type=hidden]), select, summary, [role=button]');
  for (const el of els) {
    if (el.closest('[hidden], dialog:not([open]), .form__done, .sr-only')) continue;
    if (el.matches('input[type=radio], input[type=checkbox]') && el.closest('label')) continue;  // the label is the target
    if (el.closest('p, li, dd, figcaption, .form__fine, .crumbs, .foot__legal')) continue;  // inline text links and photo credits
    if (el.closest('.lot__title')) continue;  // stretched link: the whole card is the target
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    if (!r.width || !r.height || cs.visibility === 'hidden' || cs.display === 'none') continue;
    if (Math.min(r.width, r.height) < 44) out.push(`${el.tagName.toLowerCase()}.${el.className} "${(el.textContent || el.getAttribute('aria-label') || '').trim().slice(0, 30)}" ${Math.round(r.width)}x${Math.round(r.height)}`);
  }
  return out;
}"""


@pytest.mark.parametrize("name", ["index.html", "catalog.html", CHEAP_OBJECT, "tr/index.html", TR_CHEAP_OBJECT])
def test_tap_targets_are_at_least_44px_on_phone(phone: Page, base: str, name: str) -> None:
    phone.goto(base + name, wait_until="networkidle")
    small: list[str] = phone.evaluate(TAP_TARGETS_JS)
    assert not small, "tap targets under 44px:\n" + "\n".join(small)


@pytest.mark.parametrize("name", ["index.html", "catalog.html", CHEAP_OBJECT])
def test_heading_levels_do_not_skip(desk: Page, base: str, name: str) -> None:
    desk.goto(base + name, wait_until="networkidle")
    levels: list[int] = desk.evaluate("() => [...document.querySelectorAll('h1,h2,h3,h4')].filter(h => !h.closest('dialog')).map(h => +h.tagName[1])")
    jumps: list[tuple[int, int]] = [(a, b) for a, b in zip(levels, levels[1:]) if b > a + 1]
    assert not jumps, f"heading level jumps {jumps}"


def test_images_load_and_have_alt(desk: Page, base: str) -> None:
    for name in ["index.html", CHEAP_OBJECT]:
        desk.goto(base + name, wait_until="networkidle")
        desk.evaluate("async () => { for (let y = 0; y < document.body.scrollHeight; y += 600) { scrollTo(0, y); await new Promise(r => setTimeout(r, 30)); } }")
        desk.wait_for_load_state("networkidle")
        broken: list[str] = desk.evaluate("() => [...document.images].filter(i => i.complete && i.naturalWidth === 0).map(i => i.src)")
        no_alt: list[str] = desk.evaluate("() => [...document.images].filter(i => !i.hasAttribute('alt')).map(i => i.src)")
        assert not broken, f"{name}: broken images {broken}"
        assert not no_alt, f"{name}: images without alt {no_alt}"


# ---------------------------------------------------------------- catalog
def visible_prices(page: Page) -> list[int]:
    return page.evaluate("() => [...document.querySelectorAll('#results .lot')].filter(c => !c.hidden).map(c => +c.dataset.price)")


def test_catalog_budget_from_url(desk: Page, base: str) -> None:
    desk.goto(base + "catalog.html?max=60000", wait_until="networkidle")
    prices: list[int] = visible_prices(desk)
    assert prices and all(p <= 60000 for p in prices)
    assert desk.locator("[data-found]").first.inner_text() == str(len(prices))


def test_catalog_district_from_url_and_reset(desk: Page, base: str) -> None:
    desk.goto(base + "catalog.html?d=tomuk", wait_until="networkidle")
    districts: list[str] = desk.evaluate("() => [...document.querySelectorAll('#results .lot')].filter(c => !c.hidden).map(c => c.dataset.district)")
    assert districts and set(districts) == {"tomuk"}
    desk.locator('[data-district="all"]').first.click()
    assert len(visible_prices(desk)) == len(desk.locator("#results .lot").all())


def test_catalog_empty_state_offers_a_way_out(desk: Page, base: str) -> None:
    desk.goto(base + "catalog.html?max=10000", wait_until="networkidle")
    assert visible_prices(desk) == []
    empty = desk.locator("#empty")
    assert empty.is_visible()
    assert empty.locator("a, button").count() >= 1, "empty state needs an action"


def test_catalog_filters_open_and_close_on_phone(phone: Page, base: str) -> None:
    phone.goto(base + "catalog.html", wait_until="networkidle")
    phone.locator("[data-open-filters]").click()
    assert phone.locator("#filters").is_visible()
    phone.keyboard.press("Escape")
    assert phone.locator("[data-open-filters]").get_attribute("aria-expanded") == "false"


# ---------------------------------------------------------------- languages
@pytest.mark.parametrize("vp", [DESK_VP, PHONE_VP])
def test_language_switch_opens_the_same_page_in_turkish_and_back(browser: Browser, base: str, vp: dict) -> None:
    ctx, page, errors = open_page(browser, base, CHEAP_OBJECT, vp)
    assert page.locator("[data-cur]").count() == 0, "the currency switch is gone"
    page.locator('.header .seg--lang a[hreflang="tr"]').click()
    page.wait_for_load_state("networkidle")
    assert page.url.endswith(TR_CHEAP_OBJECT), page.url
    assert page.evaluate("document.documentElement.lang") == "tr"
    assert "1004" in page.locator(".crumbs").inner_text(), "the switch keeps the same listing"
    assert page.locator('.seg--lang a[aria-current="true"]').inner_text() == "TR"
    page.locator('.header .seg--lang a[hreflang="ru"]').click()
    page.wait_for_load_state("networkidle")
    assert page.url.endswith("/" + CHEAP_OBJECT), page.url
    ctx.close()
    assert not errors, errors


@pytest.mark.parametrize("name", TR_PAGES)
def test_turkish_pages_have_no_russian_text(name: str) -> None:
    html: str = (ROOT / name).read_text(encoding="utf-8")
    assert '<html lang="tr">' in html
    # The only Russian word allowed is the name of the language in the switch
    html = html.replace('aria-label="Русский" title="Русский"', "")
    leftovers: list[str] = sorted(set(re.findall(r"[^\s<>\"]*[А-Яа-яЁё][^\s<>\"]*", html)))
    assert not leftovers, f"{name}: {leftovers[:10]}"


def test_turkish_data_and_scripts_speak_turkish(desk: Page, base: str) -> None:
    desk.goto(base + "tr/index.html", wait_until="networkidle")
    lots: list[dict] = desk.evaluate("() => window.EXEN.lots")
    assert all(not CYRILLIC.search(l["t"] + l["dn"]) for l in lots)
    assert all(l["href"].startswith("ilan-") for l in lots)
    quiz = desk.locator("#quiz .quiz")
    assert "Soru 1 / 5" in quiz.locator(".q-n").inner_text()
    assert not CYRILLIC.search(quiz.inner_text())
    calc = desk.locator("#calc-form")
    calc.locator('[data-lot="own"]').click()
    calc.locator("[name=price]").fill("100000")
    assert calc.locator('[data-out="total"]').inner_text().replace("\xa0", " ") == "105.000–106.000 €"
    href: str = unquote(calc.locator("[data-calc-send]").get_attribute("href") or "")
    assert "Merhaba" in href and not CYRILLIC.search(href)


# ---------------------------------------------------------------- purchase cost
def digits(text: str) -> list[int]:
    return [int(x) for x in re.findall(r"\d+", re.sub(r"(?<=\d)[\s\u00a0\u202f](?=\d)", "", text))]


def test_installment_calculator(desk: Page, base: str) -> None:
    desk.goto(base + "index.html", wait_until="networkidle")
    calc = desk.locator("#calc-form")
    calc.locator('[data-lot="own"]').click()
    calc.locator("[name=price]").fill("100000")
    assert digits(calc.locator('[data-out="tapu"]').inner_text()) == [4000]
    assert digits(calc.locator('[data-out="total"]').inner_text()) == [105000, 106000]
    assert not calc.locator(".plan").is_visible(), "cash mode shows no instalment plan"
    calc.locator('[data-mode="inst"]').click()
    assert calc.locator(".plan").is_visible()
    assert digits(calc.locator('[data-out="down"]').inner_text()) == [30000]
    assert digits(calc.locator('[data-out="rest"]').inner_text()) == [70000]
    assert calc.locator(".calc__monthly, [data-out=monthly]").count() == 0, "no big monthly payment"
    href: str = re.sub(r"\s", " ", unquote(calc.locator("[data-calc-send]").get_attribute("href") or ""))
    assert "wa.me/905315985770" in href
    assert "100 000" in href and "в рассрочку" in href and "105 000–106 000" in href


def test_cost_block_ready_house_is_cash_only_in_euro(desk: Page, base: str) -> None:
    desk.goto(base + "index.html", wait_until="networkidle")
    calc = desk.locator("#calc-form")
    ready = calc.locator('[data-lot][data-st="ready"]').first
    ready.click()
    assert not calc.locator(".costcalc__mode").is_visible(), "a finished house is bought outright"
    price: int = int(ready.get_attribute("data-lot-eur") or 0)
    total: str = calc.locator('[data-out="total"]').inner_text()
    assert total.endswith("€"), total
    assert digits(total) == [round(price * 1.05), round(price * 1.06)]


# ---------------------------------------------------------------- object page
def test_gallery_arrows_keyboard_and_counter(desk: Page, base: str) -> None:
    desk.goto(base + CHEAP_OBJECT, wait_until="networkidle")
    count = desk.locator("#gallery-count")
    total: str = count.inner_text().split("/")[1].strip()
    desk.locator('[data-gal="1"]').click()
    assert count.inner_text().startswith("2")
    desk.locator('[data-gal="-1"]').click()
    desk.locator('[data-gal="-1"]').click()
    assert count.inner_text().startswith(total), "previous from the first photo should wrap to the last"


def test_viewing_form_opens_whatsapp_with_the_listing(phone: Page, base: str) -> None:
    phone.context.route("**/wa.me/**", lambda route: route.fulfill(body="whatsapp stub", content_type="text/plain"))
    phone.goto(base + CHEAP_OBJECT, wait_until="networkidle")
    form = phone.locator("#view-form")
    form.locator("[name=name]").fill("Ольга")
    form.locator('input[name=ch][value="Позвоните мне"]').check(force=True)
    with phone.context.expect_page() as popup:
        form.locator("button[type=submit]").click()
    opened: str = unquote(popup.value.url)
    assert "wa.me/905315985770" in opened, "the button must open WhatsApp"
    assert form.locator(".form__done").is_visible(), "after the tap the form says what happened"
    assert form.locator("[name=name]").is_visible(), "answers stay on screen"
    href: str = unquote(form.locator("[data-wa-send]").get_attribute("href") or "")
    assert "код 1004" in href and "Ольга" in href and "перезвоните" in href


def test_forms_do_not_ask_for_a_phone_number(desk: Page, base: str) -> None:
    for name in ["index.html", CHEAP_OBJECT]:
        desk.goto(base + name, wait_until="networkidle")
        assert desk.locator("form[data-lead] [name=phone]").count() == 0


def test_object_page_shows_price_and_contact_without_scrolling(phone: Page, base: str) -> None:
    phone.goto(base + CHEAP_OBJECT, wait_until="networkidle")
    in_view: bool = phone.evaluate("""() => {
      const price = document.querySelector('.obj-head__price strong');
      const r = price && price.getBoundingClientRect();
      return !!r && r.width > 0 && r.top >= 0 && r.bottom < innerHeight;
    }""")
    assert in_view, "price is not on the first screen of an object page"
    fab = phone.locator(".fab-wa")
    assert fab.is_visible(), "no one-tap WhatsApp on the phone"
    assert "WhatsApp" in (fab.get_attribute("aria-label") or ""), "the round button needs a name"
    assert "1004" in unquote(fab.get_attribute("href") or ""), "on an object page the message names the listing"


# ---------------------------------------------------------------- quiz
def answer_quiz(page: Page, scope: str) -> None:
    root = page.locator(scope)
    for _ in range(4):
        root.locator(".q-o").first.click()
        page.wait_for_timeout(350)
    root.locator(".q-o").nth(0).click()
    root.locator("[data-next]").click()
    page.wait_for_timeout(250)


def test_quiz_shows_prices_without_asking_for_contacts(desk: Page, base: str) -> None:
    desk.goto(base + "index.html", wait_until="networkidle")
    desk.evaluate("localStorage.clear()")
    desk.reload(wait_until="networkidle")
    answer_quiz(desk, "#quiz .quiz")
    quiz = desk.locator("#quiz .quiz")
    assert quiz.locator("input[name=phone]").count() == 0
    cards = quiz.locator(".q-card")
    n: int = cards.count()
    assert n >= 3
    assert all("€" in cards.nth(i).inner_text() for i in range(n)), "every pick shows its price"
    assert str(n) in quiz.locator(".q-q").inner_text(), "the headline count matches the cards"
    href: str = unquote(quiz.locator("[data-sent]").get_attribute("href") or "")
    assert "Подошли объекты" in href and "wa.me/905315985770" in href


def test_quiz_instalment_answers_get_houses_under_construction(desk: Page, base: str) -> None:
    desk.goto(base + "index.html", wait_until="networkidle")
    desk.evaluate("""localStorage.setItem('exen-quiz-v3', JSON.stringify({i: 5, a: {goal: 'live', budget: '50000-80000', pay: 'inst', rooms: '1', want: []}}))""")
    desk.reload(wait_until="networkidle")
    codes: list[str] = desk.evaluate("() => [...document.querySelectorAll('#quiz .q-card')].map(a => a.getAttribute('href'))")
    lots: dict = desk.evaluate("() => Object.fromEntries(window.EXEN.lots.map(l => [l.href, l.st]))")
    assert lots[codes[0]] == "build", "the first pick for instalments should be a house under construction"


def test_quiz_progress_survives_reload(phone: Page, base: str) -> None:
    phone.goto(base + "catalog.html", wait_until="networkidle")
    phone.evaluate("localStorage.clear()")
    phone.reload(wait_until="networkidle")
    phone.locator(".insert [data-quiz]").click()
    dlg = phone.locator("#quiz-dialog")
    for _ in range(2):
        dlg.locator(".q-o").first.click()
        phone.wait_for_timeout(350)
    phone.keyboard.press("Escape")
    assert not dlg.is_visible(), "Esc should close the quiz"
    phone.wait_for_timeout(300)  # closing also steps back in history
    phone.reload(wait_until="networkidle")
    phone.locator(".insert [data-quiz]").click()
    assert "3" in dlg.locator(".q-n").inner_text(), "quiz should resume at question 3"


def test_quiz_back_button_keeps_answers(desk: Page, base: str) -> None:
    desk.goto(base + "index.html", wait_until="networkidle")
    desk.evaluate("localStorage.clear()")
    desk.reload(wait_until="networkidle")
    root = desk.locator("#quiz .quiz")
    root.locator(".q-o").nth(2).click()
    desk.wait_for_timeout(350)
    root.locator("[data-back]").click()
    assert root.locator('.q-o[aria-checked="true"]').get_attribute("data-v") == "rent"


def test_quiz_dialog_close_button_is_labelled(phone: Page, base: str) -> None:
    phone.goto(base + CHEAP_OBJECT, wait_until="networkidle")
    phone.locator(".panel__quiz").click()
    close = phone.locator("#quiz-dialog [data-quiz-close]").first
    label: str = (close.get_attribute("aria-label") or close.inner_text()).strip()
    assert label, "the close button needs a label"
    close.click()
    assert not phone.locator("#quiz-dialog").is_visible()


def test_phone_back_button_closes_the_quiz(phone: Page, base: str) -> None:
    phone.goto(base + "catalog.html", wait_until="networkidle")
    phone.locator(".insert [data-quiz]").click()
    assert phone.locator("#quiz-dialog").is_visible()
    phone.go_back()
    phone.wait_for_timeout(300)
    assert not phone.locator("#quiz-dialog").is_visible()
    assert phone.url.endswith("catalog.html"), "Back should close the quiz, not leave the page"


def test_catalog_filters_survive_reload(desk: Page, base: str) -> None:
    desk.goto(base + "catalog.html", wait_until="networkidle")
    desk.locator('.districts [data-district="tece"]').click()
    desk.locator("#filters [name=max]").select_option("80000")
    desk.reload(wait_until="networkidle")
    districts: list[str] = desk.evaluate("() => [...document.querySelectorAll('#results .lot')].filter(c => !c.hidden).map(c => c.dataset.district)")
    assert districts and set(districts) == {"tece"}
    assert all(p <= 80000 for p in visible_prices(desk))


def test_photo_opens_full_screen_and_closes_with_escape(desk: Page, base: str) -> None:
    desk.goto(base + CHEAP_OBJECT, wait_until="networkidle")
    desk.locator("#gallery-main").click()
    fig = desk.locator(".gallery__main")
    assert "is-full" in (fig.get_attribute("class") or "")
    desk.keyboard.press("Escape")
    assert "is-full" not in (fig.get_attribute("class") or "")


def test_menu_closes_with_escape(phone: Page, base: str) -> None:
    phone.goto(base + "catalog.html", wait_until="networkidle")
    phone.locator("[data-menu]").click()
    assert phone.locator("#site-nav").is_visible()
    phone.keyboard.press("Escape")
    assert not phone.locator("#site-nav").is_visible()


@pytest.mark.parametrize("name", PAGES)
def test_no_placeholders_anywhere(name: str) -> None:
    html: str = (ROOT / name).read_text(encoding="utf-8")
    assert 'class="ph"' not in html and "[" not in re.sub(r"<script.*?</script>|<[^>]+>", "", html, flags=re.S), f"{name}: a placeholder is visible"


def test_quiz_cash_and_ready_house_gets_only_finished_houses(desk: Page, base: str) -> None:
    desk.goto(base + "index.html", wait_until="networkidle")
    desk.evaluate("""localStorage.setItem('exen-quiz-v3', JSON.stringify({i: 5, a: {goal: 'live', budget: '0-50000', pay: 'cash', rooms: '1', want: ['ready']}}))""")
    desk.reload(wait_until="networkidle")
    hrefs: list[str] = desk.evaluate("() => [...document.querySelectorAll('#quiz .q-card')].map(a => a.getAttribute('href'))")
    status: dict = desk.evaluate("() => Object.fromEntries(window.EXEN.lots.map(l => [l.href, l.st]))")
    assert status[hrefs[0]] == "ready" and status[hrefs[1]] == "ready"


def test_catalog_back_from_object_keeps_district(desk: Page, base: str) -> None:
    desk.goto(base + "catalog.html?d=tece", wait_until="networkidle")
    desk.locator("#filters [name=max]").select_option("80000")
    expected: int = len(visible_prices(desk))
    desk.locator("#results .lot:not([hidden]) .lot__title a").first.click()
    desk.wait_for_load_state("networkidle")
    desk.go_back(wait_until="networkidle")
    assert len(visible_prices(desk)) == expected


# ---------------------------------------------------------------- v3 hero
@pytest.mark.parametrize("size", [(390, 844), (360, 740)])
def test_hero_actions_are_on_screen_and_clear_of_the_whatsapp_button(browser: Browser, base: str, size: tuple[int, int]) -> None:
    w, h = size
    ctx, page, _ = open_page(browser, base, "index.html", {"viewport": {"width": w, "height": h}, "is_mobile": True, "has_touch": True})
    hidden: list[str] = page.evaluate("""() => {
      const fab = document.querySelector('.fab-wa').getBoundingClientRect();
      return [...document.querySelectorAll('.hero__actions .btn')]
        .filter(b => { const r = b.getBoundingClientRect(); return r.top < 0 || r.bottom > innerHeight || (r.bottom > fab.top && r.right > fab.left); })
        .map(b => b.textContent.trim());
    }""")
    assert page.locator(".dock, .mbar").count() == 0, "the bottom bars are replaced by the round button"
    ctx.close()
    assert not hidden, f"hero buttons off screen or under the WhatsApp button: {hidden}"


def test_hero_numbers_come_from_the_catalog(desk: Page, base: str) -> None:
    desk.goto(base + "index.html", wait_until="networkidle")
    sub: str = desk.locator(".hero__sub").inner_text().replace("\xa0", " ")
    lots: list[dict] = desk.evaluate("() => window.EXEN.lots")
    assert f"{len(lots)} квартир" in sub
    assert f"{min(l['eur'] for l in lots):,}".replace(",", " ") in sub
    assert f"от {min(l['sea'] for l in lots)} м до моря" in sub
    assert desk.locator("#home-search, .presets, .assure").count() == 0
    desk.locator(".hero [data-quiz]").click()
    assert desk.locator("#quiz-dialog").is_visible(), "the hero button opens the quiz in a dialog on desktop too"


# ---------------------------------------------------------------- v3 quiz
def test_quiz_live_counter_follows_hard_conditions(desk: Page, base: str) -> None:
    desk.goto(base + "index.html", wait_until="networkidle")
    desk.evaluate("localStorage.clear()")
    desk.reload(wait_until="networkidle")
    quiz = desk.locator("#quiz .quiz")
    lots: list[dict] = desk.evaluate("() => window.EXEN.lots")
    assert f"{len(lots)} из {len(lots)}" in quiz.locator(".q-count").inner_text()
    quiz.locator('.q-o[data-v="vnzh"]').click()
    expected: int = sum(1 for l in lots if l["usd"] >= 200000)
    assert f"{expected} из {len(lots)}" in quiz.locator(".q-count").inner_text()
    desk.wait_for_timeout(350)
    quiz.locator('.q-o[data-v="0-50000"]').click()
    assert "Точных совпадений нет" in quiz.locator(".q-count").inner_text()
    desk.wait_for_timeout(350)
    assert "Вопрос 3" in quiz.locator(".q-n").inner_text(), "zero matches must not block the next question"


def test_quiz_offers_to_resume_or_restart(desk: Page, base: str) -> None:
    desk.goto(base + "index.html", wait_until="networkidle")
    desk.evaluate("""localStorage.setItem('exen-quiz-v3', JSON.stringify({i: 2, a: {goal: 'live', budget: '0-50000'}}))""")
    desk.reload(wait_until="networkidle")
    quiz = desk.locator("#quiz .quiz")
    assert "вопросе 3" in quiz.locator(".q-resume").inner_text()
    quiz.locator("[data-restart]").click()
    assert "Вопрос 1" in quiz.locator(".q-n").inner_text()
    assert quiz.locator(".q-resume").count() == 0


def test_quiz_timing_is_optional_on_the_send_step(desk: Page, base: str) -> None:
    desk.goto(base + "index.html", wait_until="networkidle")
    desk.evaluate("""localStorage.setItem('exen-quiz-v3', JSON.stringify({i: 5, a: {goal: 'live', budget: '50000-80000', pay: 'cash', rooms: '1', want: []}}))""")
    desk.reload(wait_until="networkidle")
    quiz = desk.locator("#quiz .quiz")
    assert "Когда хотите купить" not in unquote(quiz.locator("[data-sent]").get_attribute("href") or "")
    quiz.locator('[data-when="month"]').click()
    assert "Когда хотите купить: В ближайший месяц" in unquote(quiz.locator("[data-sent]").get_attribute("href") or "")


# ---------------------------------------------------------------- v3 home order
def test_home_blocks_in_v3_order(desk: Page, base: str) -> None:
    desk.goto(base + "index.html", wait_until="networkidle")
    order: list[str] = desk.evaluate("() => [...document.querySelectorAll('main > section')].map(s => s.id || s.className.split(' ')[0])")
    assert order == ["hero", "section", "team", "quiz", "calc", "visit", "steps", "faq", "lead"], order
    assert desk.locator("#coast, #services").count() == 0
    assert desk.locator('.nav a:has-text("Районы")').get_attribute("href") == "catalog.html#districts"


def test_showcase_district_and_budget_tabs(desk: Page, base: str) -> None:
    desk.goto(base + "index.html", wait_until="networkidle")
    tab = desk.locator('[data-tab^="d:"]').first
    district: str = (tab.get_attribute("data-tab") or "")[2:]
    tab.click()
    shown: list[str] = desk.evaluate("() => [...document.querySelectorAll('#showcase .lot')].filter(c => !c.hidden).map(c => c.dataset.district)")
    assert shown and set(shown) == {district}
    assert len(shown) == min(6, int(tab.locator(".chip__n").inner_text()))
    desk.locator('[data-tab="vnzh"]').click()
    usd: list[int] = desk.evaluate("() => [...document.querySelectorAll('#showcase .lot')].filter(c => !c.hidden).map(c => +c.dataset.usd)")
    assert usd and all(u >= 200000 for u in usd)


def test_text_font_draws_turkish_letters_with_their_marks() -> None:
    # The Fontsource latin-ext file of Golos built g-breve from the bare g, so "değil" read as "degil"
    ttlib = pytest.importorskip("fontTools.ttLib")
    for f in ("golos-text-latin-ext-wght-normal.woff2", "literata-latin-ext-opsz-normal.woff2"):
        font = ttlib.TTFont(ROOT / "fonts" / "files" / f)
        cmap: dict[int, str] = font.getBestCmap()
        for ch in "ğĞşŞİ":
            glyph = font["glyf"][cmap[ord(ch)]]
            assert not glyph.isComposite() or len(glyph.components) >= 2, f"{f}: {ch} has no diacritic"


@pytest.mark.parametrize("name", ["index.html", "tr/index.html"])
def test_hero_lists_the_social_channels_quietly(desk: Page, base: str, name: str) -> None:
    desk.goto(base + name, wait_until="networkidle")
    links = desk.locator(".hero__social a")
    hrefs: list[str] = [links.nth(i).get_attribute("href") or "" for i in range(links.count())]
    assert any("instagram.com" in h for h in hrefs) and any("youtube.com" in h for h in hrefs) and any("tiktok.com" in h for h in hrefs)
    assert all(links.nth(i).get_attribute("aria-label") for i in range(links.count())), "icon-only links need a name"
    # Below the two main buttons, not competing with them
    assert links.first.bounding_box()["y"] > desk.locator(".hero__actions").bounding_box()["y"]


def test_desktop_uses_the_width_of_a_large_screen(browser: Browser, base: str) -> None:
    ctx, page, _ = open_page(browser, base, "index.html", {"viewport": {"width": 1920, "height": 1080}})
    width: float = page.locator(".header .wrap").bounding_box()["width"]
    ctx.close()
    assert width >= 1560, f"content column is only {width}px on a 1920px screen"


@pytest.mark.parametrize("width", [390, 1024, 1100, 1200, 1280, 1440, 1920])
def test_language_switch_stays_in_place_when_the_language_changes(browser: Browser, base: str, width: int) -> None:
    boxes: list[dict] = []
    for name in ("catalog.html", "tr/catalog.html"):
        ctx, page, _ = open_page(browser, base, name, {"viewport": {"width": width, "height": 800}})
        boxes.append(page.locator(".header .seg--lang").bounding_box())
        overflow: float = page.evaluate("""() => {
          const row = document.querySelector('.header__row');
          const edge = row.getBoundingClientRect().right - parseFloat(getComputedStyle(row).paddingRight);
          return document.querySelector('.header__tools').getBoundingClientRect().right - edge;
        }""")
        ctx.close()
        assert overflow <= 0.5, f"{name}: header runs {overflow:.0f}px into the gutter at {width}px"
    assert abs(boxes[0]["x"] - boxes[1]["x"]) < 0.5 and abs(boxes[0]["y"] - boxes[1]["y"]) < 0.5, boxes



def test_whatsapp_button_is_phone_only_and_green(browser: Browser, base: str) -> None:
    ctx, page, _ = open_page(browser, base, "catalog.html", PHONE_VP)
    fab = page.locator(".fab-wa")
    box = fab.bounding_box()
    assert box and box["width"] == box["height"] == 56, box
    assert page.evaluate("getComputedStyle(document.querySelector('.fab-wa')).backgroundColor") == "rgb(32, 133, 71)"
    page.locator("[data-open-filters]").click()
    assert not fab.is_visible(), "the open filter sheet keeps the corner free"
    ctx.close()
    ctx, page, _ = open_page(browser, base, "catalog.html", DESK_VP)
    assert not page.locator(".fab-wa").is_visible()
    ctx.close()


@pytest.mark.parametrize("size", [(412, 791), (390, 700), (360, 640)])
def test_whole_hero_fits_the_phone_screen(browser: Browser, base: str, size: tuple[int, int]) -> None:
    w, h = size
    ctx, page, _ = open_page(browser, base, "index.html", {"viewport": {"width": w, "height": h}, "is_mobile": True, "has_touch": True})
    bottom: float = page.evaluate("document.querySelector('.hero__social').getBoundingClientRect().bottom")
    src: str = page.evaluate("document.querySelector('.hero__photo img').currentSrc")
    ctx.close()
    assert bottom <= h, f"social icons end at {bottom:.0f}px on a {h}px screen"
    assert "-m-" in src, "phones get the crop without most of the sky"
