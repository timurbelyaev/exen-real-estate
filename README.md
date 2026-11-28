# EXEN Real Estate: сайт агентства недвижимости в Мерсине

Демо-версия для согласования с агентством. Все страницы закрыты от поисковиков (`noindex` и `robots.txt`).

- **Сайт v2** (корень): https://timurbelyaev.github.io/exen-real-estate/
- **Первая версия** без изменений: https://timurbelyaev.github.io/exen-real-estate/v1/

## Что где

| Путь | Что |
|---|---|
| `index.html`, `catalog.html`, `obekt-*.html`, `politika.html`, `404.html` | Страницы v2 (генерируются) |
| `styles.css`, `site.js`, `quiz.js`, `data.js`, `fonts/`, `img/` | Стили, поведение, квиз, данные каталога, шрифты, фото |
| `_tools/` | `build.py` собирает сайт, `extract_content.py` берёт тексты и фото объектов из v1, `check.py` делает скриншоты, `test_site.py` проверяет сайт сквозными тестами |
| `DESIGN.md` | Как устроен v2 и почему так |
| `CHECKLIST.md` | Что агентству нужно прислать и подтвердить до запуска |
| `_design/` | Архив: концепции A/B, концепт по исследованию, сравнение вариантов, правки v1 навыками |
| `v1/` | Первая версия сайта как была |

## Сборка

```
pip install pillow playwright pytest && python -m playwright install chromium
python _tools/build.py
python _tools/check.py
python -m pytest _tools/test_site.py -q
```
