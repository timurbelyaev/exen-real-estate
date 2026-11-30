"""Generate the EXEN v2 static site from the catalog data.

Merges the "Shoreline" concept (information architecture, cards, catalog, object page)
with the v1 look the agency liked (full-bleed coast photo, photo district cards, navy bands)
and the v1 selection quiz.

Run: python _tools/build.py   (writes the pages next to styles.css)
Listing texts and photos come from _tools/lots_content.json (see extract_content.py).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from urllib.parse import quote

ROOT: Path = Path(__file__).resolve().parent.parent
CONTENT: dict[str, dict] = json.loads((ROOT / "_tools" / "lots_content.json").read_text(encoding="utf-8"))

PHONE: str = "+90 531 598 57 70"
PHONE_HREF: str = "tel:+905315985770"
WA_NUM: str = "905315985770"
WA: str = f"https://wa.me/{WA_NUM}"
# Telegram chat for "write us" buttons and the "answer in Telegram" option. Empty: hidden everywhere.
TG: str = ""
# Telegram channel from the agency's previous site. Shown only as a channel link (footer, office card):
# it is not confirmed to be a chat the agency answers in, so it does not fill TG.
TG_CHANNEL: str = "https://t.me/kvartira_v_mersine"
NB: str = " "
USD_RATE_DATE: str = "29.09.2026"
# Agency facts, taken from exen-realty.vercel.app and exenrealestate.com; confirm with the agency before launch.
# Empty values are left out of the pages instead of showing a placeholder (see CHECKLIST.md).
AGENCY: dict[str, str] = {
    "address": "Дениз Мах., ул. Гази Паша, No:25, Мезитли",
    "address_tr": "Deniz Mah., Gazi Paşa Cad. No:25, Mezitli / Mersin",
    "maps": "https://www.google.com/maps/search/?api=1&query=" + quote("Deniz Mah. Gazi Paşa Cad. No:25 Mezitli Mersin"),
    "hours": "",     # e.g. "Пн–Сб, 10:00–19:00"
    "license": "3300618",  # Taşınmaz Ticareti Yetki Belgesi, T.C. Mersin Valiliği Ticaret İl Müdürlüğü, 18.11.2022
    "license_pdf": "docs/license.pdf",
    "since": "2022",  # year of the licence
    "email": "info@exengayrimenkul.com",
    "deals": "",     # closed deals
    "reviews": "",   # e.g. "4,9 из 5, 37 отзывов"
    "reviews_url": "",  # Google Maps card of the agency
    "office_photo": "",  # img/... of the office or its sign
    "fee": "",       # how the agency's services are paid
    "youtube": "https://www.youtube.com/@rashid.mersin.investor",
    "tiktok": "https://www.tiktok.com/@rashid.mersin.investor",
}
# People who lead a purchase. Empty fields are not shown. "wa" is a personal WhatsApp number (digits only);
# without it the button opens the agency's WhatsApp with a greeting to the person.
# A partner lawyer is listed only with a real name and their consent.
TEAM: list[dict] = [
    dict(name="Рашид Исмаилов", role="Сооснователь и директор", districts="", langs="", since="",
         photo="img/team/rashid.webp", wa="",
         certs=[("Сертификат MYK, уровень 5", "docs/rashid-cert.pdf")]),
    dict(name="Седа Демир", role="Сооснователь и директор", districts="", langs="", since="",
         photo="img/team/seda.webp", wa="",
         certs=[("Сертификат консультанта по недвижимости", "docs/seda-cert1.pdf"),
                ("Сертификат по строительным технологиям", "docs/seda-cert2.pdf")]),
]

# Coast order from Mersin centre westwards (schematic). Confirm with the agency.
DISTRICTS: list[tuple[str, str, str]] = [
    ("davultepe", "Давултепе", "Мезитли"),
    ("tece", "Тедже", "Мезитли"),
    ("tomuk", "Томюк", "Эрдемли"),
    ("limonlu", "Лимонлу", "Эрдемли"),
    ("ayash", "Аяш", "Эрдемли"),
]
DNAME: dict[str, str] = {k: n for k, n, _ in DISTRICTS}
DTOWN: dict[str, str] = {k: t for k, _, t in DISTRICTS}
DPHOTO: dict[str, str] = {"davultepe": "o12_0", "tece": "o1_0", "tomuk": "o11_0", "limonlu": "o7_0", "ayash": "o5_0"}

LOTS: list[dict] = [
    dict(code="1001", t="Дуплекс 4+1 с видом на море, 320 м²", d="tece", sea=150, eur=400000, usd=456120, rooms="4+1", beds=4, area=320, st="ready", pop=1),
    dict(code="1002", t="1+1 в Good Life, 30 м до моря", d="tece", sea=30, eur=74000, usd=84382, rooms="1+1", beds=1, area=43, st="build", pop=5),
    dict(code="1003", t="1+1 в Aquamarin с видом на море", d="tomuk", sea=350, eur=58000, usd=66137, rooms="1+1", beds=1, area=50, st="ready", pop=10),
    dict(code="1004", t="1+1 в Томюке за 38 000 €", d="tomuk", sea=350, eur=38000, usd=43331, rooms="1+1", beds=1, area=46, st="ready", pop=12),
    dict(code="1005", t="2+1 в Alim Palace, 50 м до моря", d="ayash", sea=50, eur=200000, usd=228060, rooms="2+1", beds=2, area=90, st="ready", pop=2),
    dict(code="1006", t="2+1 на последнем этаже, Vera Life", d="tece", sea=500, eur=72000, usd=82102, rooms="2+1", beds=2, area=60, st="ready", pop=6),
    dict(code="1007", t="1+1 в Royalp Lemas в рассрочку", d="limonlu", sea=200, eur=45000, usd=51314, rooms="1+1", beds=1, area=45, st="build", pop=11),
    dict(code="1008", t="2+1 в Ceylan Plaza, 70 м²", d="tece", sea=800, eur=69000, usd=78681, rooms="2+1", beds=2, area=70, st="ready", pop=7),
    dict(code="1009", t="Дуплекс 1+1 в Tece Prime", d="tece", sea=300, eur=64000, usd=72979, rooms="1+1", beds=1, area=None, st="ready", pop=9),
    dict(code="1010", t="1+1 в İmpera Starlit от застройщика", d="tece", sea=350, eur=65000, usd=74120, rooms="1+1", beds=1, area=51, st="build", pop=8),
    dict(code="1011", t="2+1 в Marina Plus, 100 м до моря", d="tomuk", sea=100, eur=120000, usd=136836, rooms="2+1", beds=2, area=74, st="build", pop=4),
    dict(code="1012", t="120 м² с огромной террасой в Armani Silenium", d="davultepe", sea=200, eur=190000, usd=216657, rooms="3+1", beds=3, area=120, st="ready", pop=3),
]
for _x in LOTS:
    _c = CONTENT[_x["code"]]
    _x["slug"] = _c["slug"]
    _x["href"] = f"obekt-{_c['slug']}.html"
    _x["photos"] = _c["photos"]
    _x["desc"] = _c["desc"]
    _x["features"] = _c["features"]
    _x["img"] = _c["photos"][0]["f"]
    _x["w"], _x["h"] = _c["photos"][0]["w"], _c["photos"][0]["h"]
LOTS.sort(key=lambda x: x["pop"])
BY_CODE: dict[str, dict] = {x["code"]: x for x in LOTS}
N_ALL: int = len(LOTS)
MIN_EUR: int = min(x["eur"] for x in LOTS)
MIN_SEA: int = min(x["sea"] for x in LOTS)
# District where the hero photo (v1/img/about.jpg) was taken. Unknown until the agency confirms: no caption while empty.
HERO_PHOTO_PLACE: str = ""

ICONS: dict[str, str] = {
    "phone": '<path d="M5 4h3l2 5-2.5 1.5a11 11 0 0 0 6 6L15 14l5 2v3a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
    "tg": '<path d="M21 4 3 11.4l6.4 2.3L12 20.5l3.2-4.3L19.6 19 21 4z"/><path d="M9.4 13.7 21 4"/>',
    "wa": '<path d="M4 20l1.3-3.9A8 8 0 1 1 8 19.1L4 20z"/><path d="M9.2 8.8c0 3.3 2.7 6 6 6l.9-1.6-2-.9-.9.8a3.6 3.6 0 0 1-2.3-2.3l.8-.9-.9-2-1.6.9z"/>',
    "chev": '<path d="M9.5 6l6 6-6 6"/>',
    "check": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    "shield": '<path d="M12 3l7 3v5c0 4.5-3 8.5-7 10-4-1.5-7-5.5-7-10V6l7-3z"/><path d="M9 12l2 2 4-4"/>',
    "bank": '<path d="M3 10h18M5 10v8M9.5 10v8M14.5 10v8M19 10v8M3 20h18M12 3.5l9 5H3l9-5z"/>',
    "doc": '<path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5M10 13h6M10 17h6"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "close": '<path d="M7 7l10 10M17 7L7 17"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "filter": '<path d="M4 6h16M7 12h10M10 18h4"/>',
    "video": '<path d="M4 7h11v10H4z"/><path d="M15 10.5l5-3v9l-5-3"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',
    "key": '<circle cx="8" cy="15" r="4"/><path d="M11 12l9-9M16 7l3 3"/>',
    "spark": '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M6 18l2.5-2.5M15.5 8.5 18 6"/>',
    "grid": '<path d="M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z"/>',
    "pin": '<path d="M12 21s-7-6.1-7-11.5a7 7 0 0 1 14 0C19 14.9 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
}


def icon(name: str, cls: str = "icon") -> str:
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'


def num(n: float) -> str:
    return f"{round(n):,}".replace(",", NB)


def eur(n: float) -> str:
    return f"{num(n)}{NB}€"


def sea_pos(m: int) -> str:
    # sqrt scale keeps 30-200 m readable next to 800 m
    return f"{math.sqrt(m / 800) * 100:.1f}%"


def plural(n: int, one: str, few: str, many: str) -> str:
    if n % 10 == 1 and n % 100 != 11:
        return one
    if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
        return few
    return many


def objects_word(n: int) -> str:
    return plural(n, "объект", "объекта", "объектов")


def flats_word(n: int) -> str:
    return plural(n, "квартира", "квартиры", "квартир")


def money_span(e: float, u: float, cls: str = "num", suffix: str = "") -> str:
    sfx = f' data-suffix="{suffix}"' if suffix else ""
    return f'<span class="{cls}" data-eur="{round(e)}" data-usd="{round(u)}"{sfx}>{eur(e)}{suffix}</span>'


def wa_link(text: str) -> str:
    return f"{WA}?text={quote(text)}"


def tg_btn(cls: str = "btn btn--tg", label: str = "Telegram", only_icon: bool = False) -> str:
    if not TG:
        return ""
    inner = icon("tg") if only_icon else f"{icon('tg')}{label}"
    aria = ' aria-label="Telegram"' if only_icon else ""
    return f'<a class="{cls}" href="{TG}"{aria}>{inner}</a>'


def to_sea(m: int) -> str:
    return (
        f'<span class="to-sea"><span class="to-sea__scale" style="--p:{sea_pos(m)}" aria-hidden="true"></span>'
        f'<span class="num">{m} м до моря</span></span>'
    )


def district_stats(k: str) -> tuple[int, int, int]:
    xs = [x for x in LOTS if x["d"] == k]
    return len(xs), min(x["eur"] for x in xs), min(x["sea"] for x in xs)


def card(x: dict, hidden: bool = False, lazy: bool = True) -> str:
    status: str = (
        '<span class="badge badge--ready">Дом сдан</span>' if x["st"] == "ready" else '<span class="badge badge--build">Строится</span>'
    )
    ppm: str = money_span(x["eur"] / x["area"], x["usd"] / x["area"], "lot__ppm num", "/м²") if x["area"] else ""
    area: str = f'<li class="num">{x["area"]} м²</li>' if x["area"] else ""
    plan: str = '<p class="lot__plan">Есть рассрочка</p>' if x["st"] == "build" else ""
    beds_word: str = plural(x["beds"], "спальня", "спальни", "спален")
    data = (
        f'data-district="{x["d"]}" data-status="{x["st"]}" data-beds="{x["beds"]}" data-price="{x["eur"]}" '
        f'data-usd="{x["usd"]}" data-sea="{x["sea"]}" data-pop="{x["pop"]}"'
        + (f' data-ppm="{round(x["eur"] / x["area"])}"' if x["area"] else "")
    )
    alt = f'{x["t"]}, {DNAME[x["d"]]}'
    loading = ' loading="lazy"' if lazy else ""
    return f"""
<article class="lot" {data}{' hidden' if hidden else ''}>
  <div class="lot__media">
    <img src="img/{x['img']}" width="{x['w']}" height="{x['h']}"{loading} decoding="async" alt="{alt}">
    <div class="lot__badges">{status}</div>
    <span class="lot__code num">Код {x['code']}</span>
  </div>
  <div class="lot__body">
    <p class="lot__price"><strong>{money_span(x['eur'], x['usd'])}</strong>{ppm}</p>
    <h3 class="lot__title"><a href="{x['href']}">{x['t']}</a></h3>
    <ul class="lot__facts">
      <li>{icon('pin', 'icon icon--sm')}{DNAME[x['d']]}</li>
      <li>{to_sea(x['sea'])}</li>
    </ul>
    <ul class="lot__facts">
      <li>{x['rooms']}, {x['beds']} {beds_word}</li>
      {area}
    </ul>
    {plan}
  </div>
</article>"""


# ---------------------------------------------------------------- shared chrome
def head(title: str, desc: str, path: str = "") -> str:
    return f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#FFFFFF">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="img/about-1280.jpg">
<meta property="og:locale" content="ru_RU">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="icon" href="favicon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="preload" href="fonts/files/literata-cyrillic-opsz-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/files/golos-text-cyrillic-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="fonts/fonts.css">
<link rel="stylesheet" href="styles.css">
</head>"""


def header(active: str) -> str:
    items = [
        ("catalog", "catalog.html", "Каталог"),
        ("coast", "index.html#coast", "Районы"),
        ("calc", "index.html#calc", "Стоимость"),
        ("steps", "index.html#steps", "Как купить"),
        ("faq", "index.html#faq", "Вопросы"),
        ("contacts", "#contacts", "Контакты"),
    ]
    links = "".join(
        f'<a href="{h}"{" aria-current=\"page\"" if k == active else ""}{" data-quiz" if k == "quiz" else ""}>{t}</a>'
        for k, h, t in items
    )
    return f"""
<a class="skip" href="#main">К содержанию</a>
<header class="header">
  <div class="wrap header__row">
    <a class="logo" href="index.html" aria-label="EXEN Real Estate, на главную"><img src="img/exen-d.png" width="1021" height="219" alt="EXEN"></a>
    <nav class="nav" id="site-nav" aria-label="Основное меню">{links}<a class="nav__wa" href="{WA}">{icon('wa')}WhatsApp</a></nav>
    <div class="header__tools">
      <div class="seg" role="group" aria-label="Валюта цен">
        <button type="button" data-cur="eur" aria-pressed="true" aria-label="Цены в евро" title="Цены в евро">€</button>
        <button type="button" data-cur="usd" aria-pressed="false" aria-label="Цены в долларах" title="Цены в долларах">$</button>
      </div>
      <a class="header__phone" href="{PHONE_HREF}">{icon('phone')}<span class="num">{PHONE}</span></a>
      <a class="iconbtn" href="{PHONE_HREF}" aria-label="Позвонить {PHONE}">{icon('phone')}</a>
      <button class="btn btn--ink header__cta" type="button" data-quiz>Подобрать квартиру</button>
      <button class="iconbtn" type="button" data-menu aria-expanded="false" aria-controls="site-nav" aria-label="Меню">{icon('menu')}</button>
    </div>
  </div>
</header>"""


def quiz_dialog() -> str:
    return """
<dialog class="qdlg" id="quiz-dialog" aria-label="Подбор квартиры">
  <div class="qdlg__box">
    <button class="iconbtn qdlg__close" type="button" data-quiz-close aria-label="Закрыть подбор">""" + icon("close") + """</button>
    <div class="quiz" data-quiz-root></div>
  </div>
</dialog>"""


def dock(active: str) -> str:
    def cls(k: str) -> str:
        return ' aria-current="page"' if k == active else ""
    return f"""
<nav class="dock" aria-label="Быстрые действия">
  <a href="catalog.html"{cls('catalog')}>{icon('grid')}<span>Каталог</span></a>
  <button type="button" data-quiz>{icon('spark')}<span>Подобрать</span></button>
  <a href="{WA}" class="dock__wa">{icon('wa')}<span>WhatsApp</span></a>
  <a href="{PHONE_HREF}">{icon('phone')}<span>Позвонить</span></a>
</nav>"""


def footer(with_dock: str | None = "home") -> str:
    dl = "".join(
        f'<li><a href="catalog.html?d={k}">{n}, {sum(1 for x in LOTS if x["d"] == k)}</a></li>' for k, n, _ in DISTRICTS
    )
    tg_li = f'<li><a href="{TG}">Telegram</a></li>' if TG else ""
    extra_li = "".join(
        f'<li><a href="{h}">{t}</a></li>'
        for h, t in ((AGENCY["email"] and f'mailto:{AGENCY["email"]}', AGENCY["email"]), (TG_CHANNEL, "Telegram-канал"),
                     (AGENCY["youtube"], "YouTube"), (AGENCY["tiktok"], "TikTok"))
        if h
    )
    address_li = f'<li><a href="{AGENCY["maps"]}">{AGENCY["address"]}, Мерсин</a></li>' if AGENCY["address"] else "<li>Мерсин, Турция</li>"
    office_li = address_li + (f'<li>{AGENCY["hours"]}</li>' if AGENCY["hours"] else "")
    return f"""
<footer class="footer">
  <div class="wrap footer__grid">
    <div>
      <img src="img/exen-w.png" width="1021" height="219" alt="EXEN Real Estate">
      <p class="footer__about">Агентство недвижимости в Мерсине: новостройки и готовые квартиры у моря.</p>
    </div>
    <div>
      <p class="footer__h">Районы</p>
      <ul>{dl}</ul>
    </div>
    <div>
      <p class="footer__h">Покупателю</p>
      <ul>
        <li><a href="catalog.html">Каталог, {N_ALL} {objects_word(N_ALL)}</a></li>
        <li><a href="index.html#quiz" data-quiz>Подобрать квартиру</a></li>
        <li><a href="index.html#calc">Сколько стоит покупка</a></li>
        <li><a href="index.html#steps">Как купить</a></li>
        <li><a href="index.html#faq">Вопросы и ответы</a></li>
      </ul>
    </div>
    <div id="contacts">
      <p class="footer__h">Контакты</p>
      <ul>
        <li><a href="{PHONE_HREF}" class="num">{PHONE}</a></li>
        <li><a href="{WA}">WhatsApp</a></li>
        {tg_li}
        {extra_li}
        {office_li}
      </ul>
    </div>
  </div>
  <div class="wrap footer__base">
    <span>© EXEN Real Estate, Mersin, Türkiye</span>
    <a href="politika.html">Политика конфиденциальности</a>
  </div>
</footer>
{dock(with_dock) if with_dock else ''}
{quiz_dialog()}
<script src="data.js" defer></script>
<script src="quiz.js" defer></script>
<script src="site.js" defer></script>
</body>
</html>"""


def opts(name: str, legend: str, values: list[str]) -> str:
    items = "".join(
        f'<label class="opt"><input type="radio" name="{name}" value="{v}"{" checked" if i == 0 else ""}><span>{v}</span></label>'
        for i, v in enumerate(values)
    )
    return f'<fieldset class="field"><legend>{legend}</legend><div class="optset">{items}</div></fieldset>'


def lead_form(kind: str, title: str, lot: dict | None = None) -> str:
    """Collects a few choices and opens WhatsApp with the message filled in.

    There is no backend: WhatsApp already carries the visitor's number, so the form does not ask for it.
    """
    lot_attr = f' data-lot="{lot["code"]}"' if lot else ""
    if kind == "view":
        first = opts("how", "Как смотреть", ["По видеосвязи", "Приеду в Мерсин"])
    else:
        first = opts("goal", "Для чего квартира", ["Жить", "Сдавать", "Для ВНЖ", "Пока не знаю"])
    channels = ["Сообщением", "Позвоните мне"] + (["В Telegram"] if TG else [])
    return f"""
      <form class="form" id="{kind}-form" data-lead="{kind}"{lot_attr} novalidate aria-label="{title}">
        {first}
        <label class="field"><span>Ваше имя <small>можно не указывать</small></span><input class="input" name="name" autocomplete="given-name"></label>
        {opts("ch", "Как вам ответить", channels)}
        <button class="btn btn--wa btn--block" type="submit">{icon('wa')}Отправить в WhatsApp</button>
        <p class="form__done" role="status" tabindex="-1">Открыли WhatsApp с готовым сообщением, осталось нажать «Отправить». Не открылся? <a data-wa-send href="{WA}" target="_blank" rel="noopener">Открыть ещё раз</a></p>
        <p class="form__fine">Нет WhatsApp? Позвоните: <a href="{PHONE_HREF}" class="num">{PHONE}</a>. <a href="politika.html">Конфиденциальность</a></p>
      </form>"""


# ---------------------------------------------------------------- team and office
def person_card(m: dict) -> str:
    first: str = m["name"].split()[0]
    wa: str = f'https://wa.me/{m["wa"]}' if m["wa"] else wa_link(f"Здравствуйте, {first}!")
    role: str = ", ".join(v for v in (m["role"], m["districts"]) if v)
    tags: str = "".join(f'<li class="badge badge--sea">{lang.strip()}</li>' for lang in m["langs"].split(",") if lang.strip())
    if m["since"]:
        tags += f'<li class="badge badge--ready">В Мерсине с {m["since"]}</li>'
    docs: str = "".join(f'<li><a href="{pdf}" target="_blank" rel="noopener">{icon("doc", "icon icon--sm")}{label}</a></li>' for label, pdf in m.get("certs", []))
    return f"""
        <article class="person">
          <img class="person__photo" src="{m['photo']}" width="640" height="800" loading="lazy" decoding="async" alt="{m['name']}">
          <div class="person__body">
            <h3>{m['name']}</h3>
            {f'<p class="person__role">{role}</p>' if role else ''}
            {f'<ul class="person__tags">{tags}</ul>' if tags else ''}
            {f'<ul class="person__docs">{docs}</ul>' if docs else ''}
            <a class="btn btn--wa btn--block person__wa" href="{wa}">{icon('wa')}Написать в WhatsApp</a>
          </div>
        </article>"""


def office_card() -> str:
    a = AGENCY
    stars: str = f'<a href="{a["reviews_url"]}">{a["reviews"]}</a>' if a["reviews"] and a["reviews_url"] else a["reviews"]
    rows: list[tuple[str, str]] = [
        ("Адрес", a["address"] and (f'<a href="{a["maps"]}">{a["address"]}, Мерсин</a>' if a["maps"] else f'{a["address"]}, Мерсин')),
        ("Часы работы", a["hours"]),
        ("Лицензия", a["license"] and (f'<a href="{a["license_pdf"]}" target="_blank" rel="noopener">Лицензия № {a["license"]}</a>' if a["license_pdf"] else f'Лицензия № {a["license"]}')),
        ("В Мерсине с", a["since"]),
        ("Закрытых сделок", a["deals"]),
        ("Отзывы Google", stars),
        ("Телефон и WhatsApp", f'<a href="{PHONE_HREF}" class="num">{PHONE}</a>'),
        ("Почта", a["email"] and f'<a href="mailto:{a["email"]}">{a["email"]}</a>'),
        ("Telegram", TG_CHANNEL and f'<a href="{TG_CHANNEL}">канал агентства</a>'),
    ]
    dl: str = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in rows if v)
    photo: str = f'<img class="office__photo" src="{a["office_photo"]}" alt="Офис EXEN в Мерсине" loading="lazy" decoding="async">' if a["office_photo"] else ""
    license_note: str = '<p class="office__note">Taşınmaz Ticareti Yetki Belgesi: разрешение на работу с недвижимостью, выдано Торговым управлением губернаторства Мерсина.</p>' if a["license"] else ""
    return f"""
      <div class="office">
        {photo}
        <div class="office__body">
          <h3>Офис EXEN в Мерсине</h3>
          <dl class="kv">{dl}</dl>
          {license_note}
        </div>
      </div>"""


def team_section() -> str:
    people: str = "".join(person_card(m) for m in TEAM)
    return f"""
  <section class="section" id="team" aria-labelledby="team-h">
    <div class="wrap">
      <div class="section__head"><div><h2 id="team-h">Кто будет вести вашу покупку</h2><p class="section__note">Один менеджер от первого сообщения до ключей. Пишите ему напрямую.</p></div></div>
      <div class="team">
        <div class="team__people">{people}
        </div>{office_card()}
      </div>
    </div>
  </section>"""


# ---------------------------------------------------------------- cost of the purchase
def cost_lots() -> list[tuple[dict, str]]:
    """3-4 example listings for the cost block: the cheapest, the most popular and houses under construction."""
    picks: list[tuple[dict, str]] = [(min(LOTS, key=lambda x: x["eur"]), "самая доступная"), (min(LOTS, key=lambda x: x["pop"]), "популярная")]
    building: list[dict] = sorted((x for x in LOTS if x["st"] == "build"), key=lambda x: x["pop"])
    for x in building:
        if len(picks) >= 4:
            break
        if all(x["code"] != y["code"] for y, _ in picks):
            picks.append((x, "строится, рассрочка"))
    return picks


def cost_section() -> str:
    picks = cost_lots()
    default: str = next((x["code"] for x, _ in picks if x["st"] == "build"), picks[0][0]["code"])
    chips: str = "".join(
        f'<button class="chip costcalc__lot" type="button" data-lot="{x["code"]}" data-lot-eur="{x["eur"]}" data-lot-usd="{x["usd"]}" data-st="{x["st"]}" '
        f'aria-pressed="{"true" if x["code"] == default else "false"}">'
        f'<span>{x["rooms"]}, {DNAME[x["d"]]} <small>{tag}</small></span>{money_span(x["eur"], x["usd"], "num costcalc__price")}</button>'
        for x, tag in picks
    )
    chips += '<button class="chip costcalc__lot" type="button" data-lot="own" aria-pressed="false"><span>Своя сумма</span></button>'
    return f"""
  <section class="section section--top costsec" id="calc" aria-labelledby="calc-h">
    <div class="wrap costcalc">
      <div class="costcalc__intro">
        <h2 id="calc-h">Сколько стоит покупка на самом деле</h2>
        <p class="section__note">Цена квартиры плюс налог и оформление. Без скрытых платежей.</p>
      </div>
      <div class="costcalc__card" id="calc-form">
        <div class="costcalc__lots" role="group" aria-label="Квартира для расчёта">{chips}</div>
        <label class="field costcalc__own" hidden><span>Стоимость квартиры, <span data-cur-sign>€</span></span>
          <input class="input num" name="price" type="number" inputmode="numeric" min="10000" step="1000" value="100000">
        </label>
        <div class="seg costcalc__mode" role="group" aria-label="Как платить">
          <button type="button" data-mode="cash" aria-pressed="true">Всей суммой</button>
          <button type="button" data-mode="inst" aria-pressed="false">В рассрочку</button>
        </div>
        <p class="costcalc__ready" hidden>Дом сдан: покупка всей суммой.</p>
        <dl class="receipt" aria-live="polite">
          <div><dt>Квартира</dt><dd class="num" data-out="price">—</dd></div>
          <div><dt>Налог на регистрацию права (tapu), 4%<small>часто делят с продавцом пополам</small></dt><dd class="num" data-out="tapu">—</dd></div>
          <div><dt>Нотариус, перевод, оценка, страховка, 1–2%</dt><dd class="num" data-out="fees">—</dd></div>
          <div class="receipt__total"><dt>Итого</dt><dd class="num" data-out="total">—</dd></div>
        </dl>
        <div class="plan" hidden>
          <p class="plan__h">Рассрочка от застройщика, пока дом строится</p>
          <div class="plan__bar" aria-hidden="true"><span></span><span></span></div>
          <p class="plan__nums">Сейчас 30%: <b class="num" data-out="down">—</b> · До сдачи: <b class="num" data-out="rest">—</b></p>
          <p class="plan__fine">Остаток частями до 36 месяцев. Точный график даёт застройщик, пришлём до брони.</p>
        </div>
        <a class="btn btn--wa btn--block" data-calc-send href="{WA}">{icon('wa')}Прислать расчёт в WhatsApp</a>
        <p class="costcalc__fine">Расчёт примерный, в валюте, выбранной вверху страницы. Подключение воды и света оплачивается по счёту.</p>
      </div>
    </div>
  </section>"""


# ---------------------------------------------------------------- index.html
def build_index() -> str:
    def cnt(pred) -> int:
        return sum(1 for x in LOTS if pred(x))

    cheapest: dict = min(LOTS, key=lambda x: x["eur"])
    hero_caption: str = f'<figcaption class="hero__cap">{HERO_PHOTO_PLACE}, фото агентства</figcaption>' if HERO_PHOTO_PLACE else ""

    # Shoreline with photo stations: west on the left (map orientation), Mersin centre on the right
    stations = ""
    for k, n, town in reversed(DISTRICTS):
        c, pmin, smin = district_stats(k)
        stations += f"""
      <a class="station" href="catalog.html?d={k}">
        <span class="station__sea num">от {smin} м до моря</span>
        <span class="station__dot" aria-hidden="true"></span>
        <span class="station__body">
          <span class="station__photo"><img src="img/{DPHOTO[k]}-800.jpg" width="800" height="600" loading="lazy" decoding="async" alt=""></span>
          <span class="station__name">{n}</span>
          <span class="station__meta">{town}, {c} {objects_word(c)}</span>
          <span class="station__price num">от {eur(pmin)}</span>
        </span>
      </a>"""
    stations += """
      <div class="station station--city" aria-hidden="true">
        <span class="station__sea coast__sea-label">Средиземное море</span>
        <span class="station__dot"></span>
        <span class="station__body"><span class="station__name">Мерсин, центр</span></span>
      </div>"""

    cards = "".join(card(x, hidden=i >= 6) for i, x in enumerate(LOTS))
    cost_html: str = cost_section()

    services = [
        ("Подбор под цель", "Жить, сдавать или ВНЖ (вид на жительство). Присылаем 3–5 вариантов с видео и расчётом расходов."),
        ("Показ по видео", "Вид из окна, подъезд, двор, дорога до моря. Вопросы задаёте по ходу."),
        ("Рассрочка", "Первый взнос от 15 000 €, срок до 36 месяцев. График считаем до брони."),
        ("Сделка под ключ", "Адвокат, договор на русском и турецком, tapu лично или по доверенности."),
    ]
    services_html = "".join(f"<div><dt>{t}</dt><dd>{d}</dd></div>" for t, d in services)

    steps = [
        ("Подбор", ["Удалённо", "1–2 дня"], "3–5 объектов с видео и расчётом расходов."),
        ("Показ", ["Удалённо или в Мерсине"], "По видеосвязи с объекта или вживую, несколько объектов за день."),
        ("Бронь и проверка", ["Удалённо"], "Задаток снимает объект с продажи. Адвокат проверяет собственника, долги и разрешение на стройку."),
        ("Договор и оплата", ["Удалённо"], "Договор на русском и турецком. Оплата переводом на счёт продавца или застройщика."),
        ("Оформление tapu", ["В Мерсине или по доверенности"], "Tapu, свидетельство о собственности, выдаёт кадастр. Можно по доверенности."),
        ("После покупки", ["Удалённо"], "Свет, вода, интернет, мебель, арендаторы и документы на ВНЖ."),
    ]
    steps_html = "".join(
        f"""<li class="step"><h3>{t}</h3><div class="step__where">{''.join(f'<span class="badge {"badge--sea" if "Удал" in w else "badge--build"}">{w}</span>' for w in ws)}</div><p>{p}</p></li>"""
        for t, ws, p in steps
    )

    faq = [
        ("Можно купить, не прилетая в Турцию?", ["Да. Показ по видео, бронь и договор удалённо, tapu по доверенности: её делают у нотариуса с апостилем или в консульстве Турции. Лично нужно только подать на ВНЖ."]),
        ("Дают ли ВНЖ за покупку квартиры?", ["Право подать на ВНЖ даёт квартира от 200 000 $ по официальной оценке. Решает миграционная служба. Часть кварталов закрыта для иностранцев, адрес проверяем до брони."]),
        ("Как перевести деньги из России?", ["Способы зависят от банка и суммы и часто меняются. До брони расскажем, как платят наши клиенты сейчас. Деньги всегда идут на счёт продавца или застройщика."]),
        ("Что если застройщик не достроит дом?", ["До брони проверяем разрешение на стройку и права на землю. В договор вносим срок сдачи и штраф за задержку. Покажем сданные дома застройщика."]),
    ]
    if AGENCY["fee"]:
        faq.append(("Сколько стоят ваши услуги?", [AGENCY["fee"]]))
    faq_cols = ["", ""]
    for i, (q, ps) in enumerate(faq):
        body = "".join(f"<p>{p}</p>" for p in ps)
        faq_cols[i % 2] += f'<details><summary>{q}{icon("plus")}</summary>{body}</details>'

    lead_direct = f"""
          {tg_btn()}
          <a class="btn btn--ghost-night" href="{PHONE_HREF}">{icon('phone')}Позвонить</a>"""

    return f"""{head('EXEN Real Estate: квартиры у моря в Мерсине', f'Новостройки с рассрочкой и готовые квартиры в Тедже, Томюке, Аяше, Лимонлу и Давултепе. {N_ALL} объектов от {eur(MIN_EUR)}.')}
<body class="has-dock">
{header('home')}
<main id="main">
  <section class="hero" aria-labelledby="hero-h">
    <div class="wrap hero__grid">
      <div class="hero__text">
        <h1 id="hero-h">Квартиры у{NB}моря в{NB}Мерсине</h1>
        <p class="hero__sub"><b>{N_ALL} {flats_word(N_ALL)}</b> от <b>{money_span(cheapest['eur'], cheapest['usd'])}</b>, от {MIN_SEA}{NB}м до моря</p>
        <span class="hero__line" aria-hidden="true"></span>
        <p class="hero__lead">Покажем каждую по видео до брони. Документы проверяет адвокат, деньги идут только на счёт продавца.</p>
        <div class="hero__actions">
          <button class="btn btn--light btn--block" type="button" data-quiz="dialog">Подобрать квартиру за минуту</button>
          <a class="btn btn--ghost-night btn--block" href="catalog.html">Смотреть все {N_ALL} {flats_word(N_ALL)}</a>
        </div>
        <ul class="hero__assure">
          <li>{icon('check')}Договор на русском и турецком</li>
          <li>{icon('check')}Можно купить, не прилетая</li>
        </ul>
      </div>
      <figure class="hero__photo">
        <picture>
          <img src="img/about-1280.jpg" srcset="img/about-800.jpg 800w, img/about-1280.jpg 1280w, img/about-1800.jpg 1800w"
               sizes="(min-width: 960px) 58vw, 100vw" width="1800" height="1200" fetchpriority="high" decoding="async"
               alt="Побережье Мерсина: жилые комплексы с бассейнами у самой воды">
        </picture>
        {hero_caption}
      </figure>
    </div>
  </section>

  <section class="coast" id="coast" aria-labelledby="coast-h">
    <div class="wrap">
      <div class="coast__head">
        <h2 id="coast-h">Пять районов вдоль моря</h2>
        <p>Нажмите на район, чтобы увидеть его квартиры.</p>
      </div>
      <div class="coast__map">
{stations}
      </div>
    </div>
  </section>

  <section class="section" aria-labelledby="show-h">
    <div class="wrap">
      <div class="section__head">
        <h2 id="show-h">Сейчас в каталоге</h2>
        <div class="tabs" role="group" aria-label="Показать в подборке">
          <button class="chip" type="button" data-tab="all" aria-pressed="true">Все <span class="chip__n num">{N_ALL}</span></button>
          <button class="chip" type="button" data-tab="ready" aria-pressed="false">Дом сдан <span class="chip__n num">{cnt(lambda x: x['st'] == 'ready')}</span></button>
          <button class="chip" type="button" data-tab="build" aria-pressed="false">Строятся <span class="chip__n num">{cnt(lambda x: x['st'] == 'build')}</span></button>
          <button class="chip" type="button" data-tab="sea" aria-pressed="false">До 200 м до моря <span class="chip__n num">{cnt(lambda x: x['sea'] <= 200)}</span></button>
        </div>
      </div>
      <div class="grid" id="showcase" data-lot-src>{cards}</div>
      <p class="section__more"><a class="btn btn--line" href="catalog.html">Весь каталог, {N_ALL} {objects_word(N_ALL)} {icon('chev', 'icon icon--sm')}</a></p>
    </div>
  </section>

  <section class="navy" id="quiz" aria-labelledby="quiz-h">
    <div class="wrap quizband">
      <div class="quizband__intro">
        <h2 id="quiz-h">Подберём квартиру под вашу цель</h2>
        <p>5 вопросов. Подходящие квартиры с ценами появятся сразу, без телефона.</p>
      </div>
      <div class="quiz quiz--inline" data-quiz-root></div>
    </div>
  </section>

  <section class="section section--top" id="services" aria-labelledby="svc-h">
    <div class="wrap svc">
      <div>
        <h2 id="svc-h">Что мы берём на себя</h2>
        <dl class="svc__list">{services_html}</dl>
      </div>
      <figure class="visit">
        <img src="img/about-800.jpg" width="800" height="533" loading="lazy" decoding="async" alt="Побережье Мерсина: жилые комплексы у самой воды">
        <figcaption>
          <h3>Инвест-тур в Мерсин</h3>
          <ul class="visit__list">
            <li>{icon('check', 'icon icon--sm')}Планируем поездку под ваш бюджет и цель</li>
            <li>{icon('check', 'icon icon--sm')}Показываем отобранные квартиры вживую</li>
            <li>{icon('check', 'icon icon--sm')}Консультация по районам, документам и ВНЖ</li>
          </ul>
          <a class="btn btn--light" href="{wa_link('Здравствуйте! Хочу приехать в инвест-тур в Мерсин. Расскажите об условиях.')}">{icon('wa')}Узнать условия в WhatsApp</a>
        </figcaption>
      </figure>
    </div>
  </section>

{cost_html}

  <section class="section" id="steps" aria-labelledby="steps-h">
    <div class="wrap">
      <div class="section__head">
        <div>
          <h2 id="steps-h">Как купить квартиру</h2>
          <p class="section__note">Почти всё можно сделать удалённо.</p>
        </div>
      </div>
      <ol class="steps">{steps_html}</ol>
    </div>
  </section>

{team_section()}

  <section class="section" id="faq" aria-labelledby="faq-h">
    <div class="wrap">
      <div class="section__head"><div><h2 id="faq-h">Частые вопросы</h2><p class="section__note">Не нашли ответ? <a href="{WA}">Спросите в WhatsApp</a></p></div></div>
      <div class="faq"><div>{faq_cols[0]}</div><div>{faq_cols[1]}</div></div>
    </div>
  </section>

  <section class="navy" id="lead" aria-labelledby="lead-h">
    <div class="wrap lead">
      <div>
        <h2 id="lead-h">Пришлём 3–5 вариантов под ваш бюджет</h2>
        <ul class="lead__list">
          <li>{icon('video')}<span>Видео с каждого объекта</span></li>
          <li>{icon('doc')}<span>Полная стоимость с налогами</span></li>
          <li>{icon('key')}<span>Ответ про ВНЖ</span></li>
        </ul>
        <div class="lead__direct">{lead_direct}</div>
      </div>
      {lead_form('lead', 'Заявка на подбор')}
    </div>
  </section>
</main>
{footer('home')}"""


# ---------------------------------------------------------------- catalog.html
def build_catalog() -> str:
    chips = f'<span class="districts__label">Район</span><button class="chip" type="button" data-district="all" aria-pressed="true">Все районы <span class="chip__n num">{N_ALL}</span></button>'
    sheet_d = ""
    for k, n, _ in reversed(DISTRICTS):
        c = district_stats(k)[0]
        chips += f'<button class="chip" type="button" data-district="{k}" aria-pressed="false">{n} <span class="chip__n num">{c}</span></button>'
        sheet_d += f'<label class="opt"><input type="checkbox" name="d" value="{k}"><span>{n} <span class="chip__n num">{c}</span></span></label>'
    cards = "".join(card(x, lazy=i > 2) for i, x in enumerate(LOTS[:6]))
    cards += f"""
<aside class="insert" aria-label="Подбор вне каталога">
  <div>
    <h3>Нет подходящего? Подберём из проектов, которых нет на сайте</h3>
    <p>Ответьте на 5 вопросов или напишите в WhatsApp, можно голосовым.</p>
  </div>
  <div class="insert__actions">
    <button class="btn btn--ink" type="button" data-quiz>{icon('spark')}Подобрать квартиру</button>
    <a class="btn btn--wa" href="{WA}">{icon('wa')}WhatsApp</a>
  </div>
</aside>"""
    cards += "".join(card(x) for x in LOTS[6:])

    return f"""{head('Каталог: квартиры у моря в Мерсине, EXEN Real Estate', f'{N_ALL} объектов в Тедже, Томюке, Аяше, Лимонлу и Давултепе: цены, расстояние до моря, статус дома.')}
<body class="has-dock">
{header('catalog')}
<main id="main">
  <div class="wrap">
    <nav class="crumbs" aria-label="Навигация"><a href="index.html">Главная</a>{icon('chev')}<span aria-current="page">Каталог</span></nav>
    <div class="pagehead">
      <h1>Квартиры в Мерсине</h1>
      <p><span class="num" data-found>{N_ALL}</span> <span data-found-word>{objects_word(N_ALL)}</span> у моря в пяти районах</p>
    </div>
    <div class="districts" role="group" aria-label="Районы с запада на восток вдоль моря">{chips}</div>
  </div>

  <div class="filterbar">
    <div class="wrap filterbar__row">
      <button class="btn btn--line mfilter" type="button" data-open-filters aria-expanded="false" aria-controls="filters">{icon('filter')}Фильтры <span data-active-n></span></button>
      <form class="filters" id="filters" aria-label="Фильтры каталога" onsubmit="return false" autocomplete="off">
        <div class="sheet__head"><h2>Фильтры</h2><button class="iconbtn iconbtn--show" type="button" data-close-filters aria-label="Закрыть фильтры">{icon('close')}</button></div>
        <fieldset class="field sheet__districts"><legend>Район</legend><div class="optset">{sheet_d}</div></fieldset>
        <fieldset class="field field--seg"><legend>Статус дома</legend>
          <div class="seg">
            <label><input type="radio" name="st" value="any" checked><span>Любой</span></label>
            <label><input type="radio" name="st" value="ready"><span>Сдан</span></label>
            <label><input type="radio" name="st" value="build"><span>Строится</span></label>
          </div>
        </fieldset>
        <fieldset class="field field--seg"><legend>Спальни</legend>
          <div class="seg">
            <label><input type="radio" name="beds" value="any" checked><span>Все</span></label>
            <label><input type="radio" name="beds" value="1"><span>1</span></label>
            <label><input type="radio" name="beds" value="2"><span>2</span></label>
            <label><input type="radio" name="beds" value="3"><span>3+</span></label>
          </div>
        </fieldset>
        <label class="field"><span>Бюджет до</span>
          <select class="select" name="max"><option value="">Любой</option><option value="40000">40 000 €</option><option value="60000">60 000 €</option><option value="80000">80 000 €</option><option value="120000">120 000 €</option><option value="200000">200 000 €</option></select>
        </label>
        <label class="field"><span>До моря</span>
          <select class="select" name="sea"><option value="">Любое</option><option value="100">до 100 м</option><option value="200">до 200 м</option><option value="350">до 350 м</option><option value="500">до 500 м</option></select>
        </label>
        <label class="field"><span>Сортировка</span>
          <select class="select" name="sort"><option value="pop">Популярные</option><option value="cheap">Дешевле</option><option value="dear">Дороже</option><option value="ppm">Дешевле за м²</option><option value="sea">Ближе к морю</option></select>
        </label>
        <input type="hidden" name="usdmin" value="">
        <div class="sheet__foot">
          <button class="btn btn--line" type="button" data-reset>Сбросить</button>
          <button class="btn btn--ink" type="button" data-close-filters><span>Показать <span class="num" data-found>{N_ALL}</span> <span data-found-word>{objects_word(N_ALL)}</span></span></button>
        </div>
      </form>
      <p class="filterbar__count">Найдено&nbsp;<strong class="num" data-found>{N_ALL}</strong></p>
    </div>
  </div>

  <div class="wrap results">
    <div class="active-row" id="active" aria-live="polite"></div>
    <div class="empty" id="empty">
      <h2>Под эти фильтры ничего нет</h2>
      <p>Уберите один из фильтров. Часть проектов ещё не на сайте: их подберём вручную.</p>
      <div class="empty__actions"><button class="btn btn--line" type="button" data-reset>Сбросить фильтры</button><button class="btn btn--ink" type="button" data-quiz>Подобрать квартиру</button></div>
    </div>
    <h2 class="sr-only">Объекты</h2>
    <div class="grid" id="results">{cards}</div>
  </div>
  <div class="scrim" id="scrim" hidden></div>
</main>
{footer('catalog')}"""


# ---------------------------------------------------------------- obekt-*.html
ALT_BY_INDEX: list[str] = ["Фото объекта", "Интерьер", "Интерьер", "Вид и планировка", "Комплекс и территория", "Окружение"]


def build_object(x: dict) -> str:
    d_name: str = DNAME[x["d"]]
    ppm_e = x["eur"] / x["area"] if x["area"] else None
    ppm_u = x["usd"] / x["area"] if x["area"] else None
    photos = x["photos"]
    n_ph: int = len(photos)
    thumbs = "".join(
        f'<button type="button" data-src="img/{p["f"]}" aria-current="{"true" if i == 0 else "false"}" aria-label="Фото {i + 1} из {n_ph}"><img src="img/{p["f"]}" width="{p["w"]}" height="{p["h"]}" alt="" loading="lazy" decoding="async"></button>'
        for i, p in enumerate(photos)
    )
    status_badge: str = '<span class="badge badge--ready">Дом сдан</span>' if x["st"] == "ready" else '<span class="badge badge--build">Строится</span>'
    status_word: str = "Дом сдан" if x["st"] == "ready" else "Строится"
    cheapest: str = '<span class="badge badge--sea">Самая низкая цена в каталоге</span>' if x["eur"] == MIN_EUR else ""
    first_line: str = '<span class="badge badge--sea">Первая линия</span>' if x["sea"] <= 100 else ""

    closer = sorted([l for l in LOTS if l["sea"] < x["sea"]], key=lambda l: l["sea"])
    ticks = ""
    for m in (0, 100, 200, 350, 500, 800):
        hide = " hide-sm" if m == 350 else ""
        ticks += f'<span class="seaview__tick{hide}" style="left:{sea_pos(m) if m else "0%"}"><span class="num">{m} м</span></span>'
    others = "".join(
        f'<span class="seaview__lot" style="left:{sea_pos(l["sea"])}" title="Код {l["code"]}: {l["sea"]} м"></span>'
        for l in LOTS if l["code"] != x["code"]
    )
    if not closer:
        sea_note = f"Ближе всех к морю из {N_ALL} объектов каталога."
    elif len(closer) == 1:
        sea_note = f"Ближе к морю только код {closer[0]['code']} ({DNAME[closer[0]['d']]}, {closer[0]['sea']} м)."
    else:
        sea_note = f"Ближе к морю {len(closer)} {objects_word(len(closer))} из {N_ALL}, ближайший в {closer[0]['sea']} м."
    sea_note += " Серые точки: другие объекты."

    def sim_score(o: dict) -> float:
        return abs(math.log(o["eur"] / x["eur"])) * 3 + (0 if o["d"] == x["d"] else 1) + abs(o["sea"] - x["sea"]) / 800

    similar_lots = sorted([o for o in LOTS if o["code"] != x["code"]], key=sim_score)[:3]
    similar = "".join(card(o) for o in similar_lots)

    tapu = x["eur"] * 0.04
    msg: str = f"Здравствуйте! Интересует объект {x['code']}: {x['t']}."
    wa_obj: str = wa_link(msg)
    wa_video: str = wa_link(f"Здравствуйте! Пришлите, пожалуйста, видеообзор объекта {x['code']}: {x['t']}.")

    if x["usd"] >= 200000:
        permit = f"Подходит для ВНЖ: около {num(x['usd'])}{NB}$ при пороге 200{NB}000{NB}$. Окончательно решает официальная оценка, проверим до брони."
    else:
        permit = f"Для ВНЖ не подходит: нужно от 200{NB}000{NB}$. Для жизни, отдыха и аренды подходит."

    area_dd = f'{x["area"]} м²' if x["area"] else "уточняем"
    ppm_dd = money_span(ppm_e, ppm_u, "num", "/м²") if ppm_e else "—"
    beds_word = plural(x["beds"], "спальня", "спальни", "спален")
    features = "".join(f"<li>{icon('check')}{f}</li>" for f in x["features"])
    c_d, pmin_d, smin_d = district_stats(x["d"])
    panel_ppm = f'<p class="panel__sub">{money_span(ppm_e, ppm_u, "num", "/м²")}</p>' if ppm_e else ""
    plan_row = '<dl class="kv more-facts"><div><dt>Рассрочка</dt><dd>от застройщика, график пришлём</dd></div></dl>' if x["st"] == "build" else ""
    p0 = photos[0]

    meta_area = f'{x["area"]} м², ' if x["area"] else ""
    meta_desc = f'{x["rooms"]}, {meta_area}{x["sea"]} м до моря, {status_word.lower()}, {d_name}. {eur(x["eur"])}. Код {x["code"]}.'
    return f"""{head(f'{x["t"]}, {d_name}: EXEN Real Estate', meta_desc)}
<body class="has-mbar">
{header('catalog')}
<main id="main">
  <div class="wrap">
    <nav class="crumbs" aria-label="Навигация"><a href="index.html">Главная</a>{icon('chev')}<a href="catalog.html">Каталог</a>{icon('chev')}<a href="catalog.html?d={x['d']}">{d_name}</a>{icon('chev')}<span aria-current="page">Код {x['code']}</span></nav>
    <div class="obj-head">
      <h1>{x['t']}</h1>
      <div class="obj-head__meta">
        {status_badge}
        {first_line}
        {cheapest}
        <span>{d_name}, {DTOWN[x['d']]}</span>
        {to_sea(x['sea'])}
      </div>
      <p class="obj-head__price"><strong>{money_span(x['eur'], x['usd'])}</strong> <span class="num">{x['rooms']}{f", {x['area']} м²" if x['area'] else ""}</span></p>
    </div>
  </div>
  <nav class="subnav" aria-label="Разделы страницы">
    <div class="wrap"><ul>
      <li><a href="#photos">Фото</a></li><li><a href="#facts">Характеристики</a></li><li><a href="#sea">До моря</a></li><li><a href="#cost">Расходы</a></li><li><a href="#district">Район</a></li><li><a href="#similar">Похожие</a></li>
    </ul></div>
  </nav>

  <div class="wrap obj">
    <div class="obj__main">
      <section id="photos" aria-label="Фотографии">
        <div class="gallery">
          <figure class="gallery__main" tabindex="0" aria-label="Фото объекта. Нажмите, чтобы открыть на весь экран; стрелки листают">
            <img id="gallery-main" src="img/{p0['f']}" width="{p0['w']}" height="{p0['h']}" alt="{x['t']}" fetchpriority="high">
            <button class="gallery__nav gallery__nav--prev" type="button" data-gal="-1" aria-label="Предыдущее фото">{icon('chev')}</button>
            <button class="gallery__nav gallery__nav--next" type="button" data-gal="1" aria-label="Следующее фото">{icon('chev')}</button>
            <span class="gallery__count num" id="gallery-count">1 / {n_ph}</span>
            <button class="gallery__close" type="button" data-gal-close aria-label="Закрыть фото">{icon('close')}</button>
          </figure>
          <div class="gallery__thumbs">{thumbs}</div>
          <div class="gallery__bar">
            <a class="textlink" href="{wa_video}">{icon('video', 'icon icon--sm')}Запросить видеообзор</a>
          </div>
        </div>
      </section>

      <section id="facts" aria-labelledby="facts-h">
        <h2 id="facts-h">Характеристики</h2>
        <dl class="facts">
          <div><dt>Цена</dt><dd>{money_span(x['eur'], x['usd'])}</dd></div>
          <div><dt>Цена за м²</dt><dd>{ppm_dd}</dd></div>
          <div><dt>Площадь</dt><dd class="num">{area_dd}</dd></div>
          <div><dt>Планировка</dt><dd>{x['rooms']}, {x['beds']} {beds_word}</dd></div>
          <div><dt>До моря</dt><dd class="num">{x['sea']} м</dd></div>
          <div><dt>Статус дома</dt><dd>{status_word}</dd></div>
          <div><dt>Район</dt><dd>{d_name}</dd></div>
          <div><dt>Код объекта</dt><dd class="num">{x['code']}</dd></div>
        </dl>
        <div class="prose"><p>{x['desc']}</p></div>
        <ul class="feature-list">{features}</ul>
        {plan_row}
      </section>

      <section id="sea" aria-labelledby="sea-h">
        <h2 id="sea-h">{x['sea']} м до моря</h2>
        <div class="seaview">
          <div class="seaview__chart" role="img" aria-label="Шкала расстояния до моря: этот объект в {x['sea']} метрах от моря">
            <span class="seaview__sea">Море</span>
            <span class="seaview__shore"></span>
            {ticks}
            {others}
            <span class="seaview__lot seaview__lot--this" style="left:{sea_pos(x['sea'])}"></span>
            <span class="seaview__label" style="left:{sea_pos(x['sea'])}">Код {x['code']}, {x['sea']} м</span>
          </div>
          <p>{sea_note}</p>
        </div>
      </section>

      <section id="cost" aria-labelledby="cost-h">
        <h2 id="cost-h">Полная стоимость</h2>
        <div class="costtable">
          <div class="costbar" aria-hidden="true"><span></span><span></span><span></span></div>
          <div class="costbar__legend"><span><i style="background:var(--shore)"></i>Цена квартиры</span><span><i style="background:var(--ink)"></i>Налог на tapu</span><span><i style="background:var(--control)"></i>Оформление</span></div>
          <dl class="kv">
            <div><dt>Цена квартиры</dt><dd class="num">{eur(x['eur'])}</dd></div>
            <div><dt>Налог на регистрацию права (tapu), 4%</dt><dd class="num">{eur(tapu)}</dd></div>
            <div><dt>Оформление: нотариус, перевод, оценка, страховка, 1–2%</dt><dd class="num">{num(x['eur'] * 0.01)}–{eur(x['eur'] * 0.02)}</dd></div>
            <div><dt>Подключение воды и электричества</dt><dd>разово, по счёту</dd></div>
            <div class="total"><dt>Итого с расходами</dt><dd class="num">{num(x['eur'] * 1.05)}–{eur(x['eur'] * 1.06)}</dd></div>
          </dl>
          <p class="note">{icon('info')}<span>{permit}</span></p>
        </div>
      </section>

      <section id="district" aria-labelledby="district-h">
        <h2 id="district-h">{d_name}</h2>
        <div class="district-card">
          <div class="prose">
            <p>{d_name}, район {DTOWN[x['d']]}, к западу от центра Мерсина. Здесь {c_d} {objects_word(c_d)} от {eur(pmin_d)}.</p>
          </div>
          <a class="btn btn--line" href="catalog.html?d={x['d']}">Все объекты: {d_name}</a>
        </div>
      </section>

      <section id="similar" aria-labelledby="similar-h">
        <h2 id="similar-h">Похожие квартиры</h2>
        <div class="grid">{similar}</div>
      </section>
    </div>

    <aside class="panel" aria-label="Цена и запись на просмотр">
      <div class="panel__price">
        <div>
          <strong>{money_span(x['eur'], x['usd'])}</strong>
          {panel_ppm}
        </div>
        {status_badge}
      </div>
      <div class="panel__facts"><span>{x['rooms']}</span>{f'<span class="num">{x["area"]} м²</span>' if x['area'] else ''}{to_sea(x['sea'])}<span class="num">Код {x['code']}</span></div>
      <h2 class="panel__h">Записаться на просмотр</h2>
      {lead_form('view', 'Запись на просмотр', x)}
      <button class="textlink panel__quiz" type="button" data-quiz>{icon('spark', 'icon icon--sm')}Не то? Подобрать другую квартиру</button>
    </aside>
  </div>
</main>
<div class="mbar" aria-label="Быстрая связь">
  <a class="btn btn--wa" href="{wa_obj}">{icon('wa')}WhatsApp</a>
  <a class="btn btn--ink" href="#view-form" data-focus-view>Записаться</a>
  <a class="btn btn--line mbar__call" href="{PHONE_HREF}" aria-label="Позвонить {PHONE}">{icon('phone')}</a>
</div>
{footer(None)}"""


# ---------------------------------------------------------------- data.js
def build_data() -> str:
    lots = [
        {"code": x["code"], "t": x["t"], "d": x["d"], "dn": DNAME[x["d"]], "sea": x["sea"], "eur": x["eur"], "usd": x["usd"],
         "beds": x["beds"], "area": x["area"], "st": x["st"], "href": x["href"], "img": x["img"], "pop": x["pop"]}
        for x in LOTS
    ]
    # EUR->USD rate behind the listing prices, for a custom amount in the cost block
    rate: float = round(sum(x["usd"] for x in LOTS) / sum(x["eur"] for x in LOTS), 4)
    cfg = {"wa": WA_NUM, "tg": TG, "phone": PHONE, "usd_rate": rate, "usd_rate_date": USD_RATE_DATE}
    return (
        "/* Generated by _tools/build.py from the catalog. Do not edit by hand. */\n"
        f"window.EXEN = {json.dumps({'cfg': cfg, 'lots': lots}, ensure_ascii=False)};\n"
    )


# ---------------------------------------------------------------- politika / 404
def build_policy() -> str:
    return f"""{head('Политика конфиденциальности: EXEN Real Estate', 'Как EXEN Real Estate обрабатывает контакты из заявок на сайте.')}
<body>
{header('')}
<main id="main" class="wrap doc">
  <nav class="crumbs" aria-label="Навигация"><a href="index.html">Главная</a>{icon('chev')}<span aria-current="page">Политика конфиденциальности</span></nav>
  <h1>Политика конфиденциальности</h1>
  <p class="doc__note">Черновик, согласуется с юристом агентства.</p>
  <h2>Какие данные мы получаем</h2>
  <p>Сообщение, которое вы сами отправили нам в мессенджер: имя, номер и ответы подбора. Сайт не использует рекламные трекеры и не передаёт данные третьим лицам.</p>
  <h2>Зачем</h2>
  <p>Чтобы ответить на заявку: прислать подборку объектов, расчёт расходов и договориться о показе. Рассылок не будет.</p>
  <h2>Где хранятся</h2>
  <p>Сообщение хранится в переписке с менеджером. Ответы подбора до отправки хранятся только в вашем браузере, их можно удалить, очистив данные сайта.</p>
  <h2>Как удалить данные</h2>
  <p>Напишите в WhatsApp <a href="{WA}">{PHONE}</a>, и мы удалим переписку и контакт.</p>
  <h2>Кто обрабатывает</h2>
  <p>EXEN Real Estate, Мерсин, Турция.</p>
</main>
{footer(None)}"""


def build_404() -> str:
    return f"""{head('Страница не найдена: EXEN Real Estate', 'Такой страницы нет.')}
<body>
{header('')}
<main id="main" class="wrap doc doc--center">
  <h1>Такой страницы нет</h1>
  <p>Возможно, объект продан или ссылка устарела.</p>
  <div class="doc__actions"><a class="btn btn--ink" href="catalog.html">Весь каталог</a><button class="btn btn--line" type="button" data-quiz>Подобрать квартиру</button></div>
</main>
{footer(None)}"""


def main() -> None:
    pages: dict[str, str] = {
        "index.html": build_index(),
        "catalog.html": build_catalog(),
        "politika.html": build_policy(),
        "404.html": build_404(),
        "data.js": build_data(),
    }
    for x in LOTS:
        pages[x["href"]] = build_object(x)
    for old in ROOT.glob("obekt-*.html"):
        if old.name not in pages:
            old.unlink()
    for name, html in pages.items():
        (ROOT / name).write_text(html, encoding="utf-8")
    print("wrote", len(pages), "files")


if __name__ == "__main__":
    main()
