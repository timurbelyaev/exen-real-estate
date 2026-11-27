"""Apply Impeccable critique markup fixes to the skills-run copy of the EXEN site."""
import re
from pathlib import Path

SITE: Path = Path(r"C:\Users\Asmodeus\Clodoeb\Личное\exen\skills-run\exen-real-estate")
FIX_LINK: str = '<link href="css/impeccable-fix.css" rel="stylesheet"/>'

# Shared copy with em-dashes doing a comma's or colon's job (detector: em-dash-overuse).
COPY_FIXES: list[tuple[str, str]] = [
    ("Пришлём подборку в WhatsApp — с планировкой и видом", "Пришлём подборку в WhatsApp с планировкой и видом"),
    ("Оставьте заявку — подберём", "Оставьте заявку, и мы подберём"),
    ("Если удобнее — напишите нам сами", "Если удобнее, напишите нам сами"),
    ("Проверьте интернет и попробуйте ещё раз — или напишите", "Проверьте интернет и попробуйте ещё раз или напишите"),
    ("или покажем объект онлайн — подтвердим время", "или покажем объект онлайн, время подтвердим"),
    ("аналитика — только с вашего согласия. Подробнее — в", "аналитика только с вашего согласия. Подробнее в"),
]


def remove_block(text: str, start_marker: str) -> str:
    """Remove the element that starts at start_marker, tracking <div> nesting."""
    start: int = text.find(start_marker)
    if start < 0:
        return text
    depth: int = 0
    for m in re.finditer(r"<div\b|</div>", text[start:]):
        depth += 1 if m.group(0) == "<div" else -1
        if depth == 0:
            return text[:start] + text[start + m.end():]
    return text


def fix_page(path: Path) -> dict[str, int]:
    text: str = path.read_text(encoding="utf-8")
    stats: dict[str, int] = {}

    if FIX_LINK not in text:
        text, n = re.subn(r'(<link href="css/exen-plus\.css[^"]*" rel="stylesheet"/>)', r"\1" + FIX_LINK, text, count=1)
        if n == 0:
            text, n = re.subn(r'(<link href="css/oh\.css[^"]*" rel="stylesheet"/>)', r"\1" + FIX_LINK, text, count=1)
        stats["link"] = n

    # Kicker labels above headings: banned by the craft floor.
    text, stats["kickers"] = re.subn(r'<span class="(?:eb|ebd)(?: dk)?">[^<]*</span>\s*', "", text)
    text, stats["hero_chip"] = re.subn(r'<span class="hero-chip"><i></i>[^<]*</span>\s*', "", text)
    # Gradient text.
    text, stats["xg"] = re.subn(r'<span class="xg">([^<]*)</span>', r"\1", text)

    if path.name == "index.html":
        before: int = len(text)
        text = remove_block(text, '<div class="feed">')
        stats["feed_removed"] = int(len(text) != before)
        text, stats["hero_catalog_btn"] = re.subn(
            r'<a class="btn btn-glass btn-lg" href="nedvizhimost\.html">Весь каталог</a>', "", text)

    # Empty catalog state jumped from h1 to h3.
    text, stats["empty_h"] = re.subn(r"<h3>(По этим фильтрам пока ничего нет)</h3>", r"<h2>\1</h2>", text)

    for old, new in COPY_FIXES:
        text = text.replace(old, new)

    path.write_text(text, encoding="utf-8")
    return stats


def main() -> None:
    for page in sorted(SITE.glob("*.html")):
        print(page.name, fix_page(page))
    for js in sorted((SITE / "js").glob("*.js")):
        src: str = js.read_text(encoding="utf-8")
        new: str = src
        for old, rep in COPY_FIXES:
            new = new.replace(old, rep)
        if new != src:
            js.write_text(new, encoding="utf-8")
            print(js.name, "copy fixed")


if __name__ == "__main__":
    main()
