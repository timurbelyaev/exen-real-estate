"""Generate the EXEN static site from the catalog data, in Russian (site root) and Turkish (tr/).

Merges the "Shoreline" concept (information architecture, cards, catalog, object page)
with the v1 look the agency liked (full-bleed coast photo, photo district cards, navy bands)
and the v1 selection quiz.

Run: python _tools/build.py   (writes the pages next to styles.css and into tr/)
Listing texts and photos come from _tools/lots_content.json (see extract_content.py),
Turkish listing texts from _tools/lots_tr.json.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path
from urllib.parse import quote

ROOT: Path = Path(__file__).resolve().parent.parent
CONTENT: dict[str, dict] = json.loads((ROOT / "_tools" / "lots_content.json").read_text(encoding="utf-8"))
CONTENT_TR: dict[str, dict] = json.loads((ROOT / "_tools" / "lots_tr.json").read_text(encoding="utf-8"))

# Language of the pass being built; set_lang() switches it together with every language-dependent global.
LANG: str = "ru"
LANG_DIRS: dict[str, str] = {"ru": "", "tr": "tr/"}


def t(ru: str, tr: str) -> str:
    return tr if LANG == "tr" else ru


def asset(path: str) -> str:
    """Shared files (styles, scripts, photos, fonts, PDFs) live once at the site root."""
    return ("../" if LANG_DIRS[LANG] else "") + path

PHONE: str = "+90 531 598 57 70"
PHONE_HREF: str = "tel:+905315985770"
WA_NUM: str = "905315985770"
WA: str = f"https://wa.me/{WA_NUM}"
# Telegram chat for "write us" buttons and the "answer in Telegram" option. Empty: hidden everywhere.
TG: str = ""
# Telegram channel from the agency's previous site. Shown only as a channel link (footer, office card):
# it is not confirmed to be a chat the agency answers in, so it does not fill TG.
TG_CHANNEL: str = "https://t.me/kvartira_v_mersine"
NB: str = "\u00a0"  # no-break space: keeps numbers with units and short prepositions with the next word
# Agency facts, taken from exen-realty.vercel.app and exenrealestate.com; confirm with the agency before launch.
# Empty values are left out of the pages instead of showing a placeholder (see CHECKLIST.md).
AGENCY: dict[str, str] = {
    "address": "Дениз Мах., ул. Гази Паша, No:25, Мезитли",
    "address_tr": "Deniz Mah., Gazi Paşa Cad. No:25, Mezitli / Mersin",
    "maps": "https://www.google.com/maps/search/?api=1&query=" + quote("Deniz Mah. Gazi Paşa Cad. No:25 Mezitli Mersin"),
    "hours": "",     # e.g. "Пн–Сб, 10:00–19:00"
    "hours_tr": "",  # e.g. "Pzt–Cmt, 10:00–19:00"
    "license": "3300618",  # Taşınmaz Ticareti Yetki Belgesi, T.C. Mersin Valiliği Ticaret İl Müdürlüğü, 18.11.2022
    "license_pdf": "docs/license.pdf",
    "since": "2022",  # year of the licence
    "email": "info@exengayrimenkul.com",
    "deals": "",     # closed deals
    "reviews": "",   # e.g. "4,9 из 5, 37 отзывов"
    "reviews_url": "",  # Google Maps card of the agency
    "office_photo": "",  # img/... of the office or its sign
    "fee": "",       # how the agency's services are paid
    "instagram": "https://www.instagram.com/rashid.mersin.investor/",
    "youtube": "https://www.youtube.com/@rashid.mersin.investor",
    "tiktok": "https://www.tiktok.com/@rashid.mersin.investor",
}
# People who lead a purchase. Empty fields are not shown. "wa" is a personal WhatsApp number (digits only);
# without it the button opens the agency's WhatsApp with a greeting to the person.
# A partner lawyer is listed only with a real name and their consent.
TEAM: list[dict] = [
    dict(name="Рашид Исмаилов", name_tr="Rashid Ismailov", role="Сооснователь и директор", role_tr="Kurucu ortak ve direktör", greet_tr="Rashid Bey",
         districts="", langs="", since="", photo="img/team/rashid.webp", wa="",
         certs=[("Сертификат MYK, уровень 5", "MYK belgesi, 5. seviye", "docs/rashid-cert.pdf")]),
    dict(name="Седа Демир", name_tr="Seda Demir", role="Сооснователь и директор", role_tr="Kurucu ortak ve direktör", greet_tr="Seda Hanım",
         districts="", langs="", since="", photo="img/team/seda.webp", wa="",
         certs=[("Сертификат консультанта по недвижимости", "Gayrimenkul danışmanlığı sertifikası", "docs/seda-cert1.pdf"),
                ("Сертификат по строительным технологиям", "Yapı teknolojileri sertifikası", "docs/seda-cert2.pdf")]),
]

# Coast order from Mersin centre westwards (schematic). Confirm with the agency.
# key, Russian name, Turkish name, Russian district town, Turkish district town
DISTRICTS: list[tuple[str, str, str, str, str]] = [
    ("davultepe", "Давултепе", "Davultepe", "Мезитли", "Mezitli"),
    ("tece", "Тедже", "Tece", "Мезитли", "Mezitli"),
    ("tomuk", "Томюк", "Tömük", "Эрдемли", "Erdemli"),
    ("limonlu", "Лимонлу", "Limonlu", "Эрдемли", "Erdemli"),
    ("ayash", "Аяш", "Ayaş", "Эрдемли", "Erdemli"),
]
DNAME: dict[str, str] = {}
DTOWN: dict[str, str] = {}

# Hero photo: aerial view of the Mersin coast with a harbour, supplied by the client (04_FRONT_IMG_1354.jpg).
# Phones get <file>-m-*.jpg: the left part without most of the sky, so the whole first screen fits.
# A caption is shown only when an author is set (a licence that requires credit) or the place is confirmed.
HERO_PHOTO: dict[str, str] = {
    "file": "hero-front", "width": "1919", "height": "1018", "sizes": "800,1280,1919",
    "place": "", "place_tr": "", "author": "", "source": "", "license": "", "license_url": "",
}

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
TR_LATIN: dict[int, str] = str.maketrans({"ı": "i", "İ": "i", "ş": "s", "Ş": "s", "ğ": "g", "Ğ": "g", "ü": "u", "Ü": "u", "ö": "o", "Ö": "o", "ç": "c", "Ç": "c", "²": "2"})


def tr_slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.translate(TR_LATIN).lower()).strip("-")


for _x in LOTS:
    _c = CONTENT[_x["code"]]
    _tr = CONTENT_TR[_x["code"]]
    _x["photos"] = _c["photos"]
    _x["img"] = _c["photos"][0]["f"]
    _x["w"], _x["h"] = _c["photos"][0]["w"], _c["photos"][0]["h"]
    # The quiz looks for a sea view in the Russian title; keep that signal for both languages
    _x["view"] = "вид" in _x["t"].lower()
    _x["i18n"] = {
        "ru": {"t": _x["t"], "desc": _c["desc"], "features": _c["features"], "href": f"obekt-{_c['slug']}.html"},
        "tr": {"t": _tr["t"], "desc": _tr["desc"], "features": _tr["features"],
               "href": f"ilan-{tr_slug(_tr['t'])}-{tr_slug(dict((k, n) for k, _, n, *_ in DISTRICTS)[_x['d']])}.html"},
    }
LOTS.sort(key=lambda x: x["pop"])
BY_CODE: dict[str, dict] = {x["code"]: x for x in LOTS}
N_ALL: int = len(LOTS)
MIN_EUR: int = min(x["eur"] for x in LOTS)
MIN_SEA: int = min(x["sea"] for x in LOTS)


def set_lang(lang: str) -> None:
    """Switch every language-dependent global so the page builders stay language-agnostic."""
    global LANG
    LANG = lang
    tr: bool = lang == "tr"
    DNAME.clear()
    DTOWN.clear()
    for k, ru_n, tr_n, ru_town, tr_town in DISTRICTS:
        DNAME[k] = tr_n if tr else ru_n
        DTOWN[k] = tr_town if tr else ru_town
    for x in LOTS:
        x.update(x["i18n"][lang])


set_lang("ru")

ICONS: dict[str, str] = {
    "phone": '<path d="M5 4h3l2 5-2.5 1.5a11 11 0 0 0 6 6L15 14l5 2v3a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
    "tg": '<path d="M21 4 3 11.4l6.4 2.3L12 20.5l3.2-4.3L19.6 19 21 4z"/><path d="M9.4 13.7 21 4"/>',
    # WhatsApp glyph from Simple Icons 13.21.0 (CC0), filled
    "wa": '<path fill="currentColor" stroke="none" d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/>',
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
    "instagram": '<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="3.8"/><path d="M17.3 6.7h.01"/>',
    "youtube": '<rect x="2.5" y="5.5" width="19" height="13" rx="4"/><path d="M10.2 9.4v5.2l4.4-2.6z"/>',
    "tiktok": '<path d="M13.5 3.5v11a3.5 3.5 0 1 1-3.5-3.5"/><path d="M13.5 3.5c.5 2.7 2.3 4.4 5 4.7"/>',
}


def socials() -> list[tuple[str, str, str]]:
    """(icon, name, url) of the agency's public channels; empty ones are skipped."""
    items = [("instagram", "Instagram", AGENCY["instagram"]), ("youtube", "YouTube", AGENCY["youtube"]),
             ("tiktok", "TikTok", AGENCY["tiktok"]), ("tg", t("Telegram-канал", "Telegram kanalı"), TG_CHANNEL)]
    return [(i, n, u) for i, n, u in items if u]


def icon(name: str, cls: str = "icon") -> str:
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'


def num(n: float) -> str:
    # Turkish groups thousands with a dot (38.000), Russian with a no-break space
    return f"{round(n):,}".replace(",", "." if LANG == "tr" else NB)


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
    # Turkish nouns stay singular after a number
    return t(plural(n, "объект", "объекта", "объектов"), "ilan")


def flats_word(n: int) -> str:
    return t(plural(n, "квартира", "квартиры", "квартир"), "daire")


def beds_text(n: int) -> str:
    return t(f'{n} {plural(n, "спальня", "спальни", "спален")}', f"{n} yatak odası")


def price_span(e: float, cls: str = "num", suffix: str = "") -> str:
    return f'<span class="{cls}">{eur(e)}{suffix}</span>'


def usd(n: float) -> str:
    return f"{num(n)}{NB}$"


def sea_text(m: int) -> str:
    return t(f"{m}{NB}м до моря", f"denize {m}{NB}m")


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
        f'<span class="num">{sea_text(m)}</span></span>'
    )


def status_text(st: str) -> str:
    return t("Дом сдан", "Teslim edildi") if st == "ready" else t("Строится", "İnşaat hâlinde")


def status_badge(st: str) -> str:
    return f'<span class="badge badge--{"ready" if st == "ready" else "build"}">{status_text(st)}</span>'


def district_stats(k: str) -> tuple[int, int, int]:
    xs = [x for x in LOTS if x["d"] == k]
    return len(xs), min(x["eur"] for x in xs), min(x["sea"] for x in xs)


def card(x: dict, hidden: bool = False, lazy: bool = True) -> str:
    status: str = status_badge(x["st"])
    ppm: str = price_span(x["eur"] / x["area"], "lot__ppm num", t("/м²", "/m²")) if x["area"] else ""
    area: str = f'<li class="num">{x["area"]} {t("м²", "m²")}</li>' if x["area"] else ""
    plan: str = f'<p class="lot__plan">{t("Есть рассрочка", "Taksit imkânı")}</p>' if x["st"] == "build" else ""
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
    <img src="{asset('img/' + x['img'])}" width="{x['w']}" height="{x['h']}"{loading} decoding="async" alt="{alt}">
    <div class="lot__badges">{status}</div>
    <span class="lot__code num">{t('Код', 'Kod')} {x['code']}</span>
  </div>
  <div class="lot__body">
    <p class="lot__price"><strong>{price_span(x['eur'])}</strong>{ppm}</p>
    <h3 class="lot__title"><a href="{x['href']}">{x['t']}</a></h3>
    <ul class="lot__facts">
      <li>{icon('pin', 'icon icon--sm')}{DNAME[x['d']]}</li>
      <li>{to_sea(x['sea'])}</li>
    </ul>
    <ul class="lot__facts">
      <li>{x['rooms']}, {beds_text(x['beds'])}</li>
      {area}
    </ul>
    {plan}
  </div>
</article>"""


# ---------------------------------------------------------------- shared chrome
# The page being built, by language: {"ru": "catalog.html", "tr": "catalog.html"}. Set by main() for the language switch.
PAGE: dict[str, str] = {"ru": "index.html", "tr": "index.html"}


def page_href(lang: str) -> str:
    """Link from the current page to its version in `lang`."""
    if lang == LANG:
        return PAGE[lang]
    return ("../" if LANG_DIRS[LANG] else "") + LANG_DIRS[lang] + PAGE[lang]


def head(title: str, desc: str) -> str:
    alternates: str = "".join(f'\n<link rel="alternate" hreflang="{lg}" href="{page_href(lg)}">' for lg in LANG_DIRS)
    font_subset: str = t("cyrillic", "latin")
    return f"""<!doctype html>
<html lang="{LANG}">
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
<meta property="og:image" content="{asset(f"img/{HERO_PHOTO['file']}-1280.jpg")}">
<meta property="og:locale" content="{t('ru_RU', 'tr_TR')}">{alternates}
<link rel="icon" href="{asset('favicon.svg')}" type="image/svg+xml">
<link rel="icon" href="{asset('favicon-32.png')}" sizes="32x32">
<link rel="apple-touch-icon" href="{asset('apple-touch-icon.png')}">
<link rel="preload" href="{asset(f'fonts/files/literata-{font_subset}-opsz-normal.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{asset(f'fonts/files/golos-text-{font_subset}-wght-normal.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{asset('fonts/fonts.css')}">
<link rel="stylesheet" href="{asset('styles.css')}">
</head>"""


def lang_switch() -> str:
    """Two links, not a toggle: each one is the same page in the other language and works without scripts."""
    links: str = "".join(
        f'<a href="{page_href(lg)}" hreflang="{lg}" lang="{lg}" aria-label="{name}" title="{name}"'
        f'{" aria-current=\"true\"" if lg == LANG else ""}>{lg.upper()}</a>'
        for lg, name in (("ru", "Русский"), ("tr", "Türkçe"))
    )
    return f'<div class="seg seg--lang" role="group" aria-label="{t("Язык сайта", "Site dili")}">{links}</div>'


def header(active: str) -> str:
    items = [
        ("catalog", "catalog.html", t("Каталог", "İlanlar")),
        ("coast", "catalog.html#districts", t("Районы", "Bölgeler")),
        ("calc", "index.html#calc", t("Стоимость", "Maliyet")),
        ("steps", "index.html#steps", t("Как купить", "Nasıl alınır")),
        ("faq", "index.html#faq", t("Вопросы", "Sorular")),
        ("contacts", "#contacts", t("Контакты", "İletişim")),
    ]
    links = "".join(
        f'<a href="{h}"{" aria-current=\"page\"" if k == active else ""}>{label}</a>'
        for k, h, label in items
    )
    return f"""
<a class="skip" href="#main">{t('К содержанию', 'İçeriğe geç')}</a>
<header class="header">
  <div class="wrap header__row">
    <a class="logo" href="index.html" aria-label="{t('EXEN Real Estate, на главную', 'EXEN Real Estate, ana sayfa')}"><img src="{asset('img/exen-d.png')}" width="1021" height="219" alt="EXEN"></a>
    <nav class="nav" id="site-nav" aria-label="{t('Основное меню', 'Ana menü')}">{links}<a class="nav__wa" href="{WA}">{icon('wa')}WhatsApp</a></nav>
    <div class="header__tools">
      {lang_switch()}
      <a class="header__phone" href="{PHONE_HREF}">{icon('phone')}<span class="num">{PHONE}</span></a>
      <a class="iconbtn" href="{PHONE_HREF}" aria-label="{t('Позвонить', 'Ara')} {PHONE}">{icon('phone')}</a>
      <button class="btn btn--ink header__cta" type="button" data-quiz>{t('Подобрать квартиру', 'Daire bul')}</button>
      <button class="iconbtn" type="button" data-menu aria-expanded="false" aria-controls="site-nav" aria-label="{t('Меню', 'Menü')}">{icon('menu')}</button>
    </div>
  </div>
</header>"""


def quiz_dialog() -> str:
    return f"""
<dialog class="qdlg" id="quiz-dialog" aria-label="{t('Подбор квартиры', 'Daire seçimi')}">
  <div class="qdlg__box">
    <button class="iconbtn qdlg__close" type="button" data-quiz-close aria-label="{t('Закрыть подбор', 'Seçimi kapat')}">{icon("close")}</button>
    <div class="quiz" data-quiz-root></div>
  </div>
</dialog>"""


def wa_fab(href: str) -> str:
    """The only fixed control on phones: a round WhatsApp button in the corner."""
    label: str = t("Написать в WhatsApp", "WhatsApp’tan yazın")
    return f'<a class="fab-wa" href="{href}" aria-label="{label}" title="{label}">{icon("wa")}</a>'


def footer(wa_href: str = WA) -> str:
    dl = "".join(
        f'<li><a href="catalog.html?d={k}">{DNAME[k]}, {sum(1 for x in LOTS if x["d"] == k)}</a></li>' for k, *_ in DISTRICTS
    )
    tg_li = f'<li><a href="{TG}">Telegram</a></li>' if TG else ""
    extra_li = "".join(
        f'<li><a href="{h}">{label}</a></li>'
        for h, label in ((AGENCY["email"] and f'mailto:{AGENCY["email"]}', AGENCY["email"]), (TG_CHANNEL, t("Telegram-канал", "Telegram kanalı")),
                         (AGENCY["instagram"], "Instagram"), (AGENCY["youtube"], "YouTube"), (AGENCY["tiktok"], "TikTok"))
        if h
    )
    address: str = t(f'{AGENCY["address"]}, Мерсин', AGENCY["address_tr"]) if AGENCY["address"] else ""
    address_li = f'<li><a href="{AGENCY["maps"]}">{address}</a></li>' if address else f"<li>{t('Мерсин, Турция', 'Mersin, Türkiye')}</li>"
    hours: str = t(AGENCY["hours"], AGENCY["hours_tr"])
    office_li = address_li + (f"<li>{hours}</li>" if hours else "")
    return f"""
<footer class="footer">
  <div class="wrap footer__grid">
    <div>
      <img src="{asset('img/exen-w.png')}" width="1021" height="219" alt="EXEN Real Estate">
      <p class="footer__about">{t('Агентство недвижимости в Мерсине: новостройки и готовые квартиры у моря.', 'Mersin’de emlak ofisi: denize yakın yeni projeler ve hazır daireler.')}</p>
    </div>
    <div>
      <p class="footer__h">{t('Районы', 'Bölgeler')}</p>
      <ul>{dl}</ul>
    </div>
    <div>
      <p class="footer__h">{t('Покупателю', 'Alıcılar için')}</p>
      <ul>
        <li><a href="catalog.html">{t('Каталог', 'İlanlar')}, {N_ALL} {objects_word(N_ALL)}</a></li>
        <li><a href="index.html#quiz" data-quiz>{t('Подобрать квартиру', 'Daire bul')}</a></li>
        <li><a href="index.html#calc">{t('Сколько стоит покупка', 'Satın alma maliyeti')}</a></li>
        <li><a href="index.html#steps">{t('Как купить', 'Nasıl satın alınır')}</a></li>
        <li><a href="index.html#faq">{t('Вопросы и ответы', 'Sıkça sorulan sorular')}</a></li>
      </ul>
    </div>
    <div id="contacts">
      <p class="footer__h">{t('Контакты', 'İletişim')}</p>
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
    <a href="politika.html">{t('Политика конфиденциальности', 'Gizlilik politikası')}</a>
  </div>
</footer>
{wa_fab(wa_href)}
{quiz_dialog()}
<script src="data.js" defer></script>
<script src="{asset('quiz.js')}" defer></script>
<script src="{asset('site.js')}" defer></script>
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
        first = opts("how", t("Как смотреть", "Nasıl görmek istersiniz"), [t("По видеосвязи", "Görüntülü görüşmeyle"), t("Приеду в Мерсин", "Mersin’e geleceğim")])
    else:
        first = opts("goal", t("Для чего квартира", "Daire ne için"),
                     [t("Жить", "Oturmak"), t("Сдавать", "Kiraya vermek"), t("Для ВНЖ", "Oturma izni"), t("Пока не знаю", "Henüz bilmiyorum")])
    # site.js compares the chosen channel with the "call me" label of the page language
    channels = [t("Сообщением", "Mesajla"), t("Позвоните мне", "Beni arayın")] + ([t("В Telegram", "Telegram’dan")] if TG else [])
    return f"""
      <form class="form" id="{kind}-form" data-lead="{kind}"{lot_attr} novalidate aria-label="{title}">
        {first}
        <label class="field"><span>{t('Ваше имя', 'Adınız')} <small>{t('можно не указывать', 'isteğe bağlı')}</small></span><input class="input" name="name" autocomplete="given-name"></label>
        {opts("ch", t("Как вам ответить", "Size nasıl dönelim"), channels)}
        <button class="btn btn--wa btn--block" type="submit">{icon('wa')}{t('Отправить в WhatsApp', 'WhatsApp’tan gönder')}</button>
        <p class="form__done" role="status" tabindex="-1">{t('Открыли WhatsApp с готовым сообщением, осталось нажать «Отправить». Не открылся?', 'WhatsApp hazır mesajla açıldı, «Gönder»e basmanız yeterli. Açılmadı mı?')} <a data-wa-send href="{WA}" target="_blank" rel="noopener">{t('Открыть ещё раз', 'Tekrar açın')}</a></p>
        <p class="form__fine">{t('Нет WhatsApp? Позвоните:', 'WhatsApp yok mu? Arayın:')} <a href="{PHONE_HREF}" class="num">{PHONE}</a>. <a href="politika.html">{t('Конфиденциальность', 'Gizlilik')}</a></p>
      </form>"""


# ---------------------------------------------------------------- team and office
def person_card(m: dict) -> str:
    name: str = t(m["name"], m["name_tr"])
    first: str = name.split()[0]
    wa: str = f'https://wa.me/{m["wa"]}' if m["wa"] else wa_link(t(f"Здравствуйте, {first}!", f"Merhaba {m['greet_tr']}!"))
    role: str = ", ".join(v for v in (t(m["role"], m["role_tr"]), m["districts"]) if v)
    tags: str = "".join(f'<li class="badge badge--sea">{lang.strip()}</li>' for lang in m["langs"].split(",") if lang.strip())
    if m["since"]:
        tags += f'<li class="badge badge--ready">{t("В Мерсине с " + m["since"], m["since"] + "’den beri Mersin’de")}</li>'
    docs: str = "".join(
        f'<li><a href="{asset(pdf)}" target="_blank" rel="noopener">{icon("doc", "icon icon--sm")}{t(ru, tr)}</a></li>' for ru, tr, pdf in m.get("certs", [])
    )
    return f"""
        <article class="person">
          <img class="person__photo" src="{asset(m['photo'])}" width="640" height="800" loading="lazy" decoding="async" alt="{name}">
          <div class="person__body">
            <h3>{name}</h3>
            {f'<p class="person__role">{role}</p>' if role else ''}
            {f'<ul class="person__tags">{tags}</ul>' if tags else ''}
            {f'<ul class="person__docs">{docs}</ul>' if docs else ''}
            <a class="btn btn--wa btn--block person__wa" href="{wa}">{icon('wa')}{t('Написать в WhatsApp', 'WhatsApp’tan yazın')}</a>
          </div>
        </article>"""


def office_card() -> str:
    a = AGENCY
    stars: str = f'<a href="{a["reviews_url"]}">{a["reviews"]}</a>' if a["reviews"] and a["reviews_url"] else a["reviews"]
    address: str = t(f'{a["address"]}, Мерсин', a["address_tr"]) if a["address"] else ""
    lic: str = t(f'Лицензия № {a["license"]}', f'Yetki belgesi no. {a["license"]}')
    rows: list[tuple[str, str]] = [
        (t("Адрес", "Adres"), address and (f'<a href="{a["maps"]}">{address}</a>' if a["maps"] else address)),
        (t("Часы работы", "Çalışma saatleri"), t(a["hours"], a["hours_tr"])),
        (t("Лицензия", "Yetki belgesi"), a["license"] and (f'<a href="{asset(a["license_pdf"])}" target="_blank" rel="noopener">{lic}</a>' if a["license_pdf"] else lic)),
        (t("В Мерсине с", "Mersin’de"), a["since"] and t(a["since"], a["since"] + "’den beri")),
        (t("Закрытых сделок", "Tamamlanan satış"), a["deals"]),
        (t("Отзывы Google", "Google yorumları"), stars),
        (t("Телефон и WhatsApp", "Telefon ve WhatsApp"), f'<a href="{PHONE_HREF}" class="num">{PHONE}</a>'),
        (t("Почта", "E-posta"), a["email"] and f'<a href="mailto:{a["email"]}">{a["email"]}</a>'),
        ("Telegram", TG_CHANNEL and f'<a href="{TG_CHANNEL}">{t("канал агентства", "ofisin kanalı")}</a>'),
    ]
    dl: str = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in rows if v)
    photo: str = f'<img class="office__photo" src="{asset(a["office_photo"])}" alt="{t("Офис EXEN в Мерсине", "EXEN’in Mersin ofisi")}" loading="lazy" decoding="async">' if a["office_photo"] else ""
    note: str = t("Taşınmaz Ticareti Yetki Belgesi: разрешение на работу с недвижимостью, выдано Торговым управлением губернаторства Мерсина.",
                  "Taşınmaz Ticareti Yetki Belgesi, Mersin Valiliği Ticaret İl Müdürlüğü tarafından verilmiştir.")
    license_note: str = f'<p class="office__note">{note}</p>' if a["license"] else ""
    return f"""
      <div class="office">
        {photo}
        <div class="office__body">
          <h3>{t('Офис EXEN в Мерсине', 'EXEN’in Mersin ofisi')}</h3>
          <dl class="kv">{dl}</dl>
          {license_note}
        </div>
      </div>"""


def team_section() -> str:
    people: str = "".join(person_card(m) for m in TEAM)
    return f"""
  <section class="section" id="team" aria-labelledby="team-h">
    <div class="wrap">
      <div class="section__head"><div><h2 id="team-h">{t('Кто будет вести вашу покупку', 'Satın alma sürecinizi kim yürütecek')}</h2><p class="section__note">{t('Один менеджер от первого сообщения до ключей. Пишите ему напрямую.', 'İlk mesajdan anahtar teslimine kadar tek bir danışman. Doğrudan yazabilirsiniz.')}</p></div></div>
      <div class="team">
        <div class="team__people">{people}
        </div>{office_card()}
      </div>
    </div>
  </section>"""


# ---------------------------------------------------------------- cost of the purchase
def cost_lots() -> list[tuple[dict, str]]:
    """3-4 example listings for the cost block: the cheapest, the most popular and houses under construction."""
    picks: list[tuple[dict, str]] = [(min(LOTS, key=lambda x: x["eur"]), t("самая доступная", "en uygun fiyatlı")),
                                     (min(LOTS, key=lambda x: x["pop"]), t("популярная", "en çok ilgi gören"))]
    building: list[dict] = sorted((x for x in LOTS if x["st"] == "build"), key=lambda x: x["pop"])
    for x in building:
        if len(picks) >= 4:
            break
        if all(x["code"] != y["code"] for y, _ in picks):
            picks.append((x, t("строится, рассрочка", "inşaatta, taksitli")))
    return picks


def cost_section() -> str:
    picks = cost_lots()
    default: str = next((x["code"] for x, _ in picks if x["st"] == "build"), picks[0][0]["code"])
    chips: str = "".join(
        f'<button class="chip costcalc__lot" type="button" data-lot="{x["code"]}" data-lot-eur="{x["eur"]}" data-st="{x["st"]}" '
        f'aria-pressed="{"true" if x["code"] == default else "false"}">'
        f'<span>{x["rooms"]}, {DNAME[x["d"]]} <small>{tag}</small></span>{price_span(x["eur"], "num costcalc__price")}</button>'
        for x, tag in picks
    )
    chips += f'<button class="chip costcalc__lot" type="button" data-lot="own" aria-pressed="false"><span>{t("Своя сумма", "Kendi tutarım")}</span></button>'
    return f"""
  <section class="section section--top costsec" id="calc" aria-labelledby="calc-h">
    <div class="wrap costcalc">
      <div class="costcalc__intro">
        <h2 id="calc-h">{t('Сколько стоит покупка на самом деле', 'Satın almanın gerçek maliyeti')}</h2>
        <p class="section__note">{t('Цена квартиры плюс налог и оформление. Без скрытых платежей.', 'Daire fiyatı, üstüne vergi ve işlem masrafları. Gizli ödeme yok.')}</p>
      </div>
      <div class="costcalc__card" id="calc-form">
        <div class="costcalc__lots" role="group" aria-label="{t('Квартира для расчёта', 'Hesaplanacak daire')}">{chips}</div>
        <label class="field costcalc__own" hidden><span>{t('Стоимость квартиры, €', 'Daire fiyatı, €')}</span>
          <input class="input num" name="price" type="number" inputmode="numeric" min="10000" step="1000" value="100000">
        </label>
        <div class="seg costcalc__mode" role="group" aria-label="{t('Как платить', 'Ödeme şekli')}">
          <button type="button" data-mode="cash" aria-pressed="true">{t('Всей суммой', 'Peşin')}</button>
          <button type="button" data-mode="inst" aria-pressed="false">{t('В рассрочку', 'Taksitle')}</button>
        </div>
        <p class="costcalc__ready" hidden>{t('Дом сдан: покупка всей суммой.', 'Bina teslim edildi: satış peşin.')}</p>
        <dl class="receipt" aria-live="polite">
          <div><dt>{t('Квартира', 'Daire')}</dt><dd class="num" data-out="price">—</dd></div>
          <div><dt>{t('Налог на регистрацию права (tapu), 4%', 'Tapu harcı, %4')}<small>{t('часто делят с продавцом пополам', 'çoğu zaman satıcıyla yarı yarıya ödenir')}</small></dt><dd class="num" data-out="tapu">—</dd></div>
          <div><dt>{t('Нотариус, перевод, оценка, страховка, 1–2%', 'Noter, tercüme, ekspertiz, sigorta, %1–2')}</dt><dd class="num" data-out="fees">—</dd></div>
          <div class="receipt__total"><dt>{t('Итого', 'Toplam')}</dt><dd class="num" data-out="total">—</dd></div>
        </dl>
        <div class="plan" hidden>
          <p class="plan__h">{t('Рассрочка от застройщика, пока дом строится', 'İnşaat sürerken müteahhitten taksit')}</p>
          <div class="plan__bar" aria-hidden="true"><span></span><span></span></div>
          <p class="plan__nums">{t('Сейчас 30%', 'Şimdi %30')}: <b class="num" data-out="down">—</b> · {t('До сдачи', 'Teslime kadar')}: <b class="num" data-out="rest">—</b></p>
          <p class="plan__fine">{t('Остаток частями до 36 месяцев. Точный график даёт застройщик, пришлём до брони.', 'Kalan tutar 36 aya kadar taksitle. Kesin ödeme planını müteahhit verir, rezervasyondan önce göndeririz.')}</p>
        </div>
        <a class="btn btn--wa btn--block" data-calc-send href="{WA}">{icon('wa')}{t('Прислать расчёт в WhatsApp', 'Hesabı WhatsApp’tan isteyin')}</a>
        <p class="costcalc__fine">{t('Расчёт примерный, в евро. Подключение воды и света оплачивается по счёту.', 'Hesap yaklaşıktır, euro cinsindendir. Su ve elektrik bağlantısı faturaya göre ödenir.')}</p>
      </div>
    </div>
  </section>"""


# ---------------------------------------------------------------- index.html
def build_index() -> str:
    def cnt(pred) -> int:
        return sum(1 for x in LOTS if pred(x))

    cheapest: dict = min(LOTS, key=lambda x: x["eur"])
    hp = HERO_PHOTO
    place: str = t(hp["place"], hp["place_tr"])
    if hp["author"]:
        hero_caption: str = (
            f'<figcaption class="hero__cap">{place + " · " if place else ""}{t("фото", "fotoğraf")}: '
            f'<a href="{hp["source"]}">{hp["author"]}</a>, <a href="{hp["license_url"]}">{hp["license"]}</a></figcaption>'
        )
    elif place:
        hero_caption = f'<figcaption class="hero__cap">{place}, {t("фото агентства", "ofisin fotoğrafı")}</figcaption>'
    else:
        hero_caption = ""
    hero_w: list[str] = hp["sizes"].split(",")
    hero_file: str = hp["file"]
    hero_srcset: str = ", ".join(f"{asset('img/' + hero_file + '-' + w + '.jpg')} {w}w" for w in hero_w)

    social_links: str = "".join(
        f'<li><a href="{u}" target="_blank" rel="noopener" aria-label="{n}" title="{n}">{icon(i)}</a></li>' for i, n, u in socials()
    )
    hero_social: str = (
        f'<div class="hero__social"><p>{t("Видеообзоры квартир и жизнь в Мерсине", "Daire video turları ve Mersin’de yaşam")}</p>'
        f'<ul aria-label="{t("Мы в соцсетях", "Sosyal medya hesaplarımız")}">{social_links}</ul></div>'
    ) if social_links else ""

    cards = "".join(card(x, hidden=i >= 6) for i, x in enumerate(LOTS))
    cost_html: str = cost_section()

    # Showcase tabs: status, the two districts with the most listings, and the former hero presets
    top_d: list[str] = sorted(DNAME, key=lambda k: -district_stats(k)[0])[:2]
    tabs: list[tuple[str, str, int]] = [
        ("all", t("Все", "Tümü"), N_ALL),
        ("ready", t("Дом сдан", "Teslim edildi"), cnt(lambda x: x["st"] == "ready")),
        ("build", t("Строятся", "İnşaat hâlinde"), cnt(lambda x: x["st"] == "build")),
        *[(f"d:{k}", DNAME[k], district_stats(k)[0]) for k in top_d],
        ("cheap", t(f"До {eur(50000)}", f"{eur(50000)}’ya kadar"), cnt(lambda x: x["eur"] <= 50000)),
        ("vnzh", t("Для ВНЖ", "Oturma izni için"), cnt(lambda x: x["usd"] >= 200000)),
        ("sea", t(f"До 200{NB}м до моря", f"Denize 200{NB}m’ye kadar"), cnt(lambda x: x["sea"] <= 200)),
    ]
    tabs_html: str = "".join(
        f'<button class="chip" type="button" data-tab="{k}" aria-pressed="{"true" if k == "all" else "false"}">{label} <span class="chip__n num">{n}</span></button>'
        for k, label, n in tabs if n
    )

    remote: str = t("Удалённо", "Uzaktan")
    # (title, [(where, done remotely)], text)
    steps: list[tuple[str, list[tuple[str, bool]], str]] = [
        (t("Подбор", "Seçim"), [(remote, True), (t("1–2 дня", "1–2 gün"), True)],
         t("3–5 объектов с видео и расчётом расходов.", "Video ve masraf hesabıyla 3–5 ilan.")),
        (t("Показ", "Gösterim"), [(t("Удалённо или в Мерсине", "Uzaktan veya Mersin’de"), True)],
         t("По видеосвязи с объекта или вживую, несколько объектов за день.", "Daireden görüntülü görüşmeyle ya da yerinde, bir günde birkaç daire.")),
        (t("Бронь и проверка", "Rezervasyon ve kontrol"), [(remote, True)],
         t("Задаток снимает объект с продажи. Адвокат проверяет собственника, долги и разрешение на стройку.",
           "Kaparo daireyi satıştan kaldırır. Avukat malik, borç ve yapı ruhsatını kontrol eder.")),
        (t("Договор и оплата", "Sözleşme ve ödeme"), [(remote, True)],
         t("Договор на русском и турецком. Оплата переводом на счёт продавца или застройщика.",
           "Sözleşme Türkçe ve Rusça hazırlanır. Ödeme, satıcının veya müteahhidin hesabına havaleyle yapılır.")),
        (t("Оформление tapu", "Tapu işlemi"), [(t("В Мерсине или по доверенности", "Mersin’de veya vekâletle"), False)],
         t("Tapu, свидетельство о собственности, выдаёт кадастр. Можно по доверенности.",
           "Tapuyu Tapu Müdürlüğü verir. İşlem vekâletle de yapılabilir.")),
        (t("После покупки", "Satıştan sonra"), [(remote, True)],
         t("Свет, вода, интернет, мебель, арендаторы и документы на ВНЖ.", "Elektrik, su, internet, mobilya, kiracı ve oturma izni evrakları.")),
    ]
    steps_html = "".join(
        f"""<li class="step"><h3>{title}</h3><div class="step__where">{''.join(f'<span class="badge {"badge--sea" if far else "badge--build"}">{w}</span>' for w, far in ws)}</div><p>{p}</p></li>"""
        for title, ws, p in steps
    )

    faq: list[tuple[str, list[str]]] = [
        (t("Можно купить, не прилетая в Турцию?", "Türkiye’ye gelmeden satın alabilir miyim?"),
         [t("Да. Показ по видео, бронь и договор удалённо, tapu по доверенности: её делают у нотариуса с апостилем или в консульстве Турции. Лично нужно только подать на ВНЖ.",
            "Evet. Gösterim videoyla, rezervasyon ve sözleşme uzaktan, tapu işlemi vekâletle yapılır. Vekâletname apostilli olarak noterde ya da Türk konsolosluğunda düzenlenir. Şahsen yalnızca oturma izni başvurusu için gelmeniz gerekir.")]),
        (t("Дают ли ВНЖ за покупку квартиры?", "Daire alarak oturma izni alınabilir mi?"),
         [t("Право подать на ВНЖ даёт квартира от 200 000 $ по официальной оценке. Решает миграционная служба. Часть кварталов закрыта для иностранцев, адрес проверяем до брони.",
            "Resmî değerlemede 200.000 $ ve üzeri olan bir daire, oturma izni başvurusu hakkı verir. Kararı Göç İdaresi verir. Bazı mahalleler yabancılara kapalıdır, adresi rezervasyondan önce kontrol ederiz.")]),
        (t("Как перевести деньги из России?", "Yurt dışından ödeme nasıl yapılır?"),
         [t("Способы зависят от банка и суммы и часто меняются. До брони расскажем, как платят наши клиенты сейчас. Деньги всегда идут на счёт продавца или застройщика.",
            "Yöntemler bankaya ve tutara göre değişir ve sık sık güncellenir. Rezervasyondan önce müşterilerimizin şu anda nasıl ödediğini anlatırız. Para her zaman satıcının veya müteahhidin hesabına gider.")]),
        (t("Что если застройщик не достроит дом?", "Müteahhit binayı bitirmezse ne olur?"),
         [t("До брони проверяем разрешение на стройку и права на землю. В договор вносим срок сдачи и штраф за задержку. Покажем сданные дома застройщика.",
            "Rezervasyondan önce yapı ruhsatını ve arsa haklarını kontrol ederiz. Sözleşmeye teslim tarihini ve gecikme cezasını yazdırırız. Müteahhidin teslim ettiği binaları gösteririz.")]),
    ]
    if AGENCY["fee"]:
        faq.append((t("Сколько стоят ваши услуги?", "Hizmet bedeliniz ne kadar?"), [AGENCY["fee"]]))
    faq_cols = ["", ""]
    for i, (q, ps) in enumerate(faq):
        body = "".join(f"<p>{p}</p>" for p in ps)
        faq_cols[i % 2] += f'<details><summary>{q}{icon("plus")}</summary>{body}</details>'

    lead_direct = f"""
          {tg_btn()}
          <a class="btn btn--ghost-night" href="{PHONE_HREF}">{icon('phone')}{t('Позвонить', 'Arayın')}</a>"""

    flats: str = f"{N_ALL} {flats_word(N_ALL)}"
    hero_sub: str = t(
        f"<b>{flats}</b> от <b>{price_span(cheapest['eur'])}</b>, от {MIN_SEA}{NB}м до моря",
        f"<b>{flats}</b>, fiyatlar <b>{price_span(cheapest['eur'])}</b>’dan başlıyor, denize en yakını{NB}{MIN_SEA}{NB}m",
    )
    title: str = t("EXEN Real Estate: квартиры у моря в Мерсине", "EXEN Real Estate: Mersin’de denize yakın daireler")
    desc: str = t(
        f"Новостройки с рассрочкой и готовые квартиры в Тедже, Томюке, Аяше, Лимонлу и Давултепе. {N_ALL} объектов от {eur(MIN_EUR)}.",
        f"Tece, Tömük, Ayaş, Limonlu ve Davultepe’de taksitli yeni projeler ve hazır daireler. {N_ALL} ilan, {eur(MIN_EUR)}’dan başlayan fiyatlarla.",
    )
    return f"""{head(title, desc)}
<body class="has-fab">
{header('home')}
<main id="main">
  <section class="hero" aria-labelledby="hero-h">
    <div class="wrap hero__grid">
      <div class="hero__text">
        <h1 id="hero-h">{t(f'Квартиры у{NB}моря в{NB}Мерсине', f'Mersin’de denize yakın daireler')}</h1>
        <p class="hero__sub">{hero_sub}</p>
        <span class="hero__line" aria-hidden="true"></span>
        <p class="hero__lead">{t('Покажем каждую по видео до брони. Документы проверяет адвокат, деньги идут только на счёт продавца.', 'Her daireyi rezervasyondan önce videoyla gösteririz. Evrakları avukat kontrol eder, para yalnızca satıcının hesabına gider.')}</p>
        <div class="hero__actions">
          <button class="btn btn--light btn--block" type="button" data-quiz="dialog">{t('Подобрать квартиру за минуту', 'Bir dakikada daire bulun')}</button>
          <a class="btn btn--ghost-night btn--block" href="catalog.html">{t(f'Смотреть все {flats}', f'{N_ALL} dairenin hepsini görün')}</a>
        </div>
        <ul class="hero__assure">
          <li>{icon('check')}{t('Договор на русском и турецком', 'Türkçe ve Rusça sözleşme')}</li>
          <li>{icon('check')}{t('Можно купить, не прилетая', 'Türkiye’ye gelmeden satın alma')}</li>
        </ul>
        {hero_social}
      </div>
      <figure class="hero__photo">
        <picture>
          <source media="(max-width: 959px)" srcset="{asset(f"img/{hp['file']}-m-800.jpg")} 800w, {asset(f"img/{hp['file']}-m-1100.jpg")} 1100w" sizes="100vw">
          <img src="{asset(f"img/{hp['file']}-1280.jpg")}" srcset="{hero_srcset}"
               sizes="(min-width: 960px) 58vw, 100vw" width="{hp['width']}" height="{hp['height']}" fetchpriority="high" decoding="async"
               alt="{t('Побережье Мерсина с высоты: гавань, пляж и жилые кварталы у моря', 'Mersin sahili havadan: liman, plaj ve denize yakın konutlar')}">
        </picture>
        {hero_caption}
      </figure>
    </div>
  </section>

  <section class="section" aria-labelledby="show-h">
    <div class="wrap">
      <div class="section__head">
        <h2 id="show-h">{t('Сейчас в каталоге', 'Şu an portföyde')}</h2>
        <div class="tabs" role="group" aria-label="{t('Показать в подборке', 'Seçkide göster')}">{tabs_html}</div>
      </div>
      <div class="grid" id="showcase" data-lot-src>{cards}</div>
      <p class="section__more"><a class="btn btn--line" href="catalog.html">{t(f'Весь каталог, {N_ALL} {objects_word(N_ALL)}', f'Tüm ilanlar ({N_ALL})')} {icon('chev', 'icon icon--sm')}</a></p>
    </div>
  </section>

{team_section()}

  <section class="navy" id="quiz" aria-labelledby="quiz-h">
    <div class="wrap quizband">
      <div class="quizband__intro">
        <h2 id="quiz-h">{t('Подберём квартиру под вашу цель', 'Hedefinize uygun daireyi bulalım')}</h2>
        <p>{t('5 вопросов. Подходящие квартиры с ценами появятся сразу, без телефона.', '5 soru. Uygun daireler fiyatlarıyla hemen görünür, telefon numarası gerekmez.')}</p>
      </div>
      <div class="quiz quiz--inline" data-quiz-root></div>
    </div>
  </section>

{cost_html}

  <section class="section" id="visit" aria-labelledby="visit-h">
    <div class="wrap">
      <figure class="visit visit--wide">
        <img src="{asset('img/p6-800.jpg')}" srcset="{asset('img/p6-800.jpg')} 800w, {asset('img/p6-1400.jpg')} 1400w" sizes="(min-width: 1280px) 1240px, 100vw"
             width="1400" height="933" loading="lazy" decoding="async" alt="{t('Новые жилые комплексы на побережье Мерсина, вид сверху', 'Mersin sahilinde yeni siteler, havadan görünüm')}">
        <figcaption>
          <h2 id="visit-h">{t('Инвест-тур в Мерсин', 'Mersin’e yatırım turu')}</h2>
          <ul class="visit__list">
            <li>{icon('check', 'icon icon--sm')}{t('Планируем поездку под ваш бюджет и цель', 'Geziyi bütçenize ve hedefinize göre planlıyoruz')}</li>
            <li>{icon('check', 'icon icon--sm')}{t('Показываем отобранные квартиры вживую', 'Seçilen daireleri yerinde gösteriyoruz')}</li>
            <li>{icon('check', 'icon icon--sm')}{t('Консультация по районам, документам и ВНЖ', 'Bölgeler, evraklar ve oturma izni için danışmanlık')}</li>
          </ul>
          <a class="btn btn--light" href="{wa_link(t('Здравствуйте! Хочу приехать в инвест-тур в Мерсин. Расскажите об условиях.', 'Merhaba! Mersin’e yatırım turuna gelmek istiyorum. Koşulları anlatır mısınız?'))}">{icon('wa')}{t('Узнать условия в WhatsApp', 'Koşulları WhatsApp’tan öğrenin')}</a>
        </figcaption>
      </figure>
    </div>
  </section>

  <section class="section" id="steps" aria-labelledby="steps-h">
    <div class="wrap">
      <div class="section__head">
        <div>
          <h2 id="steps-h">{t('Как купить квартиру', 'Daire nasıl satın alınır')}</h2>
          <p class="section__note">{t('Почти всё можно сделать удалённо.', 'Neredeyse her adım uzaktan yapılabilir.')}</p>
        </div>
      </div>
      <ol class="steps">{steps_html}</ol>
    </div>
  </section>

  <section class="section" id="faq" aria-labelledby="faq-h">
    <div class="wrap">
      <div class="section__head"><div><h2 id="faq-h">{t('Частые вопросы', 'Sıkça sorulan sorular')}</h2><p class="section__note">{t('Не нашли ответ?', 'Cevabı bulamadınız mı?')} <a href="{WA}">{t('Спросите в WhatsApp', 'WhatsApp’tan sorun')}</a></p></div></div>
      <div class="faq"><div>{faq_cols[0]}</div><div>{faq_cols[1]}</div></div>
    </div>
  </section>

  <section class="navy" id="lead" aria-labelledby="lead-h">
    <div class="wrap lead">
      <div>
        <h2 id="lead-h">{t('Пришлём 3–5 вариантов под ваш бюджет', 'Bütçenize uygun 3–5 seçenek gönderelim')}</h2>
        <ul class="lead__list">
          <li>{icon('video')}<span>{t('Видео с каждого объекта', 'Her daireden video')}</span></li>
          <li>{icon('doc')}<span>{t('Полная стоимость с налогами', 'Vergiler dahil toplam maliyet')}</span></li>
          <li>{icon('key')}<span>{t('Ответ про ВНЖ', 'Oturma izni hakkında bilgi')}</span></li>
        </ul>
        <div class="lead__direct">{lead_direct}</div>
      </div>
      {lead_form('lead', t('Заявка на подбор', 'Daire seçimi talebi'))}
    </div>
  </section>
</main>
{footer()}"""


# ---------------------------------------------------------------- catalog.html
def build_catalog() -> str:
    chips = (f'<span class="districts__label">{t("Район", "Bölge")}</span><button class="chip" type="button" data-district="all" aria-pressed="true">'
             f'{t("Все районы", "Tüm bölgeler")} <span class="chip__n num">{N_ALL}</span></button>')
    sheet_d = ""
    for k, *_ in reversed(DISTRICTS):
        n: str = DNAME[k]
        c = district_stats(k)[0]
        chips += f'<button class="chip" type="button" data-district="{k}" aria-pressed="false">{n} <span class="chip__n num">{c}</span></button>'
        sheet_d += f'<label class="opt"><input type="checkbox" name="d" value="{k}"><span>{n} <span class="chip__n num">{c}</span></span></label>'
    cards = "".join(card(x, lazy=i > 2) for i, x in enumerate(LOTS[:6]))
    cards += f"""
<aside class="insert" aria-label="{t('Подбор вне каталога', 'Portföy dışı seçim')}">
  <div>
    <h3>{t('Нет подходящего? Подберём из проектов, которых нет на сайте', 'Uygun ilan yok mu? Sitede olmayan projelerden seçelim')}</h3>
    <p>{t('Ответьте на 5 вопросов или напишите в WhatsApp, можно голосовым.', '5 soruyu yanıtlayın ya da WhatsApp’tan yazın, sesli mesaj da olur.')}</p>
  </div>
  <div class="insert__actions">
    <button class="btn btn--ink" type="button" data-quiz>{icon('spark')}{t('Подобрать квартиру', 'Daire bul')}</button>
    <a class="btn btn--wa" href="{WA}">{icon('wa')}WhatsApp</a>
  </div>
</aside>"""
    cards += "".join(card(x) for x in LOTS[6:])

    budget_opts: str = "".join(f'<option value="{v}">{eur(v)}</option>' for v in (40000, 60000, 80000, 120000, 200000))
    sea_opts: str = "".join(f'<option value="{v}">{t(f"до {v} м", f"{v} m’ye kadar")}</option>' for v in (100, 200, 350, 500))
    found: str = f'<span class="num" data-found>{N_ALL}</span> <span data-found-word>{objects_word(N_ALL)}</span>'
    title: str = t("Каталог: квартиры у моря в Мерсине, EXEN Real Estate", "İlanlar: Mersin’de denize yakın daireler, EXEN Real Estate")
    desc: str = t(f"{N_ALL} объектов в Тедже, Томюке, Аяше, Лимонлу и Давултепе: цены, расстояние до моря, статус дома.",
                  f"Tece, Tömük, Ayaş, Limonlu ve Davultepe’de {N_ALL} ilan: fiyatlar, denize uzaklık, bina durumu.")

    return f"""{head(title, desc)}
<body class="has-fab">
{header('catalog')}
<main id="main">
  <div class="wrap">
    <nav class="crumbs" aria-label="{t('Навигация', 'Sayfa yolu')}"><a href="index.html">{t('Главная', 'Ana sayfa')}</a>{icon('chev')}<span aria-current="page">{t('Каталог', 'İlanlar')}</span></nav>
    <div class="pagehead">
      <h1>{t('Квартиры в Мерсине', 'Mersin’de daireler')}</h1>
      <p>{t(f'{found} у моря в пяти районах', f'Beş sahil bölgesinde {found}')}</p>
    </div>
    <div class="districts" id="districts" role="group" aria-label="{t('Районы с запада на восток вдоль моря', 'Sahil boyunca batıdan doğuya bölgeler')}">{chips}</div>
  </div>

  <div class="filterbar">
    <div class="wrap filterbar__row">
      <button class="btn btn--line mfilter" type="button" data-open-filters aria-expanded="false" aria-controls="filters">{icon('filter')}{t('Фильтры', 'Filtreler')} <span data-active-n></span></button>
      <form class="filters" id="filters" aria-label="{t('Фильтры каталога', 'İlan filtreleri')}" onsubmit="return false" autocomplete="off">
        <div class="sheet__head"><h2>{t('Фильтры', 'Filtreler')}</h2><button class="iconbtn iconbtn--show" type="button" data-close-filters aria-label="{t('Закрыть фильтры', 'Filtreleri kapat')}">{icon('close')}</button></div>
        <fieldset class="field sheet__districts"><legend>{t('Район', 'Bölge')}</legend><div class="optset">{sheet_d}</div></fieldset>
        <fieldset class="field field--seg"><legend>{t('Статус дома', 'Bina durumu')}</legend>
          <div class="seg">
            <label><input type="radio" name="st" value="any" checked><span>{t('Любой', 'Tümü')}</span></label>
            <label><input type="radio" name="st" value="ready"><span>{t('Сдан', 'Hazır')}</span></label>
            <label><input type="radio" name="st" value="build"><span>{t('Строится', 'İnşaatta')}</span></label>
          </div>
        </fieldset>
        <fieldset class="field field--seg"><legend>{t('Спальни', 'Yatak odası')}</legend>
          <div class="seg">
            <label><input type="radio" name="beds" value="any" checked><span>{t('Все', 'Tümü')}</span></label>
            <label><input type="radio" name="beds" value="1"><span>1</span></label>
            <label><input type="radio" name="beds" value="2"><span>2</span></label>
            <label><input type="radio" name="beds" value="3"><span>3+</span></label>
          </div>
        </fieldset>
        <label class="field"><span>{t('Бюджет до', 'En fazla bütçe')}</span>
          <select class="select" name="max"><option value="">{t('Любой', 'Fark etmez')}</option>{budget_opts}</select>
        </label>
        <label class="field"><span>{t('До моря', 'Denize uzaklık')}</span>
          <select class="select" name="sea"><option value="">{t('Любое', 'Fark etmez')}</option>{sea_opts}</select>
        </label>
        <label class="field"><span>{t('Сортировка', 'Sıralama')}</span>
          <select class="select" name="sort"><option value="pop">{t('Популярные', 'Popüler')}</option><option value="cheap">{t('Дешевле', 'Önce ucuz')}</option><option value="dear">{t('Дороже', 'Önce pahalı')}</option><option value="ppm">{t('Дешевле за м²', 'm² fiyatı düşük')}</option><option value="sea">{t('Ближе к морю', 'Denize en yakın')}</option></select>
        </label>
        <input type="hidden" name="usdmin" value="">
        <div class="sheet__foot">
          <button class="btn btn--line" type="button" data-reset>{t('Сбросить', 'Sıfırla')}</button>
          <button class="btn btn--ink" type="button" data-close-filters><span>{t(f'Показать {found}', f'<span class="num" data-found>{N_ALL}</span> ilanı göster')}</span></button>
        </div>
      </form>
      <p class="filterbar__count">{t('Найдено', 'Bulunan')}&nbsp;<strong class="num" data-found>{N_ALL}</strong></p>
    </div>
  </div>

  <div class="wrap results">
    <div class="active-row" id="active" aria-live="polite"></div>
    <div class="empty" id="empty">
      <h2>{t('Под эти фильтры ничего нет', 'Bu filtrelere uygun ilan yok')}</h2>
      <p>{t('Уберите один из фильтров. Часть проектов ещё не на сайте: их подберём вручную.', 'Filtrelerden birini kaldırın. Bazı projeler henüz sitede yok, onları sizin için ayrıca seçeriz.')}</p>
      <div class="empty__actions"><button class="btn btn--line" type="button" data-reset>{t('Сбросить фильтры', 'Filtreleri sıfırla')}</button><button class="btn btn--ink" type="button" data-quiz>{t('Подобрать квартиру', 'Daire bul')}</button></div>
    </div>
    <h2 class="sr-only">{t('Объекты', 'İlanlar')}</h2>
    <div class="grid" id="results">{cards}</div>
  </div>
  <div class="scrim" id="scrim" hidden></div>
</main>
{footer()}"""


# ---------------------------------------------------------------- obekt-*.html
def build_object(x: dict) -> str:
    d_name: str = DNAME[x["d"]]
    ppm_e = x["eur"] / x["area"] if x["area"] else None
    m2: str = t("м²", "m²")
    photos = x["photos"]
    n_ph: int = len(photos)
    thumbs = "".join(
        f'<button type="button" data-src="{asset("img/" + p["f"])}" aria-current="{"true" if i == 0 else "false"}" aria-label="{t("Фото", "Fotoğraf")} {i + 1} / {n_ph}">'
        f'<img src="{asset("img/" + p["f"])}" width="{p["w"]}" height="{p["h"]}" alt="" loading="lazy" decoding="async"></button>'
        for i, p in enumerate(photos)
    )
    badge: str = status_badge(x["st"])
    status_word: str = status_text(x["st"])
    cheapest: str = f'<span class="badge badge--sea">{t("Самая низкая цена в каталоге", "Portföydeki en düşük fiyat")}</span>' if x["eur"] == MIN_EUR else ""
    first_line: str = f'<span class="badge badge--sea">{t("Первая линия", "Denize sıfır")}</span>' if x["sea"] <= 100 else ""
    code: str = t("Код", "Kod")

    closer = sorted([l for l in LOTS if l["sea"] < x["sea"]], key=lambda l: l["sea"])
    ticks = ""
    for m in (0, 100, 200, 350, 500, 800):
        hide = " hide-sm" if m == 350 else ""
        ticks += f'<span class="seaview__tick{hide}" style="left:{sea_pos(m) if m else "0%"}"><span class="num">{m} {t("м", "m")}</span></span>'
    others = "".join(
        f'<span class="seaview__lot" style="left:{sea_pos(l["sea"])}" title="{code} {l["code"]}: {l["sea"]} {t("м", "m")}"></span>'
        for l in LOTS if l["code"] != x["code"]
    )
    if not closer:
        sea_note = t(f"Ближе всех к морю из {N_ALL} объектов каталога.", f"Portföydeki {N_ALL} ilan içinde denize en yakın olanı.")
    elif len(closer) == 1:
        c0 = closer[0]
        sea_note = t(f"Ближе к морю только код {c0['code']} ({DNAME[c0['d']]}, {c0['sea']} м).",
                     f"Denize daha yakın olan yalnızca kod {c0['code']} ({DNAME[c0['d']]}, {c0['sea']} m).")
    else:
        sea_note = t(f"Ближе к морю {len(closer)} {objects_word(len(closer))} из {N_ALL}, ближайший в {closer[0]['sea']} м.",
                     f"{N_ALL} ilandan {len(closer)} tanesi denize daha yakın, en yakını {closer[0]['sea']} m.")
    sea_note += t(" Серые точки: другие объекты.", " Gri noktalar diğer ilanlar.")

    def sim_score(o: dict) -> float:
        return abs(math.log(o["eur"] / x["eur"])) * 3 + (0 if o["d"] == x["d"] else 1) + abs(o["sea"] - x["sea"]) / 800

    similar_lots = sorted([o for o in LOTS if o["code"] != x["code"]], key=sim_score)[:3]
    similar = "".join(card(o) for o in similar_lots)

    tapu = x["eur"] * 0.04
    wa_obj: str = wa_link(t(f"Здравствуйте! Интересует объект {x['code']}: {x['t']}.", f"Merhaba! {x['code']} kodlu ilanla ilgileniyorum: {x['t']}."))
    wa_video: str = wa_link(t(f"Здравствуйте! Пришлите, пожалуйста, видеообзор объекта {x['code']}: {x['t']}.",
                              f"Merhaba! {x['code']} kodlu ilanın video turunu gönderebilir misiniz? {x['t']}."))

    limit: str = usd(200000)
    if x["usd"] >= 200000:
        permit = t(f"Подходит для ВНЖ: около {usd(x['usd'])} при пороге {limit}. Окончательно решает официальная оценка, проверим до брони.",
                   f"Oturma iznine uygun: yaklaşık {usd(x['usd'])}, alt sınır {limit}. Son kararı resmî değerleme belirler, rezervasyondan önce kontrol ederiz.")
    else:
        permit = t(f"Для ВНЖ не подходит: нужно от {limit}. Для жизни, отдыха и аренды подходит.",
                   f"Oturma izni için uygun değil: {limit} ve üzeri gerekir. Oturmak, tatil ve kiraya vermek için uygundur.")

    area_dd = f'{x["area"]} {m2}' if x["area"] else t("уточняем", "netleştiriliyor")
    ppm_dd = price_span(ppm_e, "num", f"/{m2}") if ppm_e else "—"
    features = "".join(f"<li>{icon('check')}{f}</li>" for f in x["features"])
    c_d, pmin_d, smin_d = district_stats(x["d"])
    panel_ppm = f'<p class="panel__sub">{price_span(ppm_e, "num", f"/{m2}")}</p>' if ppm_e else ""
    plan_row = (f'<dl class="kv more-facts"><div><dt>{t("Рассрочка", "Taksit")}</dt><dd>{t("от застройщика, график пришлём", "müteahhitten, ödeme planını göndeririz")}</dd></div></dl>'
                if x["st"] == "build" else "")
    p0 = photos[0]
    area_txt: str = f", {x['area']} {m2}" if x["area"] else ""
    fees: str = f"{num(x['eur'] * 0.01)}–{eur(x['eur'] * 0.02)}"
    total: str = f"{num(x['eur'] * 1.05)}–{eur(x['eur'] * 1.06)}"
    district_txt: str = t(
        f"{d_name}, район {DTOWN[x['d']]}, к западу от центра Мерсина. Здесь {c_d} {objects_word(c_d)} от {eur(pmin_d)}.",
        f"{d_name}, {DTOWN[x['d']]} ilçesinde, Mersin merkezinin batısında. Burada {c_d} ilan var, fiyatlar {eur(pmin_d)}’dan başlıyor.",
    )

    meta_area = f'{x["area"]} {m2}, ' if x["area"] else ""
    meta_desc = t(f'{x["rooms"]}, {meta_area}{x["sea"]} м до моря, {status_word.lower()}, {d_name}. {eur(x["eur"])}. Код {x["code"]}.',
                  f'{x["rooms"]}, {meta_area}denize {x["sea"]} m, {status_word.lower()}, {d_name}. {eur(x["eur"])}. Kod {x["code"]}.')
    return f"""{head(f'{x["t"]}, {d_name}: EXEN Real Estate', meta_desc)}
<body class="has-fab">
{header('catalog')}
<main id="main">
  <div class="wrap">
    <nav class="crumbs" aria-label="{t('Навигация', 'Sayfa yolu')}"><a href="index.html">{t('Главная', 'Ana sayfa')}</a>{icon('chev')}<a href="catalog.html">{t('Каталог', 'İlanlar')}</a>{icon('chev')}<a href="catalog.html?d={x['d']}">{d_name}</a>{icon('chev')}<span aria-current="page">{code} {x['code']}</span></nav>
    <div class="obj-head">
      <h1>{x['t']}</h1>
      <div class="obj-head__meta">
        {badge}
        {first_line}
        {cheapest}
        <span>{d_name}, {DTOWN[x['d']]}</span>
        {to_sea(x['sea'])}
      </div>
      <p class="obj-head__price"><strong>{price_span(x['eur'])}</strong> <span class="num">{x['rooms']}{area_txt}</span></p>
    </div>
  </div>
  <nav class="subnav" aria-label="{t('Разделы страницы', 'Sayfa bölümleri')}">
    <div class="wrap"><ul>
      <li><a href="#photos">{t('Фото', 'Fotoğraflar')}</a></li><li><a href="#facts">{t('Характеристики', 'Özellikler')}</a></li><li><a href="#sea">{t('До моря', 'Deniz')}</a></li><li><a href="#cost">{t('Расходы', 'Masraflar')}</a></li><li><a href="#district">{t('Район', 'Bölge')}</a></li><li><a href="#similar">{t('Похожие', 'Benzerleri')}</a></li>
    </ul></div>
  </nav>

  <div class="wrap obj">
    <div class="obj__main">
      <section id="photos" aria-label="{t('Фотографии', 'Fotoğraflar')}">
        <div class="gallery">
          <figure class="gallery__main" tabindex="0" aria-label="{t('Фото объекта. Нажмите, чтобы открыть на весь экран; стрелки листают', 'İlan fotoğrafı. Tam ekran için dokunun, oklarla geçiş yapın')}">
            <img id="gallery-main" src="{asset('img/' + p0['f'])}" width="{p0['w']}" height="{p0['h']}" alt="{x['t']}" fetchpriority="high">
            <button class="gallery__nav gallery__nav--prev" type="button" data-gal="-1" aria-label="{t('Предыдущее фото', 'Önceki fotoğraf')}">{icon('chev')}</button>
            <button class="gallery__nav gallery__nav--next" type="button" data-gal="1" aria-label="{t('Следующее фото', 'Sonraki fotoğraf')}">{icon('chev')}</button>
            <span class="gallery__count num" id="gallery-count">1 / {n_ph}</span>
            <button class="gallery__close" type="button" data-gal-close aria-label="{t('Закрыть фото', 'Fotoğrafı kapat')}">{icon('close')}</button>
          </figure>
          <div class="gallery__thumbs">{thumbs}</div>
          <div class="gallery__bar">
            <a class="textlink" href="{wa_video}">{icon('video', 'icon icon--sm')}{t('Запросить видеообзор', 'Video tur isteyin')}</a>
          </div>
        </div>
      </section>

      <section id="facts" aria-labelledby="facts-h">
        <h2 id="facts-h">{t('Характеристики', 'Özellikler')}</h2>
        <dl class="facts">
          <div><dt>{t('Цена', 'Fiyat')}</dt><dd>{price_span(x['eur'])}</dd></div>
          <div><dt>{t('В долларах', 'Dolar karşılığı')}</dt><dd class="num">≈{NB}{usd(x['usd'])}</dd></div>
          <div><dt>{t('Цена за м²', 'm² fiyatı')}</dt><dd>{ppm_dd}</dd></div>
          <div><dt>{t('Площадь', 'Alan')}</dt><dd class="num">{area_dd}</dd></div>
          <div><dt>{t('Планировка', 'Oda sayısı')}</dt><dd>{x['rooms']}, {beds_text(x['beds'])}</dd></div>
          <div><dt>{t('До моря', 'Denize uzaklık')}</dt><dd class="num">{x['sea']} {t('м', 'm')}</dd></div>
          <div><dt>{t('Статус дома', 'Bina durumu')}</dt><dd>{status_word}</dd></div>
          <div><dt>{t('Район', 'Bölge')}</dt><dd>{d_name}</dd></div>
          <div><dt>{t('Код объекта', 'İlan kodu')}</dt><dd class="num">{x['code']}</dd></div>
        </dl>
        <div class="prose"><p>{x['desc']}</p></div>
        <ul class="feature-list">{features}</ul>
        {plan_row}
      </section>

      <section id="sea" aria-labelledby="sea-h">
        <h2 id="sea-h">{t(f"{x['sea']} м до моря", f"Denize {x['sea']} m")}</h2>
        <div class="seaview">
          <div class="seaview__chart" role="img" aria-label="{t(f'Шкала расстояния до моря: этот объект в {x["sea"]} метрах от моря', f'Denize uzaklık ölçeği: bu ilan denize {x["sea"]} metre')}">
            <span class="seaview__sea">{t('Море', 'Deniz')}</span>
            <span class="seaview__shore"></span>
            {ticks}
            {others}
            <span class="seaview__lot seaview__lot--this" style="left:{sea_pos(x['sea'])}"></span>
            <span class="seaview__label" style="left:{sea_pos(x['sea'])}">{code} {x['code']}, {x['sea']} {t('м', 'm')}</span>
          </div>
          <p>{sea_note}</p>
        </div>
      </section>

      <section id="cost" aria-labelledby="cost-h">
        <h2 id="cost-h">{t('Полная стоимость', 'Toplam maliyet')}</h2>
        <div class="costtable">
          <div class="costbar" aria-hidden="true"><span></span><span></span><span></span></div>
          <div class="costbar__legend"><span><i style="background:var(--shore)"></i>{t('Цена квартиры', 'Daire fiyatı')}</span><span><i style="background:var(--ink)"></i>{t('Налог на tapu', 'Tapu harcı')}</span><span><i style="background:var(--control)"></i>{t('Оформление', 'İşlem masrafları')}</span></div>
          <dl class="kv">
            <div><dt>{t('Цена квартиры', 'Daire fiyatı')}</dt><dd class="num">{eur(x['eur'])}</dd></div>
            <div><dt>{t('Налог на регистрацию права (tapu), 4%', 'Tapu harcı, %4')}</dt><dd class="num">{eur(tapu)}</dd></div>
            <div><dt>{t('Оформление: нотариус, перевод, оценка, страховка, 1–2%', 'İşlem masrafları: noter, tercüme, ekspertiz, sigorta, %1–2')}</dt><dd class="num">{fees}</dd></div>
            <div><dt>{t('Подключение воды и электричества', 'Su ve elektrik bağlantısı')}</dt><dd>{t('разово, по счёту', 'bir kez, faturaya göre')}</dd></div>
            <div class="total"><dt>{t('Итого с расходами', 'Masraflar dahil toplam')}</dt><dd class="num">{total}</dd></div>
          </dl>
          <p class="note">{icon('info')}<span>{permit}</span></p>
        </div>
      </section>

      <section id="district" aria-labelledby="district-h">
        <h2 id="district-h">{d_name}</h2>
        <div class="district-card">
          <div class="prose">
            <p>{district_txt}</p>
          </div>
          <a class="btn btn--line" href="catalog.html?d={x['d']}">{t(f'Все объекты: {d_name}', f'{d_name}: tüm ilanlar')}</a>
        </div>
      </section>

      <section id="similar" aria-labelledby="similar-h">
        <h2 id="similar-h">{t('Похожие квартиры', 'Benzer daireler')}</h2>
        <div class="grid">{similar}</div>
      </section>
    </div>

    <aside class="panel" aria-label="{t('Цена и запись на просмотр', 'Fiyat ve görüntüleme randevusu')}">
      <div class="panel__price">
        <div>
          <strong>{price_span(x['eur'])}</strong>
          {panel_ppm}
        </div>
        {badge}
      </div>
      <div class="panel__facts"><span>{x['rooms']}</span>{f'<span class="num">{x["area"]} {m2}</span>' if x['area'] else ''}{to_sea(x['sea'])}<span class="num">{code} {x['code']}</span></div>
      <h2 class="panel__h">{t('Записаться на просмотр', 'Görüntüleme randevusu alın')}</h2>
      {lead_form('view', t('Запись на просмотр', 'Görüntüleme randevusu'), x)}
      <button class="textlink panel__quiz" type="button" data-quiz>{icon('spark', 'icon icon--sm')}{t('Не то? Подобрать другую квартиру', 'Aradığınız bu değil mi? Başka daire bulun')}</button>
    </aside>
  </div>
</main>
{footer(wa_obj)}"""


# ---------------------------------------------------------------- data.js
def build_data() -> str:
    lots = [
        {"code": x["code"], "t": x["t"], "d": x["d"], "dn": DNAME[x["d"]], "sea": x["sea"], "eur": x["eur"], "usd": x["usd"],
         "beds": x["beds"], "area": x["area"], "st": x["st"], "href": x["href"], "img": asset("img/" + x["img"]), "pop": x["pop"],
         "view": x["view"]}
        for x in LOTS
    ]
    cfg = {"wa": WA_NUM, "tg": TG, "phone": PHONE, "lang": LANG}
    return (
        "/* Generated by _tools/build.py from the catalog. Do not edit by hand. */\n"
        f"window.EXEN = {json.dumps({'cfg': cfg, 'lots': lots}, ensure_ascii=False)};\n"
    )


# ---------------------------------------------------------------- politika / 404
def build_policy() -> str:
    title: str = t("Политика конфиденциальности", "Gizlilik politikası")
    sections: list[tuple[str, str]] = [
        (t("Какие данные мы получаем", "Hangi verileri alıyoruz"),
         t("Сообщение, которое вы сами отправили нам в мессенджер: имя, номер и ответы подбора. Сайт не использует рекламные трекеры и не передаёт данные третьим лицам.",
           "Mesajlaşma uygulamasından bize kendiniz gönderdiğiniz mesaj: adınız, numaranız ve seçim cevaplarınız. Site reklam takip araçları kullanmaz ve verileri üçüncü kişilere aktarmaz.")),
        (t("Зачем", "Ne için"),
         t("Чтобы ответить на заявку: прислать подборку объектов, расчёт расходов и договориться о показе. Рассылок не будет.",
           "Talebinize cevap vermek için: ilan seçkisi ve masraf hesabı göndermek, gösterim ayarlamak. Toplu mesaj gönderilmez.")),
        (t("Где хранятся", "Nerede saklanır"),
         t("Сообщение хранится в переписке с менеджером. Ответы подбора до отправки хранятся только в вашем браузере, их можно удалить, очистив данные сайта.",
           "Mesaj, danışmanla yazışmada saklanır. Seçim cevapları gönderilene kadar yalnızca tarayıcınızda tutulur, site verilerini temizleyerek silebilirsiniz.")),
        (t("Как удалить данные", "Veriler nasıl silinir"),
         t(f'Напишите в WhatsApp <a href="{WA}">{PHONE}</a>, и мы удалим переписку и контакт.',
           f'WhatsApp’tan <a href="{WA}">{PHONE}</a> numarasına yazın, yazışmayı ve kişi kaydını sileriz.')),
        (t("Кто обрабатывает", "Verileri kim işler"), t("EXEN Real Estate, Мерсин, Турция.", "EXEN Real Estate, Mersin, Türkiye.")),
    ]
    body: str = "".join(f"\n  <h2>{h}</h2>\n  <p>{p}</p>" for h, p in sections)
    return f"""{head(f'{title}: EXEN Real Estate', t('Как EXEN Real Estate обрабатывает контакты из заявок на сайте.', 'EXEN Real Estate’in site talepleriyle gelen iletişim bilgilerini nasıl işlediği.'))}
<body>
{header('')}
<main id="main" class="wrap doc">
  <nav class="crumbs" aria-label="{t('Навигация', 'Sayfa yolu')}"><a href="index.html">{t('Главная', 'Ana sayfa')}</a>{icon('chev')}<span aria-current="page">{title}</span></nav>
  <h1>{title}</h1>
  <p class="doc__note">{t('Черновик, согласуется с юристом агентства.', 'Taslak, ofisin avukatıyla netleştiriliyor.')}</p>{body}
</main>
{footer()}"""


def build_404() -> str:
    return f"""{head(t('Страница не найдена: EXEN Real Estate', 'Sayfa bulunamadı: EXEN Real Estate'), t('Такой страницы нет.', 'Böyle bir sayfa yok.'))}
<body>
{header('')}
<main id="main" class="wrap doc doc--center">
  <h1>{t('Такой страницы нет', 'Böyle bir sayfa yok')}</h1>
  <p>{t('Возможно, объект продан или ссылка устарела.', 'İlan satılmış ya da bağlantı eskimiş olabilir.')}</p>
  <div class="doc__actions"><a class="btn btn--ink" href="catalog.html">{t('Весь каталог', 'Tüm ilanlar')}</a><button class="btn btn--line" type="button" data-quiz>{t('Подобрать квартиру', 'Daire bul')}</button></div>
</main>
{footer()}"""


def main() -> None:
    written: int = 0
    for lang, sub in LANG_DIRS.items():
        set_lang(lang)
        out: Path = ROOT / sub
        out.mkdir(exist_ok=True)
        # (Russian name, Turkish name, builder); the pair feeds the language switch
        pages: list[tuple[str, str, object]] = [
            ("index.html", "index.html", build_index),
            ("catalog.html", "catalog.html", build_catalog),
            ("politika.html", "politika.html", build_policy),
        ]
        for x in LOTS:
            pages.append((x["i18n"]["ru"]["href"], x["i18n"]["tr"]["href"], lambda x=x: build_object(x)))
        # GitHub Pages serves only the root 404, so the Turkish pass has none
        if lang == "ru":
            pages.append(("404.html", "index.html", build_404))
        files: dict[str, str] = {"data.js": build_data()}
        for ru_name, tr_name, build in pages:
            PAGE.update(ru=ru_name, tr=tr_name)
            files[ru_name if lang == "ru" else tr_name] = build()
        stale: str = "obekt-*.html" if lang == "ru" else "ilan-*.html"
        for old in out.glob(stale):
            if old.name not in files:
                old.unlink()
        for name, html in files.items():
            (out / name).write_text(html, encoding="utf-8")
        written += len(files)
    print("wrote", written, "files")


if __name__ == "__main__":
    main()
