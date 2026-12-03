"""Пары «эталон сверху / сборка снизу» по блокам для визуальной проверки. python3 tools/pairs.py <outdir>"""
import sys
from PIL import Image
out = sys.argv[1]
r = Image.open('source/01_reference_1440.png').convert('RGB'); g = Image.open('check/01_1440.png').convert('RGB')
boxes = {'hero': (240, 0, 1200, 720), 'about': (240, 720, 1200, 1540), 'muza': (240, 1560, 1440, 2340),
         'svc': (0, 2360, 1200, 3400), 'faq': (180, 3420, 1200, 4270)}
for n, box in boxes.items():
    a = r.crop(box); b = g.crop(box)
    c = Image.new('RGB', (a.width, a.height * 2 + 6), 'red'); c.paste(a, (0, 0)); c.paste(b, (0, a.height + 6))
    c.save(f'{out}/p_{n}.png')
