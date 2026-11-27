"""Generate the three static concept pages from the real catalog data (source: _github_v1_backup/js/data.js).

Run: python _tools/build.py  (from the concept-research folder or anywhere)
"""
from __future__ import annotations

import math
from pathlib import Path

ROOT: Path = Path(__file__).resolve().parent.parent
PHONE: str = "+90 531 598 57 70"
PHONE_HREF: str = "tel:+905315985770"
WA: str = "https://wa.me/905315985770"
TG: str = "https://t.me/[TELEGRAM]"
NB: str = " "

# Coast order from Mersin westwards (schematic, not to scale)
DISTRICTS: list[tuple[str, str]] = [
    ("tece", "Тедже"),
    ("davultepe", "Давултепе"),
    ("tomuk", "Томюк"),
    ("limonlu", "Лимонлу"),
    ("ayash", "Аяш"),
]
DNAME: dict[str, str] = dict(DISTRICTS)

LOTS: list[dict] = [
    dict(code="1001", t="Дуплекс 4+1 с видом на море, 320 м²", d="tece", sea=150, eur=400000, usd=456120, rooms="4+1", beds=4, area=320, st="ready", img="o1_0", w=800, h=600, pop=1),
    dict(code="1002", t="1+1 в Good Life, 30 м до моря", d="tece", sea=30, eur=74000, usd=84382, rooms="1+1", beds=1, area=43, st="build", img="o2_0", w=800, h=600, pop=5),
    dict(code="1003", t="1+1 в Aquamarin с видом на море", d="tomuk", sea=350, eur=58000, usd=66137, rooms="1+1", beds=1, area=50, st="ready", img="o3_0", w=450, h=800, pop=10),
    dict(code="1004", t="1+1 в Томюке за 38 000 €", d="tomuk", sea=350, eur=38000, usd=43331, rooms="1+1", beds=1, area=46, st="ready", img="o4_0", w=800, h=450, pop=12),
    dict(code="1005", t="2+1 в Alim Palace, 50 м до моря", d="ayash", sea=50, eur=200000, usd=228060, rooms="2+1", beds=2, area=90, st="ready", img="o5_0", w=800, h=600, pop=2),
    dict(code="1006", t="2+1 на последнем этаже, Vera Life", d="tece", sea=500, eur=72000, usd=82102, rooms="2+1", beds=2, area=60, st="ready", img="o6_0", w=800, h=450, pop=6),
    dict(code="1007", t="1+1 в Royalp Lemas в рассрочку", d="limonlu", sea=200, eur=45000, usd=51314, rooms="1+1", beds=1, area=45, st="build", img="o7_0", w=800, h=450, pop=11),
    dict(code="1008", t="2+1 в Ceylan Plaza, 70 м²", d="tece", sea=800, eur=69000, usd=78681, rooms="2+1", beds=2, area=70, st="ready", img="o8_0", w=800, h=600, pop=7),
    dict(code="1009", t="Дуплекс 1+1 в Tece Prime", d="tece", sea=300, eur=64000, usd=72979, rooms="1+1", beds=1, area=None, st="ready", img="o9_0", w=800, h=600, pop=9),
    dict(code="1010", t="1+1 в İmpera Starlit от застройщика", d="tece", sea=350, eur=65000, usd=74120, rooms="1+1", beds=1, area=51, st="build", img="o10_0", w=800, h=450, pop=8),
    dict(code="1011", t="2+1 в Marina Plus, 100 м до моря", d="tomuk", sea=100, eur=120000, usd=136836, rooms="2+1", beds=2, area=74, st="build", img="o11_0", w=800, h=452, pop=4),
    dict(code="1012", t="120 м² с огромной террасой в Armani Silenium", d="davultepe", sea=200, eur=190000, usd=216657, rooms="3+1", beds=3, area=120, st="ready", img="o12_0", w=800, h=600, pop=3),
]
LOTS.sort(key=lambda x: x["pop"])
BY_CODE: dict[str, dict] = {x["code"]: x for x in LOTS}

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
    "wave": '<path d="M3 10c2 0 2.3-2 4.5-2S10 10 12 10s2.3-2 4.5-2S19 10 21 10M3 15c2 0 2.3-2 4.5-2S10 15 12 15s2.3-2 4.5-2S19 15 21 15"/>',
    "key": '<circle cx="8" cy="15" r="4"/><path d="M11 12l9-9M16 7l3 3"/>',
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


def money_span(e: float, u: float, cls: str = "num", suffix: str = "") -> str:
    sfx = f' data-suffix="{suffix}"' if suffix else ""
    return f'<span class="{cls}" data-eur="{round(e)}" data-usd="{round(u)}"{sfx}>{eur(e)}{suffix}</span>'


def to_sea(m: int) -> str:
    return (
        f'<span class="to-sea"><span class="to-sea__scale" style="--p:{sea_pos(m)}" aria-hidden="true"></span>'
        f'<span class="num">{m} м до моря</span></span>'
    )


def card(x: dict, hidden: bool = False) -> str:
    status: str = (
        '<span class="badge badge--ready">Готовое</span>' if x["st"] == "ready" else '<span class="badge badge--build">Строится</span>'
    )
    ppm: str = ""
    if x["area"]:
        ppm = money_span(x["eur"] / x["area"], x["usd"] / x["area"], "lot__ppm num", "/м²")
    area: str = f'<li class="num">{x["area"]} м²</li>' if x["area"] else '<li><span class="ph">[площадь]</span></li>'
    plan: str = ""
    if x["st"] == "build":
        plan = '<p class="lot__plan">Рассрочка от застройщика: <span class="ph">[взнос, срок]</span></p>'
    beds_word: str = plural(x["beds"], "спальня", "спальни", "спален")
    data = (
        f'data-district="{x["d"]}" data-status="{x["st"]}" data-beds="{x["beds"]}" data-price="{x["eur"]}" '
        f'data-usd="{x["usd"]}" data-sea="{x["sea"]}" data-pop="{x["pop"]}"'
        + (f' data-ppm="{round(x["eur"] / x["area"])}"' if x["area"] else "")
    )
    alt = f'{x["t"]}, {DNAME[x["d"]]}'
    return f"""
<article class="lot" {data}{' hidden' if hidden else ''}>
  <div class="lot__media">
    <img src="img/{x['img']}-800.jpg" width="{x['w']}" height="{x['h']}" loading="lazy" alt="{alt}">
    <div class="lot__badges">{status}</div>
    <span class="lot__code num">Код {x['code']}</span>
  </div>
  <div class="lot__body">
    <p class="lot__price"><strong>{money_span(x['eur'], x['usd'])}</strong>{ppm}</p>
    <h3 class="lot__title"><a href="object.html">{x['t']}</a></h3>
    <ul class="lot__facts">
      <li>{DNAME[x['d']]}</li>
      <li>{to_sea(x['sea'])}</li>
    </ul>
    <ul class="lot__facts">
      <li>{x['rooms']}, {x['beds']} {beds_word}</li>
      {area}
    </ul>
    {plan}
  </div>
</article>"""


def head(title: str, desc: str) -> str:
    return f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#FFFFFF">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Commissioner:wght@500;600&family=Golos+Text:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="styles.css">
</head>"""


def header(active: str) -> str:
    items = [
        ("catalog", "catalog.html", "Каталог"),
        ("coast", "index.html#coast", "Районы"),
        ("calc", "index.html#calc", "Рассрочка"),
        ("steps", "index.html#steps", "Как купить"),
        ("faq", "index.html#faq", "Вопросы"),
        ("contact", "index.html#lead", "Контакты"),
    ]
    links = "".join(
        f'<a href="{h}"{" aria-current=\"page\"" if k == active else ""}>{t}</a>' for k, h, t in items
    )
    return f"""
<a class="skip" href="#main">К содержанию</a>
<header class="header">
  <div class="wrap header__row">
    <a class="logo" href="index.html" aria-label="EXEN Real Estate, на главную"><img src="img/exen-d.png" width="1021" height="219" alt="EXEN"></a>
    <nav class="nav" id="site-nav" aria-label="Основное меню">{links}</nav>
    <div class="header__tools">
      <div class="seg" role="group" aria-label="Валюта цен">
        <button type="button" data-cur="eur" aria-pressed="true">€</button>
        <button type="button" data-cur="usd" aria-pressed="false">$</button>
      </div>
      <a class="header__phone" href="{PHONE_HREF}">{icon('phone')}<span class="num">{PHONE}</span></a>
      <a class="iconbtn" href="{PHONE_HREF}" aria-label="Позвонить {PHONE}">{icon('phone')}</a>
      <a class="btn btn--ink header__cta" href="index.html#lead">Подобрать квартиру</a>
      <button class="iconbtn" type="button" data-menu aria-expanded="false" aria-controls="site-nav" aria-label="Меню">{icon('menu')}</button>
    </div>
  </div>
</header>"""


def footer() -> str:
    dl = "".join(
        f'<li><a href="catalog.html?d={k}">{n}, {sum(1 for x in LOTS if x["d"] == k)}</a></li>' for k, n in DISTRICTS
    )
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
        <li><a href="catalog.html">Каталог, 12 объектов</a></li>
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
        <li><a href="{TG}">Telegram <span class="ph">[ник]</span></a></li>
        <li><span class="ph">[АДРЕС ОФИСА]</span></li>
        <li><span class="ph">[ЧАСЫ РАБОТЫ]</span></li>
        <li>Лицензия <span class="ph">[№ TAŞINMAZ TİCARETİ YETKİ BELGESİ]</span></li>
      </ul>
    </div>
  </div>
  <div class="wrap footer__base">
    <span>© EXEN Real Estate, Mersin, Türkiye</span>
    <a href="#">Политика конфиденциальности <span class="ph">[ссылка]</span></a>
  </div>
</footer>
<script src="site.js" defer></script>
</body>
</html>"""


def district_stats(k: str) -> tuple[int, int, int]:
    xs = [x for x in LOTS if x["d"] == k]
    return len(xs), min(x["eur"] for x in xs), min(x["sea"] for x in xs)


# ---------------------------------------------------------------- index.html
def build_index() -> str:
    n_all = len(LOTS)
    opts_d = "".join(f'<option value="{k}">{n}, {district_stats(k)[0]}</option>' for k, n in DISTRICTS)

    def cnt(pred) -> int:
        return sum(1 for x in LOTS if pred(x))

    presets = [
        ("catalog.html?max=50000", "До 50 000 €", cnt(lambda x: x["eur"] <= 50000)),
        ("catalog.html?sea=100", "До 100 м до моря", cnt(lambda x: x["sea"] <= 100)),
        ("catalog.html?st=ready", "Готовые", cnt(lambda x: x["st"] == "ready")),
        ("catalog.html?st=build", "Строятся", cnt(lambda x: x["st"] == "build")),
        ("catalog.html?sort=dear", "От $200 000 для ВНЖ", cnt(lambda x: x["usd"] >= 200000)),
    ]
    preset_html = "".join(
        f'<a class="chip" href="{h}">{t} <span class="chip__n num">{n}</span></a>' for h, t, n in presets
    )

    # Shoreline: west on the left (map orientation), Mersin centre on the right
    stations = ""
    for k, n in reversed(DISTRICTS):
        c, pmin, smin = district_stats(k)
        stations += f"""
      <a class="station" href="catalog.html?d={k}">
        <span class="station__sea num">от {smin} м до моря</span>
        <span class="station__dot" aria-hidden="true"></span>
        <span class="station__body"><span class="station__name">{n}</span><span class="station__meta">{c} {plural(c, 'объект', 'объекта', 'объектов')}</span><span class="station__price num">от {eur(pmin)}</span></span>
      </a>"""
    stations += """
      <div class="station station--city" aria-hidden="true">
        <span class="station__sea coast__sea-label">Средиземное море</span>
        <span class="station__dot"></span>
        <span class="station__body"><span class="station__name">Мерсин, центр</span></span>
      </div>"""

    cards = "".join(card(x, hidden=i >= 6) for i, x in enumerate(LOTS))
    build_lots = [x for x in LOTS if x["st"] == "build"]
    build_lots.sort(key=lambda x: x["eur"])
    lot_opts = "".join(
        f'<option value="{x["eur"]}"{" selected" if x["code"] == "1011" else ""}>{x["t"]}, {eur(x["eur"])}</option>'
        for x in build_lots
    )

    steps = [
        ("Подбор", ["Удалённо", "1–2 дня"], "Присылаем 3–5 объектов с видео и расчётом расходов. Обсуждаем в Telegram, WhatsApp или по видеосвязи, когда вам удобно."),
        ("Показ", ["Удалённо или в Мерсине"], "Онлайн-показ идёт по видеосвязи прямо с объекта: квартира, балкон, двор, дорога до моря. Если прилетаете, показываем несколько объектов за день."),
        ("Бронь и проверка", ["Удалённо"], "Задаток снимает объект с продажи. Юрист проверяет по tapu собственника, долги и аресты, у новостройки ещё разрешение на строительство."),
        ("Договор и оплата", ["Удалённо"], "Договор на русском и турецком. Деньги идут банковским переводом на счёт продавца или застройщика, наличные агенту не передаются."),
        ("Оформление tapu", ["В Мерсине или по доверенности"], "Свидетельство о собственности выдаёт кадастровое управление, обычно за один визит. Можно оформить по нотариальной доверенности с апостилем."),
        ("После покупки", ["Удалённо"], "Переоформляем свет и воду, подключаем интернет, помогаем с мебелью и арендаторами. Готовим документы на ВНЖ, заявление вы подаёте лично."),
    ]
    steps_html = "".join(
        f"""<li class="step"><h3>{t}</h3><div class="step__where">{''.join(f'<span class="badge {"badge--sea" if "Удал" in w else "badge--build"}">{w}</span>' for w in ws)}</div><p>{p}</p></li>"""
        for t, ws, p in steps
    )

    faq = [
        ("Можно купить квартиру, не прилетая в Турцию?", ["Да. Квартиру выбираете по онлайн-показу, бронь и договор подписываем удалённо, а tapu оформляем по доверенности. Доверенность делают у нотариуса в вашей стране с апостилем или в консульстве Турции.", "Прилететь придётся, если нужен ВНЖ: заявление подают лично."]),
        ("Дадут ли ВНЖ, если купить квартиру?", ["Покупка жилья даёт право подать на ВНЖ, если стоимость по официальной оценке от 200 000 $. Решение принимает миграционная служба, гарантировать его не может никто.", "В части кварталов квота на иностранцев исчерпана. Адрес проверяем до брони."]),
        ("Как перевести деньги из России?", ["Рабочие способы зависят от банка и суммы и меняются несколько раз в год, поэтому готовую схему на сайте не публикуем. До брони расскажем, как платят наши клиенты сейчас.", "Платёж всегда идёт на счёт продавца или застройщика, не агенту."]),
        ("Что если застройщик не достроит дом?", ["Берём в каталог проекты застройщиков, у которых уже есть сданные дома, и сами ездим на стройку. Перед бронью проверяем разрешение на строительство и права на землю, в договор вносим срок сдачи и штраф за задержку."]),
        ("Квартира будет как на фото?", ["Фото и видео в каталоге снимаем сами. Перед бронью выйдем на видеосвязь с объекта и покажем то, что попросите: вид из окна, подъезд, соседний участок, дорогу до моря."]),
        ("Сколько стоят ваши услуги?", ["Стоимость называем до первого показа и фиксируем письменно. По большинству новостроек для покупателя наши услуги бесплатны: комиссию платит застройщик."]),
    ]
    faq_cols = ["", ""]
    for i, (q, ps) in enumerate(faq):
        body = "".join(f"<p>{p}</p>" for p in ps)
        faq_cols[i % 2] += f'<details><summary>{q}{icon("plus")}</summary>{body}</details>'

    return f"""{head('EXEN Real Estate — квартиры у моря в Мерсине', 'Новостройки с рассрочкой и готовые квартиры в Тедже, Томюке, Аяше, Лимонлу и Давултепе. 12 объектов от 38 000 €.')}
<body>
{header('home')}
<main id="main">
  <section class="hero">
    <div class="wrap hero__grid">
      <div>
        <h1>Квартиры у моря в Мерсине: {n_all} объектов от 38{NB}000{NB}€</h1>
        <p class="hero__lead">Новостройки с рассрочкой от застройщика и готовые квартиры в пяти районах побережья. Расходы на сделку считаем до задатка.</p>
        <form class="search" id="home-search" action="catalog.html" method="get" aria-label="Поиск по каталогу">
          <label class="field"><span>Район</span>
            <select class="select" name="d"><option value="">Все районы, {n_all}</option>{opts_d}</select>
          </label>
          <label class="field"><span>Бюджет до</span>
            <select class="select" name="max"><option value="">Любой</option><option value="50000">50 000 €</option><option value="75000">75 000 €</option><option value="120000">120 000 €</option><option value="200000">200 000 €</option></select>
          </label>
          <label class="field field--st"><span>Статус дома</span>
            <select class="select" name="st"><option value="">Любой</option><option value="ready">Готовое</option><option value="build">Строится</option></select>
          </label>
          <button class="btn btn--ink" type="submit">Показать <span class="num" data-count>{n_all}</span></button>
        </form>
        <div class="presets" aria-label="Быстрые подборки">{preset_html}</div>
        <ul class="assure">
          <li>{icon('shield')}<span>Юрист проверяет tapu, долги и разрешения до задатка</span></li>
          <li>{icon('bank')}<span>Платёж идёт на счёт продавца или застройщика, не агенту</span></li>
          <li>{icon('doc')}<span>Лицензия Taşınmaz Ticareti Yetki Belgesi <span class="ph">[№]</span></span></li>
        </ul>
      </div>
      <figure class="hero__photo">
        <img src="img/hero-cy3-1280.jpg" width="1280" height="720" alt="Побережье Мерсина с высоты: набережная и море" fetchpriority="high">
        <figcaption>Побережье Мерсина</figcaption>
      </figure>
    </div>
  </section>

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
          <p class="section__note">Фото и видео снимаем на объектах сами. Код объекта можно отправить менеджеру в мессенджер.</p>
        </div>
        <div class="tabs" role="group" aria-label="Показать в подборке">
          <button class="chip" type="button" data-tab="all" aria-pressed="true">Все <span class="chip__n num">{n_all}</span></button>
          <button class="chip" type="button" data-tab="ready" aria-pressed="false">Готовые <span class="chip__n num">{cnt(lambda x: x['st'] == 'ready')}</span></button>
          <button class="chip" type="button" data-tab="build" aria-pressed="false">Строятся <span class="chip__n num">{cnt(lambda x: x['st'] == 'build')}</span></button>
          <button class="chip" type="button" data-tab="sea" aria-pressed="false">До 200 м до моря <span class="chip__n num">{cnt(lambda x: x['sea'] <= 200)}</span></button>
        </div>
      </div>
      <div class="grid" id="showcase" data-lot-src>{cards}</div>
      <p style="margin-top:24px"><a class="btn btn--line" href="catalog.html">Весь каталог, {n_all} объектов {icon('chev', 'icon icon--sm')}</a></p>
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
          <div><dt>Aidat, обслуживание комплекса</dt><dd><span class="ph">[€ в месяц]</span></dd></div>
          <div class="total"><dt>Итого с расходами</dt><dd class="num" data-out="total">126 000–127 200 €</dd></div>
        </dl>
        <div class="calc__actions">
          <a class="btn btn--light" href="{TG}">{icon('tg')}Получить график в Telegram</a>
          <a class="btn btn--ghost-night" href="{WA}?text=%D0%A0%D0%B0%D1%81%D1%87%D1%91%D1%82%20%D1%80%D0%B0%D1%81%D1%81%D1%80%D0%BE%D1%87%D0%BA%D0%B8">{icon('wa')}WhatsApp</a>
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
        <a class="textlink" href="#lead">Начать с подбора {icon('chev', 'icon icon--sm')}</a>
      </div>
      <ol class="steps">{steps_html}</ol>
    </div>
  </section>

  <section class="section" aria-labelledby="trust-h">
    <div class="wrap trust">
      <div>
        <div class="section__head"><div><h2 id="trust-h">Кто ведёт вашу сделку</h2><p class="section__note">Один менеджер от первой переписки до ключей, юрист проверяет документы до задатка.</p></div></div>
        <div class="people">
          <div class="person"><div class="person__photo">[ФОТО 4:5]</div><h3><span class="ph">[ИМЯ]</span></h3><p><span class="ph">[роль, районы, языки]</span></p><div class="person__links"><a href="{TG}" aria-label="Telegram">{icon('tg')}</a><a href="{WA}" aria-label="WhatsApp">{icon('wa')}</a></div></div>
          <div class="person"><div class="person__photo">[ФОТО 4:5]</div><h3><span class="ph">[ИМЯ]</span></h3><p><span class="ph">[роль, районы, языки]</span></p><div class="person__links"><a href="{TG}" aria-label="Telegram">{icon('tg')}</a><a href="{WA}" aria-label="WhatsApp">{icon('wa')}</a></div></div>
          <div class="person"><div class="person__photo">[ФОТО 4:5]</div><h3><span class="ph">[ИМЯ]</span></h3><p><span class="ph">[юрист-партнёр]</span></p><div class="person__links"><a href="{TG}" aria-label="Telegram">{icon('tg')}</a><a href="{WA}" aria-label="WhatsApp">{icon('wa')}</a></div></div>
        </div>
      </div>
      <div class="passport">
        <h3>Паспорт агентства</h3>
        <dl class="kv">
          <div><dt>Лицензия</dt><dd>Taşınmaz Ticareti Yetki Belgesi <span class="ph">[№]</span></dd></div>
          <div><dt>Проверка объявлений</dt><dd>EİDS <span class="ph">[подтвердить статус]</span></dd></div>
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
      <div class="section__head"><div><h2 id="faq-h">Что спрашивают перед покупкой</h2><p class="section__note">Чаще всего нам пишут из России и Казахстана.</p></div></div>
      <div class="faq"><div>{faq_cols[0]}</div><div>{faq_cols[1]}</div></div>
    </div>
  </section>

  <section class="section" id="lead" aria-labelledby="lead-h">
    <div class="wrap lead">
      <div>
        <h2 id="lead-h">Подберём 3–5 вариантов под ваш бюджет</h2>
        <ul class="lead__list">
          <li>{icon('video')}<span>С видео, которое мы снимали на объекте, и с минусами каждого варианта.</span></li>
          <li>{icon('doc')}<span>С расчётом полной стоимости: цена, налог на tapu, оформление, мебель.</span></li>
          <li>{icon('key')}<span>С ответом про ВНЖ: проходит ли квартира по цене и открыт ли квартал для иностранцев.</span></li>
        </ul>
        <div class="lead__direct">
          <a class="btn btn--tg" href="{TG}">{icon('tg')}Telegram</a>
          <a class="btn btn--wa" href="{WA}">{icon('wa')}WhatsApp</a>
          <a class="btn btn--line" href="{PHONE_HREF}">{icon('phone')}Позвонить</a>
        </div>
      </div>
      <form class="form" data-demo aria-label="Заявка на подбор">
        <fieldset class="field"><legend>Для чего покупаете</legend>
          <div class="optset">
            <label class="opt"><input type="radio" name="goal" value="live" checked><span>Для жизни</span></label>
            <label class="opt"><input type="radio" name="goal" value="rent"><span>Сдавать в аренду</span></label>
            <label class="opt"><input type="radio" name="goal" value="permit"><span>Для ВНЖ</span></label>
            <label class="opt"><input type="radio" name="goal" value="unknown"><span>Пока не знаю</span></label>
          </div>
        </fieldset>
        <div class="form__row">
          <label class="field"><span>Имя</span><input class="input" name="name" autocomplete="given-name" required></label>
          <label class="field"><span>Телефон</span><input class="input num" name="phone" type="tel" inputmode="tel" autocomplete="tel" placeholder="+7 900 000-00-00" required></label>
        </div>
        <fieldset class="field"><legend>Куда ответить</legend>
          <div class="optset">
            <label class="opt"><input type="radio" name="ch" value="tg" checked><span>{icon('tg', 'icon icon--sm')}Telegram</span></label>
            <label class="opt"><input type="radio" name="ch" value="wa"><span>{icon('wa', 'icon icon--sm')}WhatsApp</span></label>
            <label class="opt"><input type="radio" name="ch" value="call"><span>{icon('phone', 'icon icon--sm')}Звонок</span></label>
          </div>
        </fieldset>
        <button class="btn btn--ink btn--block" type="submit">Отправить заявку</button>
        <p class="form__done" tabindex="-1" role="status">Заявка отправлена. Менеджер напишет вам в выбранный мессенджер в рабочее время.</p>
        <p class="form__fine">Отправляя форму, вы соглашаетесь с <a href="#">политикой конфиденциальности</a>. Консультация конфиденциальная.</p>
      </form>
    </div>
  </section>
</main>
{footer()}"""


# ---------------------------------------------------------------- catalog.html
def build_catalog() -> str:
    n_all = len(LOTS)
    chips = f'<span class="districts__label">Вдоль моря</span><button class="chip" type="button" data-district="all" aria-pressed="true">Все районы <span class="chip__n num">{n_all}</span></button>'
    sheet_d = ""
    for k, n in DISTRICTS:
        c = district_stats(k)[0]
        chips += f'<button class="chip" type="button" data-district="{k}" aria-pressed="false">{n} <span class="chip__n num">{c}</span></button>'
        sheet_d += f'<label class="opt"><input type="checkbox" name="d" value="{k}"><span>{n} <span class="chip__n num">{c}</span></span></label>'
    cards = "".join(card(x) for x in LOTS[:6])
    cards += f"""
<aside class="insert" aria-label="Подбор вне каталога">
  <div>
    <h3>Не нашли подходящее? Пришлём проекты, которых ещё нет на сайте</h3>
    <p>Сверим ваш бюджет и цель с проектами застройщиков и закрытыми стартами продаж. Ответим в рабочее время, можно голосовым сообщением.</p>
  </div>
  <div class="insert__actions">
    <a class="btn btn--tg" href="{TG}">{icon('tg')}Telegram</a>
    <a class="btn btn--wa" href="{WA}">{icon('wa')}WhatsApp</a>
  </div>
</aside>"""
    cards += "".join(card(x) for x in LOTS[6:])

    return f"""{head('Каталог: квартиры в Мерсине — EXEN Real Estate', '12 объектов в Тедже, Томюке, Аяше, Лимонлу и Давултепе: цены, расстояние до моря, статус дома.')}
<body>
{header('catalog')}
<main id="main">
  <div class="wrap">
    <nav class="crumbs" aria-label="Навигация"><a href="index.html">Главная</a>{icon('chev')}<span aria-current="page">Каталог</span></nav>
    <div class="pagehead">
      <h1>Квартиры в Мерсине</h1>
      <p><span class="num" data-found>{n_all}</span> <span data-found-word>объектов</span> из {n_all}, цены в евро</p>
    </div>
    <div class="districts" role="group" aria-label="Районы с запада на восток вдоль моря">{chips}</div>
  </div>

  <div class="filterbar">
    <div class="wrap filterbar__row">
      <button class="btn btn--line mfilter" type="button" data-open-filters aria-expanded="false" aria-controls="filters">{icon('filter')}Фильтры <span data-active-n></span></button>
      <form class="filters" id="filters" aria-label="Фильтры каталога" onsubmit="return false">
        <div class="sheet__head"><h2>Фильтры</h2><button class="iconbtn" style="display:inline-flex" type="button" data-close-filters aria-label="Закрыть фильтры">{icon('close')}</button></div>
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
        <div class="sheet__foot">
          <button class="btn btn--line" type="button" data-reset>Сбросить</button>
          <button class="btn btn--ink" type="button" data-close-filters>Показать <span class="num" data-found>{n_all}</span><span data-found-word>объектов</span></button>
        </div>
      </form>
      <p class="filterbar__count">Найдено&nbsp;<strong class="num" data-found>{n_all}</strong></p>
    </div>
  </div>

  <div class="wrap results">
    <div class="active-row" id="active" aria-live="polite"></div>
    <div class="empty" id="empty">
      <h2>По этим условиям объектов нет</h2>
      <p>Уберите фильтр расстояния до моря или увеличьте бюджет. Или напишите нам: часть проектов ещё не опубликована.</p>
      <button class="btn btn--line" type="button" data-reset>Сбросить фильтры</button>
    </div>
    <div class="grid" id="results" style="margin-top:8px">{cards}</div>
  </div>
  <div class="scrim" id="scrim" hidden></div>
</main>
{footer()}"""


# ---------------------------------------------------------------- object.html
def build_object() -> str:
    x = BY_CODE["1005"]
    ppm_e = x["eur"] / x["area"]
    ppm_u = x["usd"] / x["area"]
    photos = [
        ("o5_0-800.jpg", 800, 600, "Гостиная с кухней и выходом на балкон с видом на море"),
        ("o5_1-800.jpg", 600, 800, "Кухонный остров и вид на море"),
        ("o5_2-800.jpg", 800, 600, "Гостиная с диваном и телевизором"),
        ("o5_3-800.jpg", 600, 800, "Обеденная зона у панорамного окна"),
        ("o5_4-800.jpg", 800, 600, "Прихожая и вход в квартиру"),
        ("o5_5-800.jpg", 600, 800, "Холл с зеркалом и вид на море"),
    ]
    thumbs = "".join(
        f'<button type="button" data-src="img/{f}" aria-current="{"true" if i == 0 else "false"}" aria-label="Фото {i + 1}: {a}"><img src="img/{f}" width="{w}" height="{h}" alt="{a}" loading="lazy"></button>'
        for i, (f, w, h, a) in enumerate(photos)
    )
    closer = [l for l in LOTS if l["sea"] < x["sea"]]
    ticks = ""
    for m in (0, 100, 200, 350, 500, 800):
        hide = " hide-sm" if m in (350,) else ""
        ticks += f'<span class="seaview__tick{hide}" style="left:{sea_pos(m) if m else "0%"}"><span class="num">{m} м</span></span>'
    others = "".join(
        f'<span class="seaview__lot" style="left:{sea_pos(l["sea"])}" title="Код {l["code"]}: {l["sea"]} м"></span>'
        for l in LOTS
        if l["code"] != x["code"]
    )
    similar = "".join(card(BY_CODE[c]) for c in ("1012", "1011", "1001"))
    tapu = x["eur"] * 0.04
    wa_text = "https://wa.me/905315985770?text=%D0%97%D0%B4%D1%80%D0%B0%D0%B2%D1%81%D1%82%D0%B2%D1%83%D0%B9%D1%82%D0%B5%21%20%D0%98%D0%BD%D1%82%D0%B5%D1%80%D0%B5%D1%81%D1%83%D0%B5%D1%82%20%D0%BE%D0%B1%D1%8A%D0%B5%D0%BA%D1%82%201005"

    return f"""{head('2+1 в Alim Palace, 50 м до моря, Аяш — EXEN Real Estate', '2+1, 90 м², 50 м до моря, готовый дом в Аяше. 200 000 €. Код 1005.')}
<body class="has-mbar">
{header('catalog')}
<main id="main">
  <div class="wrap">
    <nav class="crumbs" aria-label="Навигация"><a href="index.html">Главная</a>{icon('chev')}<a href="catalog.html">Каталог</a>{icon('chev')}<a href="catalog.html?d=ayash">Аяш</a>{icon('chev')}<span aria-current="page">Код 1005</span></nav>
    <div class="obj-head">
      <h1>{x['t']}</h1>
      <div class="obj-head__meta">
        <span class="badge badge--ready">Готовое</span>
        <span class="badge badge--sea">Первая линия</span>
        <span>Аяш, Мерсин</span>
        {to_sea(x['sea'])}
        <span class="num">Код 1005</span>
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
          <figure class="gallery__main">
            <img id="gallery-main" src="img/o5_0-800.jpg" width="800" height="600" alt="{photos[0][3]}" fetchpriority="high">
            <div class="gallery__tags"><span class="badge badge--paper">Реальное фото <span class="ph">[месяц, год]</span></span></div>
            <span class="gallery__count num" id="gallery-count">1 / 6</span>
          </figure>
          <div class="gallery__thumbs">{thumbs}</div>
          <div class="gallery__bar">
            <span>Фото сделаны на объекте. Видеообзор и планировка по запросу.</span>
            <a class="textlink" href="{wa_text}">{icon('video', 'icon icon--sm')}Запросить видеообзор</a>
          </div>
        </div>
      </section>

      <section id="facts" aria-labelledby="facts-h">
        <h2 id="facts-h">Характеристики</h2>
        <dl class="facts">
          <div><dt>Цена</dt><dd>{money_span(x['eur'], x['usd'])}</dd></div>
          <div><dt>Цена за м²</dt><dd>{money_span(ppm_e, ppm_u, 'num', '/м²')}</dd></div>
          <div><dt>Площадь</dt><dd class="num">90 м² <small><span class="ph">[брутто/нетто]</span></small></dd></div>
          <div><dt>Планировка</dt><dd>2+1, 2 спальни</dd></div>
          <div><dt>До моря</dt><dd class="num">50 м</dd></div>
          <div><dt>Статус дома</dt><dd>Готовое</dd></div>
          <div><dt>Этаж</dt><dd><span class="ph">[N из N]</span></dd></div>
          <div><dt>Aidat</dt><dd><span class="ph">[€ в месяц]</span></dd></div>
        </dl>
        <div class="prose" style="margin-top:20px">
          <p>Квартира 90 м² в новом комплексе на первой линии Аяша, мебель и техника в подарок. Крытый бассейн с подогревом, хамам, сауна, фитнес, зарядка для электромобилей и круглосуточная охрана.</p>
          <p>Покажем не только плюсы, но и нюансы: расскажем про район, документы и юридические детали сделки вместе с адвокатом. Готовый дом: документы и искан проверим до сделки.</p>
        </div>
        <ul class="feature-list">
          <li>{icon('check')}Вид на море</li>
          <li>{icon('check')}Мебель и техника в подарок</li>
          <li>{icon('check')}Крытый бассейн с подогревом</li>
          <li>{icon('check')}Сауна, хамам и фитнес</li>
          <li>{icon('check')}Зарядка для электромобилей</li>
          <li>{icon('check')}Охрана 24/7</li>
        </ul>
        <dl class="kv more-facts">
          <div><dt>Год постройки</dt><dd><span class="ph">[ГОД]</span></dd></div>
          <div><dt>Отопление</dt><dd><span class="ph">[газ / кондиционеры]</span></dd></div>
          <div><dt>Искан</dt><dd><span class="ph">[есть / нет]</span></dd></div>
          <div><dt>Застройщик</dt><dd><span class="ph">[НАЗВАНИЕ]</span></dd></div>
        </dl>
      </section>

      <section id="sea" aria-labelledby="sea-h">
        <h2 id="sea-h">50 м до моря</h2>
        <div class="seaview">
          <div class="seaview__chart" role="img" aria-label="Шкала расстояния до моря: этот объект в 50 метрах, ближе только объект 1002 в 30 метрах">
            <span class="seaview__sea">Море</span>
            <span class="seaview__shore"></span>
            {ticks}
            {others}
            <span class="seaview__lot seaview__lot--this" style="left:{sea_pos(x['sea'])}"></span>
            <span class="seaview__label" style="left:{sea_pos(x['sea'])}">Alim Palace, 50 м</span>
          </div>
          <p>Второй по близости к морю объект в каталоге: ближе только код {closer[0]['code']} в Тедже, {closer[0]['sea']} м. Серые точки — остальные {len(LOTS) - 1} объектов каталога.</p>
        </div>
      </section>

      <section id="cost" aria-labelledby="cost-h">
        <h2 id="cost-h">Сколько стоит покупка целиком</h2>
        <div class="costtable">
          <div class="costbar" aria-hidden="true"><span></span><span></span><span></span></div>
          <div class="costbar__legend"><span><i style="background:var(--shore)"></i>Цена квартиры</span><span><i style="background:var(--ink)"></i>Налог на tapu</span><span><i style="background:var(--control)"></i>Оформление</span></div>
          <dl class="kv" style="margin-top:8px">
            <div><dt>Цена квартиры</dt><dd class="num">{eur(x['eur'])}</dd></div>
            <div><dt>Налог на регистрацию права (tapu), 4%</dt><dd class="num">{eur(tapu)}</dd></div>
            <div><dt>Оценка, перевод, нотариус, страховка DASK, около 1–2%</dt><dd class="num">{num(x['eur'] * 0.01)}–{eur(x['eur'] * 0.02)}</dd></div>
            <div><dt>Подключение воды и электричества</dt><dd>разово, по счёту</dd></div>
            <div><dt>Aidat, обслуживание комплекса</dt><dd><span class="ph">[€ в месяц]</span></dd></div>
            <div class="total"><dt>Итого с расходами</dt><dd class="num">{num(x['eur'] * 1.05)}–{eur(x['eur'] * 1.06)}</dd></div>
          </dl>
          <p class="note">{icon('info')}<span>ВНЖ: цена в каталоге около ${num(x['usd'])}, это выше порога 200 000 $. Решает официальная оценка и квота квартала для иностранцев. Адрес проверим до брони.</span></p>
        </div>
      </section>

      <section id="district" aria-labelledby="district-h">
        <h2 id="district-h">Аяш</h2>
        <div class="district-card">
          <div class="prose">
            <p>Район Эрдемли на западе побережья, дома у самой воды. В каталоге сейчас 1 объект в Аяше.</p>
            <p><span class="ph">[2–3 предложения о районе: пляж, магазины, школы, время до центра Мерсина]</span></p>
          </div>
          <dl class="kv">
            <div><dt>До центра Мерсина</dt><dd><span class="ph">[N км, N мин]</span></dd></div>
            <div><dt>Пляж</dt><dd><span class="ph">[тип, расстояние]</span></dd></div>
            <div><dt>ВНЖ в квартале</dt><dd><span class="ph">[открыт / закрыт]</span></dd></div>
            <div><dt>Карта</dt><dd><span class="ph">[координаты комплекса]</span></dd></div>
          </dl>
        </div>
      </section>

      <section id="similar" aria-labelledby="similar-h">
        <h2 id="similar-h">Похожие по бюджету и близости к морю</h2>
        <div class="grid">{similar}</div>
      </section>
    </div>

    <aside class="panel" aria-label="Цена и запись на просмотр">
      <div class="panel__price">
        <div>
          <strong>{money_span(x['eur'], x['usd'])}</strong>
          <p class="panel__sub">{money_span(ppm_e, ppm_u, 'num', '/м²')}, курс USD на 29.09.2026</p>
        </div>
        <span class="badge badge--ready">Готовое</span>
      </div>
      <div class="panel__facts"><span>2+1</span><span class="num">90 м²</span>{to_sea(50)}<span class="num">Код 1005</span></div>
      <form class="panel__form" data-demo aria-label="Запись на просмотр">
        <label class="field"><span>Имя</span><input class="input" name="name" autocomplete="given-name" required></label>
        <label class="field"><span>Телефон или WhatsApp</span><input class="input num" name="phone" type="tel" inputmode="tel" autocomplete="tel" required></label>
        <button class="btn btn--ink btn--block" type="submit">Записаться на просмотр</button>
        <p class="form__done" tabindex="-1" role="status">Заявка отправлена. Подтвердим время в Telegram или WhatsApp.</p>
      </form>
      <div class="panel__msg">
        <a class="btn btn--tg" href="{TG}">{icon('tg')}Telegram</a>
        <a class="btn btn--wa" href="{wa_text}">{icon('wa')}WhatsApp</a>
      </div>
      <a class="panel__call" href="{PHONE_HREF}">{icon('phone')}<span class="num">{PHONE}</span></a>
      <div class="expert">
        <div class="expert__photo">[ФОТО]</div>
        <div>
          <b><span class="ph">[ИМЯ ЭКСПЕРТА]</span></b>
          <span>Эксперт по району Аяш</span>
          <a href="{wa_text}">{icon('video', 'icon icon--sm')}Онлайн-показ по видеосвязи</a>
        </div>
      </div>
    </aside>
  </div>
</main>
<div class="mbar" aria-label="Быстрая связь">
  <div class="mbar__price"><strong>{money_span(x['eur'], x['usd'])}</strong><span class="num">2+1, 90 м², код 1005</span></div>
  <a class="btn btn--wa" href="{wa_text}" aria-label="WhatsApp">{icon('wa')}</a>
  <a class="btn btn--tg" href="{TG}" aria-label="Telegram">{icon('tg')}</a>
  <a class="btn btn--ink" href="#main" onclick="document.querySelector('.panel__form input').focus();return false;">Просмотр</a>
</div>
{footer()}"""


def main() -> None:
    pages: dict[str, str] = {
        "index.html": build_index(),
        "catalog.html": build_catalog(),
        "object.html": build_object(),
    }
    for name, html in pages.items():
        (ROOT / name).write_text(html, encoding="utf-8")
        print("wrote", name, len(html))


if __name__ == "__main__":
    main()
