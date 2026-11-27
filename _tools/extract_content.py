"""Pull per-listing texts and photo lists from the published v1 pages into lots_content.json.

The v1 object pages hold the agency's own listing texts (description, feature line, gallery).
Run once: python _tools/extract_content.py
"""
from __future__ import annotations

import html
import json
import re
import shutil
from pathlib import Path

from PIL import Image

ROOT: Path = Path(__file__).resolve().parent.parent
# Inside the repository v1 lives in /v1; in the original workspace it is the prototype folder.
V1: Path = ROOT / "v1" if (ROOT / "v1").exists() else ROOT.parent / "prototype" / "exen-real-estate"
OUT: Path = ROOT / "_tools" / "lots_content.json"


def text(fragment: str) -> str:
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", fragment))).strip()


def main() -> None:
    result: dict[str, dict] = {}
    (ROOT / "img").mkdir(exist_ok=True)
    for page in sorted(V1.glob("obekt-*.html")):
        src: str = page.read_text(encoding="utf-8")
        code_m = re.search(r"ID (\d{4})", src)
        if not code_m:
            continue
        code: str = code_m.group(1)
        about = re.search(r'<section aria-labelledby="h-ab" class="ob-sec">(.*?)</section>', src, re.S)
        paras: list[str] = re.findall(r"<p>(.*?)</p>", about.group(1), re.S) if about else []
        desc: str = text(paras[0]) if paras else ""
        features: list[str] = [f.strip() for f in text(paras[1]).split("·")] if len(paras) > 1 else []
        imgs_m = re.search(r'data-imgs="([^"]+)"', src)
        imgs: list[str] = json.loads(html.unescape(imgs_m.group(1))) if imgs_m else []
        photos: list[dict] = []
        for path in imgs:
            stem: str = Path(path).stem
            small: Path = V1 / "img" / f"{stem}-800.jpg"
            use: Path = small if small.exists() else V1 / path
            if not use.exists():
                continue
            dest_name: str = f"{stem}-800.jpg"
            shutil.copyfile(use, ROOT / "img" / dest_name)
            w, h = Image.open(use).size
            photos.append({"f": dest_name, "w": w, "h": h})
        result[code] = {"slug": page.stem.removeprefix("obekt-"), "desc": desc, "features": features, "photos": photos}
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    for code, item in sorted(result.items()):
        print(code, len(item["photos"]), "photos,", len(item["features"]), "features,", item["desc"][:70])


if __name__ == "__main__":
    main()
