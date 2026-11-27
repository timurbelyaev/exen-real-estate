"""Tile a long screenshot into side-by-side columns for review."""
import sys
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
ch = int(sys.argv[3]) if len(sys.argv) > 3 else 1700
im = Image.open(src); w, h = im.size
n = (h + ch - 1) // ch
sheet = Image.new("RGB", (w * n + 12 * (n - 1), ch), "white")
for i in range(n):
    sheet.paste(im.crop((0, i * ch, w, min(h, (i + 1) * ch))), (i * (w + 12), 0))
sheet.save(dst)
print(im.size, n)
