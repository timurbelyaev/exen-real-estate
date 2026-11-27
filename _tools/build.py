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
# Telegram is not published yet: leave empty and every Telegram link is hidden until it is set.
TG: str = ""
NB: str = " "
USD_RATE_DATE: str = "29.09.2026"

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
        '<span class="badge badge--ready">Готовое</span>' if x["st"] == "ready" else '<span class="badge badge--build">Строится</span>'
    )
    ppm: str = money_span(x["eur"] / x["area"], x["usd"] / x["area"], "lot__ppm num", "/м²") if x["area"] else ""
    area: str = f'<li class="num">{x["area"]} м²</li>' if x["area"] else ""
    plan: str = '<p class="lot__plan">Рассрочка от застройщика, условия пришлём</p>' if x["st"] == "build" else ""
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
<meta property="og:image" content="img/hero-cy3-1280.jpg">
<meta property="og:locale" content="ru_RU">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="icon" href="favicon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="preload" href="fonts/files/jost-cyrillic-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/files/golos-text-cyrillic-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="fonts/fonts.css">
<link rel="stylesheet" href="styles.css">
</head>"""


def header(active: str) -> str:
    items = [
        ("catalog", "catalog.html", "Каталог"),
        ("coast", "index.html#coast", "Районы"),
        ("quiz", "index.html#quiz", "Подбор"),
        ("calc", "index.html#calc", "Рассрочка"),
        ("steps", "index.html#steps", "Как купить"),
        ("faq", "index.html#faq", "Вопросы"),
    ]
    links = "".join(
        f'<a href="{h}"{" aria-current=\"page\"" if k == active else ""}>{t}</a>' for k, h, t in items
    )
    return f"""
<a class="skip" href="#main">К содержанию</a>
<header class="header">
  <div class="wrap header__row">
    <a class="logo" href="index.html" aria-label="EXEN Real Estate, на главную"><img src="img/exen-d.png" width="1021" height="219" alt="EXEN"></a>
    <nav class="nav" id="site-nav" aria-label="Основное меню">{links}<a class="nav__wa" href="{WA}">{icon('wa')}Написать в WhatsApp</a></nav>
    <div class="header__tools">
      <div class="seg" role="group" aria-label="Валюта цен">
        <button type="button" data-cur="eur" aria-pressed="true">€</button>
        <button type="button" data-cur="usd" aria-pressed="false">$</button>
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
  <button type="button" data-quiz>{icon('spark')}<span>Подбор</span></button>
  <a href="{WA}" class="dock__wa">{icon('wa')}<span>WhatsApp</span></a>
  <a href="{PHONE_HREF}">{icon('phone')}<span>Звонок</span></a>
</nav>"""


def footer(with_dock: str | None = "home") -> str:
    dl = "".join(
        f'<li><a href="catalog.html?d={k}">{n}, {sum(1 for x in LOTS if x["d"] == k)}</a></li>' for k, n, _ in DISTRICTS
    )
    tg_li = f'<li><a href="{TG}">Telegram</a></li>' if TG else ""
    return f"""
<footer class="footer">
  <div class="wrap footer__grid">
    <div>
      <img src="img/exen-w.png" width="1021" height="219" alt="EXEN Real Estate">
      <p class="footer__about">Агентство недвижимости в Мерсине: новостройки и готовые квартиры у моря, рассрочка от застройщика.</p>
    </div>
    <div>
      <p class="footer__h">Районы</p>
      <ul>{dl}</ul>
    </div>
    <div>
      <p class="footer__h">Покупателю</p>
      <ul>
        <li><a href="catalog.html">Каталог, {N_ALL} {objects_word(N_ALL)}</a></li>
        <li><a href="index.html#quiz">Подбор за минуту</a></li>
        <li><a href="index.html#calc">Рассрочка и расходы</a></li>
        <li><a href="index.html#steps">Как проходит покупка</a></li>
        <li><a href="index.html#faq">Вопросы и ответы</a></li>
      </ul>
    </div>
    <div>
      <p class="footer__h">Офис в Мерсине</p>
      <ul>
        <li><a href="{PHONE_HREF}" class="num">{PHONE}</a></li>
        <li><a href="{WA}">WhatsApp</a></li>
        {tg_li}
        <li><span class="ph">[АДРЕС ОФИСА]</span></li>
        <li><span class="ph">[ЧАСЫ РАБОТЫ]</span></li>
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


def lead_form(kind: str, title: str, button: str, lot: dict | None = None) -> str:
    """A form that validates locally and then hands the request to WhatsApp (no backend yet)."""
    lot_attr = f' data-lot="{lot["code"]}"' if lot else ""
    goal = ""
    if kind == "lead":
        goal = """
        <fieldset class="field"><legend>Для чего покупаете</legend>
          <div class="optset">
            <label class="opt"><input type="radio" name="goal" value="Для жизни" checked><span>Для жизни</span></label>
            <label class="opt"><input type="radio" name="goal" value="Сдавать в аренду"><span>Сдавать в аренду</span></label>
            <label class="opt"><input type="radio" name="goal" value="Для ВНЖ"><span>Для ВНЖ</span></label>
            <label class="opt"><input type="radio" name="goal" value="Пока не знаю"><span>Пока не знаю</span></label>
          </div>
        </fieldset>"""
    return f"""
      <form class="form" id="{kind}-form" data-lead="{kind}"{lot_attr} novalidate aria-label="{title}">
        {goal}
        <div class="form__row">
          <label class="field"><span>Имя</span><input class="input" name="name" autocomplete="given-name" required></label>
          <label class="field"><span>Телефон</span><input class="input num" name="phone" type="tel" inputmode="tel" autocomplete="tel" placeholder="+7 900 000-00-00" required></label>
        </div>
        <fieldset class="field"><legend>Куда ответить</legend>
          <div class="optset">
            <label class="opt"><input type="radio" name="ch" value="WhatsApp" checked><span>{icon('wa', 'icon icon--sm')}WhatsApp</span></label>
            <label class="opt"><input type="radio" name="ch" value="Telegram"><span>{icon('tg', 'icon icon--sm')}Telegram</span></label>
            <label class="opt"><input type="radio" name="ch" value="Звонок"><span>{icon('phone', 'icon icon--sm')}Звонок</span></label>
          </div>
        </fieldset>
        <p class="form__err" role="alert"></p>
        <button class="btn btn--ink btn--block" type="submit">{button}</button>
        <div class="form__done" tabindex="-1" role="status">
          <p><b>Заявка готова.</b> Отправьте её менеджеру одним нажатием, текст уже заполнен.</p>
          <a class="btn btn--wa btn--block" data-wa-send href="{WA}">{icon('wa')}Отправить в WhatsApp</a>
        </div>
        <p class="form__fine">Номер нужен только для ответа, рассылок не будет. <a href="politika.html">Политика конфиденциальности</a></p>
      </form>"""


# ---------------------------------------------------------------- index.html
def build_index() -> str:
    opts_d = "".join(f'<option value="{k}">{n}, {district_stats(k)[0]}</option>' for k, n, _ in DISTRICTS)

    def cnt(pred) -> int:
        return sum(1 for x in LOTS if pred(x))

    presets = [
        ("catalog.html?max=50000", "До 50 000 €", cnt(lambda x: x["eur"] <= 50000)),
        ("catalog.html?sea=100", "До 100 м до моря", cnt(lambda x: x["sea"] <= 100)),
        ("catalog.html?st=ready", "Готовые", cnt(lambda x: x["st"] == "ready")),
        ("catalog.html?st=build", "Строятся, рассрочка", cnt(lambda x: x["st"] == "build")),
        ("catalog.html?usdmin=200000", "От 200 000 $ для ВНЖ", cnt(lambda x: x["usd"] >= 200000)),
    ]
    preset_html = "".join(
        f'<a class="chip chip--glass" href="{h}">{t} <span class="chip__n num">{n}</span></a>' for h, t, n in presets
    )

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
    build_lots = sorted([x for x in LOTS if x["st"] == "build"], key=lambda x: x["eur"])
    lot_opts = "".join(
        f'<option value="{x["eur"]}"{" selected" if x["code"] == "1011" else ""}>{x["t"]}, {eur(x["eur"])}</option>'
        for x in build_lots
    )

    services = [
        ("Подбор под задачу", "Жить, сдавать или оформить ВНЖ: под каждую цель свои районы и дома. Присылаем 3–5 вариантов с видео и расчётом расходов."),
        ("Онлайн-показ", "Показываем квартиру по видеосвязи: вид из окна, подъезд, двор, дорога до моря. Можно задать любой вопрос по ходу."),
        ("Рассрочка от застройщика", "Подбираем проекты с первым взносом от 15 000 € и сроком до 36 месяцев. Считаем график до брони."),
        ("Сопровождение сделки", "Проверка документов с адвокатом, договор на русском и турецком, оформление tapu лично или по доверенности."),
        ("После покупки", "Подключение воды и света, мебель, сдача в аренду, документы на ВНЖ."),
    ]
    services_html = "".join(f"<div><dt>{t}</dt><dd>{d}</dd></div>" for t, d in services)

    steps = [
        ("Подбор", ["Удалённо", "1–2 дня"], "Присылаем 3–5 объектов с видео и расчётом расходов. Обсуждаем в WhatsApp, Telegram или по видеосвязи, когда вам удобно."),
        ("Показ", ["Удалённо или в Мерсине"], "Онлайн-показ по видеосвязи прямо с объекта. Если прилетаете, показываем несколько объектов за день."),
        ("Бронь и проверка", ["Удалённо"], "Задаток снимает объект с продажи. Адвокат проверяет по tapu собственника, долги и аресты, у новостройки ещё разрешение на строительство."),
        ("Договор и оплата", ["Удалённо"], "Договор на русском и турецком. Деньги идут банковским переводом на счёт продавца или застройщика."),
        ("Оформление tapu", ["В Мерсине или по доверенности"], "Свидетельство о собственности выдаёт кадастровое управление. Можно оформить по нотариальной доверенности с апостилем."),
        ("После покупки", ["Удалённо"], "Переоформляем свет и воду, подключаем интернет, помогаем с мебелью и арендаторами. Готовим документы на ВНЖ."),
    ]
    steps_html = "".join(
        f"""<li class="step"><h3>{t}</h3><div class="step__where">{''.join(f'<span class="badge {"badge--sea" if "Удал" in w else "badge--build"}">{w}</span>' for w in ws)}</div><p>{p}</p></li>"""
        for t, ws, p in steps
    )

    faq = [
        ("Можно купить квартиру, не прилетая в Турцию?", ["Да. Квартиру выбираете по онлайн-показу, бронь и договор подписываем удалённо, а tapu оформляем по доверенности. Доверенность делают у нотариуса в вашей стране с апостилем или в консульстве Турции.", "Прилететь придётся, если нужен ВНЖ: заявление подают лично."]),
        ("Дадут ли ВНЖ, если купить квартиру?", ["Покупка жилья даёт право подать на ВНЖ, если стоимость по официальной оценке от 200 000 $. Решение принимает миграционная служба, гарантировать его не может никто.", "В части кварталов квота на иностранцев исчерпана. Адрес проверяем до брони."]),
        ("Как перевести деньги из России?", ["Рабочие способы зависят от банка и суммы и меняются несколько раз в год. До брони расскажем, как платят наши клиенты сейчас.", "Платёж всегда идёт на счёт продавца или застройщика."]),
        ("Что если застройщик не достроит дом?", ["Перед бронью проверяем разрешение на строительство и права на землю, в договор вносим срок сдачи и штраф за задержку. Расскажем о сданных домах застройщика и покажем их."]),
        ("Квартира будет как на фото?", ["Перед бронью выйдем на видеосвязь с объекта и покажем то, что попросите: вид из окна, подъезд, соседний участок, дорогу до моря."]),
        ("Сколько стоят ваши услуги?", ["Стоимость называем до первого показа и фиксируем письменно. <span class=\"ph\">[условия оплаты услуг агентства]</span>"]),
    ]
    faq_cols = ["", ""]
    for i, (q, ps) in enumerate(faq):
        body = "".join(f"<p>{p}</p>" for p in ps)
        faq_cols[i % 2] += f'<details><summary>{q}{icon("plus")}</summary>{body}</details>'

    lead_direct = f"""
          {tg_btn()}
          <a class="btn btn--wa" href="{WA}">{icon('wa')}WhatsApp</a>
          <a class="btn btn--line" href="{PHONE_HREF}">{icon('phone')}Позвонить</a>"""

    return f"""{head('EXEN Real Estate: квартиры у моря в Мерсине', f'Новостройки с рассрочкой и готовые квартиры в Тедже, Томюке, Аяше, Лимонлу и Давултепе. {N_ALL} объектов от {eur(MIN_EUR)}.')}
<body class="has-dock">
{header('home')}
<main id="main">
  <section class="hero">
    <picture class="hero__bg">
      <source media="(max-width: 760px)" srcset="img/hero-cy3-800.jpg">
      <img src="img/hero-cy3-1280.jpg" width="1280" height="720" alt="" fetchpriority="high">
    </picture>
    <div class="wrap hero__in">
      <h1>Квартиры у моря в Мерсине<span class="sr-only">: </span> <span>{N_ALL} объектов от {num(MIN_EUR)}{NB}€</span></h1>
      <p class="hero__lead">Новостройки с рассрочкой от застройщика и готовые квартиры в пяти районах побережья. Показываем по видео и считаем все расходы до задатка.</p>
      <form class="search" id="home-search" action="catalog.html" method="get" aria-label="Поиск по каталогу">
        <label class="field"><span>Район</span>
          <select class="select" name="d"><option value="">Все районы, {N_ALL}</option>{opts_d}</select>
        </label>
        <label class="field"><span>Бюджет до</span>
          <select class="select" name="max"><option value="">Любой</option><option value="50000">50 000 €</option><option value="75000">75 000 €</option><option value="120000">120 000 €</option><option value="200000">200 000 €</option></select>
        </label>
        <label class="field field--st"><span>Статус дома</span>
          <select class="select" name="st"><option value="">Любой</option><option value="ready">Готовое</option><option value="build">Строится</option></select>
        </label>
        <button class="btn btn--ink" type="submit">Показать <span class="num" data-count>{N_ALL}</span></button>
      </form>
      <div class="hero__row">
        <div class="presets" aria-label="Быстрые подборки">{preset_html}</div>
        <button class="hero__quiz" type="button" data-quiz>{icon('spark')}<span>Не знаете, что выбрать? <b>Подбор за минуту</b></span></button>
      </div>
    </div>
  </section>

  <ul class="wrap assure" aria-label="Как мы работаем">
    <li>{icon('video')}<span>Показываем квартиру по видеосвязи до брони</span></li>
    <li>{icon('shield')}<span>Адвокат проверяет tapu, долги и разрешения</span></li>
    <li>{icon('bank')}<span>Платёж идёт на счёт продавца или застройщика</span></li>
    <li>{icon('doc')}<span>Договор на русском и турецком</span></li>
  </ul>

  <section class="coast" id="coast" aria-labelledby="coast-h">
    <div class="wrap">
      <div class="coast__head">
        <h2 id="coast-h">Пять районов вдоль моря</h2>
        <p>Схема побережья от Мерсина на запад, не в масштабе. Нажмите на район, чтобы открыть его объекты.</p>
      </div>
      <div class="coast__map">
{stations}
      </div>
    </div>
  </section>

  <section class="section" aria-labelledby="show-h">
    <div class="wrap">
      <div class="section__head">
        <div>
          <h2 id="show-h">Сейчас в каталоге</h2>
          <p class="section__note">Код объекта можно отправить менеджеру в мессенджер, он сразу поймёт, о какой квартире речь.</p>
        </div>
        <div class="tabs" role="group" aria-label="Показать в подборке">
          <button class="chip" type="button" data-tab="all" aria-pressed="true">Все <span class="chip__n num">{N_ALL}</span></button>
          <button class="chip" type="button" data-tab="ready" aria-pressed="false">Готовые <span class="chip__n num">{cnt(lambda x: x['st'] == 'ready')}</span></button>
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
        <h2 id="quiz-h">Шесть вопросов вместо вечера в каталоге</h2>
        <p>Расскажите, для чего и за сколько покупаете. Сверим ответы с каталогом и проектами застройщиков, которых ещё нет на сайте.</p>
        <ul class="quizband__list">
          <li>{icon('check')}<span>3–5 вариантов под ваш бюджет, с минусами каждого</span></li>
          <li>{icon('check')}<span>Расчёт полной стоимости: цена, налог на tapu, оформление</span></li>
          <li>{icon('check')}<span>Ответ про ВНЖ: подходит ли квартира по цене</span></li>
        </ul>
        <figure class="quizband__photo"><img src="img/i3-800.jpg" width="800" height="1422" loading="lazy" decoding="async" alt="Жилые комплексы у моря в Мерсине"></figure>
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
          <h3>Приезжайте посмотреть вживую</h3>
          <p>Встретим в Мерсине, покажем несколько объектов за день и район вокруг.</p>
          <a class="btn btn--light" href="{wa_link('Здравствуйте! Хочу приехать на просмотр в Мерсин.')}">{icon('wa')}Договориться о поездке</a>
        </figcaption>
      </figure>
    </div>
  </section>

  <section class="ink" id="calc" aria-labelledby="calc-h">
    <div class="wrap calc">
      <div class="calc__intro">
        <h2 id="calc-h">Сколько платить в месяц и сколько стоит покупка целиком</h2>
        <p>Рассрочку дают застройщики на время стройки, условия у каждого свои. Мы подбираем проекты с первым взносом от 15{NB}000{NB}€ и сроком до 36 месяцев.</p>
        <form class="calc__form" id="calc-form" onsubmit="return false">
          <label class="field"><span>Объект в рассрочку</span>
            <select class="select" name="lot"><option value="">Своя сумма</option>{lot_opts}</select>
          </label>
          <label class="field"><span>Стоимость квартиры, €</span>
            <input class="input num" name="price" type="number" inputmode="numeric" min="10000" step="1000" value="120000">
          </label>
          <div class="calc__row">
            <fieldset class="field"><legend>Первый взнос</legend>
              <div class="seg">
                <label><input type="radio" name="down" value="30" checked><span>30%</span></label>
                <label><input type="radio" name="down" value="40"><span>40%</span></label>
                <label><input type="radio" name="down" value="50"><span>50%</span></label>
              </div>
            </fieldset>
            <fieldset class="field"><legend>Срок рассрочки</legend>
              <div class="seg">
                <label><input type="radio" name="term" value="12"><span>12 мес.</span></label>
                <label><input type="radio" name="term" value="24" checked><span>24 мес.</span></label>
                <label><input type="radio" name="term" value="36"><span>36 мес.</span></label>
              </div>
            </fieldset>
          </div>
        </form>
      </div>
      <div class="calc__out" aria-live="polite">
        <div class="calc__monthly"><span>Платёж в месяц, <span data-out="months">24</span> мес.</span><strong class="num" data-out="monthly">3 500 €</strong></div>
        <div class="paybar">
          <div class="paybar__track"><span class="paybar__tick" style="--p:30%"></span></div>
          <div class="paybar__legend"><span>Первый взнос <b class="num" data-out="down">36 000 €</b></span><span>Остаток до сдачи дома <b class="num" data-out="rest">84 000 €</b></span></div>
        </div>
        <dl class="costs">
          <div><dt>Налог на регистрацию права (tapu), 4%</dt><dd class="num" data-out="tapu">4 800 €</dd></div>
          <div><dt>Оценка, перевод, нотариус, страховка DASK, около 1–2%</dt><dd class="num" data-out="fees">1 200–2 400 €</dd></div>
          <div><dt>Aidat, обслуживание комплекса</dt><dd>зависит от комплекса</dd></div>
          <div class="total"><dt>Итого с расходами</dt><dd class="num" data-out="total">126 000–127 200 €</dd></div>
        </dl>
        <div class="calc__actions">
          <a class="btn btn--light" data-calc-send href="{WA}">{icon('wa')}Получить график в WhatsApp</a>
          <button class="btn btn--ghost-night" type="button" data-quiz>Подобрать объект</button>
        </div>
        <p class="calc__fine">Расчёт ориентировочный. Налог 4% часто делят пополам с продавцом, это записывают в договор.</p>
      </div>
    </div>
  </section>

  <section class="section" id="steps" aria-labelledby="steps-h">
    <div class="wrap">
      <div class="section__head">
        <div>
          <h2 id="steps-h">Как проходит покупка</h2>
          <p class="section__note">Почти весь путь можно пройти из дома. Прилететь придётся, если хотите увидеть квартиру своими глазами или подаёте на ВНЖ.</p>
        </div>
        <button class="textlink" type="button" data-quiz>Начать с подбора {icon('chev', 'icon icon--sm')}</button>
      </div>
      <ol class="steps">{steps_html}</ol>
    </div>
  </section>

  <section class="section" id="team" aria-labelledby="trust-h">
    <div class="wrap trust">
      <div>
        <div class="section__head"><div><h2 id="trust-h">Кто ведёт вашу сделку</h2><p class="section__note">Один менеджер от первой переписки до ключей, адвокат проверяет документы до задатка.</p></div></div>
        <div class="people">
          <div class="person"><div class="person__photo">[ФОТО 4:5]</div><h3><span class="ph">[ИМЯ]</span></h3><p><span class="ph">[роль, районы, языки]</span></p></div>
          <div class="person"><div class="person__photo">[ФОТО 4:5]</div><h3><span class="ph">[ИМЯ]</span></h3><p><span class="ph">[роль, районы, языки]</span></p></div>
          <div class="person"><div class="person__photo">[ФОТО 4:5]</div><h3><span class="ph">[ИМЯ]</span></h3><p><span class="ph">[адвокат-партнёр]</span></p></div>
        </div>
      </div>
      <div class="passport">
        <h3>Паспорт агентства</h3>
        <dl class="kv">
          <div><dt>Лицензия</dt><dd>Taşınmaz Ticareti Yetki Belgesi <span class="ph">[№]</span></dd></div>
          <div><dt>Офис</dt><dd><span class="ph">[АДРЕС ОФИСА]</span>, Мерсин</dd></div>
          <div><dt>Часы работы</dt><dd><span class="ph">[ЧАСЫ РАБОТЫ]</span></dd></div>
          <div><dt>В Мерсине с</dt><dd><span class="ph">[ГОД]</span></dd></div>
          <div><dt>Закрытых сделок</dt><dd><span class="ph">[N]</span></dd></div>
          <div><dt>Отзывы Google</dt><dd><span class="ph">[X,X из 5, N отзывов]</span></dd></div>
          <div><dt>Телефон и WhatsApp</dt><dd><a href="{PHONE_HREF}" class="num">{PHONE}</a></dd></div>
        </dl>
      </div>
    </div>
  </section>

  <section class="section" id="faq" aria-labelledby="faq-h">
    <div class="wrap">
      <div class="section__head"><div><h2 id="faq-h">Что спрашивают перед покупкой</h2><p class="section__note">Не нашли свой вопрос? Напишите в WhatsApp, ответим в рабочее время.</p></div></div>
      <div class="faq"><div>{faq_cols[0]}</div><div>{faq_cols[1]}</div></div>
    </div>
  </section>

  <section class="navy" id="lead" aria-labelledby="lead-h">
    <div class="wrap lead">
      <div>
        <h2 id="lead-h">Дом в Мерсине ближе, чем кажется</h2>
        <p class="lead__sub">Оставьте контакт, и мы пришлём 3–5 вариантов под ваш бюджет.</p>
        <ul class="lead__list">
          <li>{icon('video')}<span>С видео с объекта и минусами каждого варианта.</span></li>
          <li>{icon('doc')}<span>С расчётом полной стоимости: цена, налог на tapu, оформление, мебель.</span></li>
          <li>{icon('key')}<span>С ответом про ВНЖ: проходит ли квартира по цене и открыт ли квартал для иностранцев.</span></li>
        </ul>
        <div class="lead__direct">{lead_direct}</div>
      </div>
      {lead_form('lead', 'Заявка на подбор', 'Получить подборку')}
    </div>
  </section>
</main>
{footer('home')}"""


# ---------------------------------------------------------------- catalog.html
def build_catalog() -> str:
    chips = f'<span class="districts__label">Вдоль моря</span><button class="chip" type="button" data-district="all" aria-pressed="true">Все районы <span class="chip__n num">{N_ALL}</span></button>'
    sheet_d = ""
    for k, n, _ in reversed(DISTRICTS):
        c = district_stats(k)[0]
        chips += f'<button class="chip" type="button" data-district="{k}" aria-pressed="false">{n} <span class="chip__n num">{c}</span></button>'
        sheet_d += f'<label class="opt"><input type="checkbox" name="d" value="{k}"><span>{n} <span class="chip__n num">{c}</span></span></label>'
    cards = "".join(card(x, lazy=i > 2) for i, x in enumerate(LOTS[:6]))
    cards += f"""
<aside class="insert" aria-label="Подбор вне каталога">
  <div>
    <h3>Не нашли подходящее? Пришлём проекты, которых ещё нет на сайте</h3>
    <p>Ответьте на шесть вопросов, и мы сверим бюджет и цель с проектами застройщиков. Или напишите сразу, можно голосовым сообщением.</p>
  </div>
  <div class="insert__actions">
    <button class="btn btn--ink" type="button" data-quiz>{icon('spark')}Подбор за минуту</button>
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
      <p><span class="num" data-found>{N_ALL}</span> <span data-found-word>{objects_word(N_ALL)}</span> из {N_ALL}, цены в евро</p>
    </div>
    <div class="districts" role="group" aria-label="Районы с запада на восток вдоль моря">{chips}</div>
  </div>

  <div class="filterbar">
    <div class="wrap filterbar__row">
      <button class="btn btn--line mfilter" type="button" data-open-filters aria-expanded="false" aria-controls="filters">{icon('filter')}Фильтры <span data-active-n></span></button>
      <form class="filters" id="filters" aria-label="Фильтры каталога" onsubmit="return false">
        <div class="sheet__head"><h2>Фильтры</h2><button class="iconbtn iconbtn--show" type="button" data-close-filters aria-label="Закрыть фильтры">{icon('close')}</button></div>
        <fieldset class="field sheet__districts"><legend>Район</legend><div class="optset">{sheet_d}</div></fieldset>
        <fieldset class="field field--seg"><legend>Статус дома</legend>
          <div class="seg">
            <label><input type="radio" name="st" value="any" checked><span>Любой</span></label>
            <label><input type="radio" name="st" value="ready"><span>Готовое</span></label>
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
          <select class="select" name="max"><option value="">Любой</option><option value="50000">50 000 €</option><option value="75000">75 000 €</option><option value="120000">120 000 €</option><option value="200000">200 000 €</option></select>
        </label>
        <label class="field"><span>До моря</span>
          <select class="select" name="sea"><option value="">Любое расстояние</option><option value="100">до 100 м</option><option value="200">до 200 м</option><option value="350">до 350 м</option><option value="500">до 500 м</option></select>
        </label>
        <label class="field"><span>Сортировка</span>
          <select class="select" name="sort"><option value="pop">Сначала популярные</option><option value="cheap">Сначала дешевле</option><option value="dear">Сначала дороже</option><option value="ppm">По цене за м²</option><option value="sea">Ближе к морю</option></select>
        </label>
        <input type="hidden" name="usdmin" value="">
        <div class="sheet__foot">
          <button class="btn btn--line" type="button" data-reset>Сбросить</button>
          <button class="btn btn--ink" type="button" data-close-filters>Показать <span class="num" data-found>{N_ALL}</span>&nbsp;<span data-found-word>{objects_word(N_ALL)}</span></button>
        </div>
      </form>
      <p class="filterbar__count">Найдено&nbsp;<strong class="num" data-found>{N_ALL}</strong></p>
    </div>
  </div>

  <div class="wrap results">
    <div class="active-row" id="active" aria-live="polite"></div>
    <div class="empty" id="empty">
      <h2>По этим условиям объектов нет</h2>
      <p>Уберите фильтр расстояния до моря или увеличьте бюджет. Или пройдите подбор: часть проектов ещё не опубликована.</p>
      <div class="empty__actions"><button class="btn btn--line" type="button" data-reset>Сбросить фильтры</button><button class="btn btn--ink" type="button" data-quiz>Подбор за минуту</button></div>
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
    status_badge: str = '<span class="badge badge--ready">Готовое</span>' if x["st"] == "ready" else '<span class="badge badge--build">Строится</span>'
    status_word: str = "Готовое" if x["st"] == "ready" else "Строится"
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
    sea_note += f" Серые точки: остальные {N_ALL - 1} {objects_word(N_ALL - 1)} каталога."

    def sim_score(o: dict) -> float:
        return abs(math.log(o["eur"] / x["eur"])) * 3 + (0 if o["d"] == x["d"] else 1) + abs(o["sea"] - x["sea"]) / 800

    similar_lots = sorted([o for o in LOTS if o["code"] != x["code"]], key=sim_score)[:3]
    similar = "".join(card(o) for o in similar_lots)

    tapu = x["eur"] * 0.04
    msg: str = f"Здравствуйте! Интересует объект {x['code']}: {x['t']}."
    wa_obj: str = wa_link(msg)
    wa_video: str = wa_link(f"Здравствуйте! Пришлите, пожалуйста, видеообзор объекта {x['code']}: {x['t']}.")

    if x["usd"] >= 200000:
        permit = f"ВНЖ: цена в каталоге около {num(x['usd'])}{NB}$, это выше порога 200{NB}000{NB}$. Решают официальная оценка и квота квартала для иностранцев, адрес проверим до брони."
    else:
        permit = f"ВНЖ: цена около {num(x['usd'])}{NB}$, это ниже порога 200{NB}000{NB}$ для ВНЖ через покупку жилья. Подойдёт для жизни, отдыха и аренды."

    area_dd = f'{x["area"]} м²' if x["area"] else '<span class="ph">[площадь]</span>'
    ppm_dd = money_span(ppm_e, ppm_u, "num", "/м²") if ppm_e else "—"
    beds_word = plural(x["beds"], "спальня", "спальни", "спален")
    features = "".join(f"<li>{icon('check')}{f}</li>" for f in x["features"])
    c_d, pmin_d, smin_d = district_stats(x["d"])
    panel_ppm = f'<p class="panel__sub">{money_span(ppm_e, ppm_u, "num", "/м²")}, курс USD на {USD_RATE_DATE}</p>' if ppm_e else f'<p class="panel__sub">Курс USD на {USD_RATE_DATE}</p>'
    plan_row = '<div><dt>Рассрочка</dt><dd>от застройщика, график пришлём</dd></div>' if x["st"] == "build" else ""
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
        <span>{d_name}, {DTOWN[x['d']]}</span>
        {to_sea(x['sea'])}
        <span class="num">Код {x['code']}</span>
      </div>
    </div>
  </div>
  <nav class="subnav" aria-label="Разделы страницы">
    <div class="wrap"><ul>
      <li><a href="#photos">Фото</a></li><li><a href="#facts">Характеристики</a></li><li><a href="#sea">До моря</a></li><li><a href="#cost">Стоимость покупки</a></li><li><a href="#district">Район</a></li><li><a href="#similar">Похожие</a></li>
    </ul></div>
  </nav>

  <div class="wrap obj">
    <div class="obj__main">
      <section id="photos" aria-label="Фотографии">
        <div class="gallery">
          <figure class="gallery__main" tabindex="0" aria-label="Фото объекта, стрелки влево и вправо листают">
            <img id="gallery-main" src="img/{p0['f']}" width="{p0['w']}" height="{p0['h']}" alt="{x['t']}" fetchpriority="high">
            <button class="gallery__nav gallery__nav--prev" type="button" data-gal="-1" aria-label="Предыдущее фото">{icon('chev')}</button>
            <button class="gallery__nav gallery__nav--next" type="button" data-gal="1" aria-label="Следующее фото">{icon('chev')}</button>
            <span class="gallery__count num" id="gallery-count">1 / {n_ph}</span>
          </figure>
          <div class="gallery__thumbs">{thumbs}</div>
          <div class="gallery__bar">
            <span>Видеообзор и планировку пришлём в мессенджер.</span>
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
        <dl class="kv more-facts">
          {plan_row}
          <div><dt>Этаж</dt><dd><span class="ph">[N из N]</span></dd></div>
          <div><dt>Aidat</dt><dd><span class="ph">[€ в месяц]</span></dd></div>
        </dl>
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
        <h2 id="cost-h">Сколько стоит покупка целиком</h2>
        <div class="costtable">
          <div class="costbar" aria-hidden="true"><span></span><span></span><span></span></div>
          <div class="costbar__legend"><span><i style="background:var(--shore)"></i>Цена квартиры</span><span><i style="background:var(--ink)"></i>Налог на tapu</span><span><i style="background:var(--control)"></i>Оформление</span></div>
          <dl class="kv">
            <div><dt>Цена квартиры</dt><dd class="num">{eur(x['eur'])}</dd></div>
            <div><dt>Налог на регистрацию права (tapu), 4%</dt><dd class="num">{eur(tapu)}</dd></div>
            <div><dt>Оценка, перевод, нотариус, страховка DASK, около 1–2%</dt><dd class="num">{num(x['eur'] * 0.01)}–{eur(x['eur'] * 0.02)}</dd></div>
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
            <p>{d_name} входит в район {DTOWN[x['d']]} на побережье к западу от центра Мерсина. В каталоге {c_d} {objects_word(c_d)} здесь: от {eur(pmin_d)}, ближайший в {smin_d} м от моря.</p>
            <p><span class="ph">[2–3 предложения о районе: пляж, магазины, школы, время до центра Мерсина]</span></p>
          </div>
          <a class="btn btn--line" href="catalog.html?d={x['d']}">Все объекты: {d_name}</a>
        </div>
      </section>

      <section id="similar" aria-labelledby="similar-h">
        <h2 id="similar-h">Похожие по бюджету и району</h2>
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
      {lead_form('view', 'Запись на просмотр', 'Записаться на просмотр', x)}
      <div class="panel__msg">
        {tg_btn()}
        <a class="btn btn--wa" href="{wa_obj}">{icon('wa')}WhatsApp</a>
        <a class="btn btn--line" href="{PHONE_HREF}">{icon('phone')}Позвонить</a>
      </div>
      <p class="panel__note">Онлайн-показ по видеосвязи: покажем квартиру, вид и дорогу до моря.</p>
    </aside>
  </div>
</main>
<div class="mbar" aria-label="Быстрая связь">
  <div class="mbar__price"><strong>{money_span(x['eur'], x['usd'])}</strong><span class="num">{x['rooms']}{f", {x['area']} м²" if x['area'] else ""}, код {x['code']}</span></div>
  <a class="btn btn--wa" href="{wa_obj}" aria-label="WhatsApp">{icon('wa')}</a>
  <a class="btn btn--ink" href="#view-form" data-focus-view>Просмотр</a>
</div>
{footer(None)}"""


# ---------------------------------------------------------------- data.js
def build_data() -> str:
    lots = [
        {"code": x["code"], "t": x["t"], "d": x["d"], "dn": DNAME[x["d"]], "sea": x["sea"], "eur": x["eur"], "usd": x["usd"],
         "beds": x["beds"], "area": x["area"], "st": x["st"], "href": x["href"], "img": x["img"], "pop": x["pop"]}
        for x in LOTS
    ]
    cfg = {"wa": WA_NUM, "tg": TG, "phone": PHONE}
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
  <p class="doc__note">Черновик для согласования с юристом агентства. <span class="ph">[дата редакции]</span></p>
  <h2>Какие данные мы получаем</h2>
  <p>Имя, телефон и ответы из формы подбора, если вы сами их отправили. Сайт не использует рекламные трекеры и не продаёт данные третьим лицам.</p>
  <h2>Зачем</h2>
  <p>Чтобы ответить на заявку: прислать подборку объектов, расчёт расходов и договориться о показе. Рассылок не будет.</p>
  <h2>Где хранятся</h2>
  <p>Заявка уходит менеджеру в мессенджер, который вы выбрали. Ответы квиза до отправки хранятся только в вашем браузере, их можно удалить, очистив данные сайта.</p>
  <h2>Как удалить данные</h2>
  <p>Напишите в WhatsApp <a href="{WA}">{PHONE}</a>, и мы удалим переписку и контакт в течение <span class="ph">[N]</span> дней.</p>
  <h2>Кто обрабатывает</h2>
  <p>EXEN Real Estate, Мерсин, Турция. <span class="ph">[юридическое название, адрес, налоговый номер]</span></p>
</main>
{footer(None)}"""


def build_404() -> str:
    return f"""{head('Страница не найдена: EXEN Real Estate', 'Такой страницы нет.')}
<body>
{header('')}
<main id="main" class="wrap doc doc--center">
  <h1>Такой страницы нет</h1>
  <p>Возможно, объект уже продан или ссылка устарела. Посмотрите каталог или пройдите подбор.</p>
  <div class="doc__actions"><a class="btn btn--ink" href="catalog.html">Открыть каталог</a><button class="btn btn--line" type="button" data-quiz>Подбор за минуту</button></div>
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
