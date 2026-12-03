"""Сверка скриншота сборки с эталоном (аналог `compare -metric AE -fuzz 8%`).
python3 tools/compare.py source/01_reference_1440.png check/01_1440.png check/01_diff.png [check/01_side.png]
Печатает число отличающихся пикселей (AE) и долю; сохраняет карту отличий и картинку «оригинал | сборка | отличия»."""
import sys
import numpy as np
from PIL import Image

ref_p, got_p, diff_p = sys.argv[1:4]
side_p = sys.argv[4] if len(sys.argv) > 4 else None
ref = Image.open(ref_p).convert('RGB')
got = Image.open(got_p).convert('RGB')
h = min(ref.height, got.height)
w = min(ref.width, got.width)
a = np.asarray(ref.crop((0, 0, w, h))).astype(np.int32)
b = np.asarray(got.crop((0, 0, w, h))).astype(np.int32)
# fuzz 8%: расстояние в RGB, нормированное на максимум
dist = np.sqrt(((a - b) ** 2).sum(2)) / (np.sqrt(3) * 255)
bad = dist > 0.08
ae = int(bad.sum())
print(f'AE={ae} of {w*h} ({ae / (w*h) * 100:.2f}%)  sizes ref={ref.size} got={got.size}')
# по полосам 200 px
for y in range(0, h, 200):
    part = bad[y:y + 200]
    print(f'  y {y:4d}-{min(y+200, h):4d}: {part.mean() * 100:5.1f}%')
vis = (np.asarray(ref.crop((0, 0, w, h))).astype(np.float32) * 0.3 + 178).astype(np.uint8)
vis[bad] = [230, 30, 30]
Image.fromarray(vis).save(diff_p)
if side_p:
    side = Image.new('RGB', (w * 3, h), 'white')
    side.paste(ref.crop((0, 0, w, h)), (0, 0))
    side.paste(got.crop((0, 0, w, h)), (w, 0))
    side.paste(Image.fromarray(vis), (w * 2, 0))
    side.save(side_p)
