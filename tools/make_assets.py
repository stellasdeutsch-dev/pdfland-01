"""Собирает картинки сайта 01 из эталона source/01_reference_1440.png.
Запуск: python3 tools/make_assets.py <папка_с_вырезками>
Вырезки людей (hero_raw/about_raw/faq_raw.png) делает скил cutout (Apple Vision)."""
import sys, os, cv2, numpy as np
from PIL import Image
CUT = sys.argv[1]
OUT = 'assets/img/'
R = cv2.imread('source/01_reference_1440.png')

def text_mask(img, rects, thr=18, dil=3):
    m = np.zeros(img.shape[:2], np.uint8)
    blur = cv2.medianBlur(img, 21)
    d = np.abs(img.astype(int) - blur.astype(int)).sum(2)
    for x0, y0, x1, y1 in rects:
        sub = (d[y0:y1, x0:x1] > thr).astype(np.uint8) * 255
        m[y0:y1, x0:x1] = np.maximum(m[y0:y1, x0:x1], sub)
    return cv2.dilate(m, np.ones((dil * 2 + 1, dil * 2 + 1), np.uint8))

def rect_mask(shape, rects):
    m = np.zeros(shape[:2], np.uint8)
    for x0, y0, x1, y1 in rects: m[y0:y1, x0:x1] = 255
    return m

def inpaint(img, mask, r=9, soften=True):
    out = cv2.inpaint(img, mask, r, cv2.INPAINT_TELEA)
    if soften:
        bl = cv2.GaussianBlur(out, (0, 0), 6)
        mm = cv2.GaussianBlur(mask, (0, 0), 3)[..., None] / 255.0
        out = (out * (1 - mm) + bl * mm).astype(np.uint8)
    return out

def save_webp(bgr_or_bgra, name, q=88):
    if bgr_or_bgra.shape[2] == 4:
        im = Image.fromarray(cv2.cvtColor(bgr_or_bgra, cv2.COLOR_BGRA2RGBA))
    else:
        im = Image.fromarray(cv2.cvtColor(bgr_or_bgra, cv2.COLOR_BGR2RGB))
    im.save(OUT + name, 'WEBP', quality=q, method=6)
    print(name, im.size, os.path.getsize(OUT + name) // 1024, 'KB')

def shift(rects, dx, dy): return [(a - dx, b - dy, c - dx, d - dy) for a, b, c, d in rects]

# 01 hero background: всё без текста, кнопок, логотипа и плашек
hero = R[0:720].copy()
# скругление рамки Behance в верхних углах
corner = np.zeros(hero.shape[:2], np.uint8)
for (cx, sx) in [(1400, 1), (40, -1)]:
    for y in range(0, 42):
        for x in range(0, 42):
            px = cx + sx * x if sx > 0 else 40 - x
            if (x) ** 2 + (42 - y) ** 2 > 42 ** 2 and 0 <= px < 1440: pass
corner[0:45, 1395:1440] = 255
corner[0:45, 0:45] = 255
hero_text = [(280, 150, 668, 174), (278, 178, 735, 328), (318, 343, 705, 458), (1012, 200, 1162, 350)]
hero_solid = [(275, 18, 334, 88), (376, 28, 554, 80), (276, 480, 604, 582), (962, 425, 1102, 578), (686, 655, 754, 720)]
m = np.maximum(text_mask(hero, hero_text), rect_mask(hero.shape, hero_solid))
hb = inpaint(hero, m, 11)
hb = cv2.inpaint(hb, corner & (np.abs(hb.astype(int) - 255).sum(2) < 12).astype(np.uint8) * 255, 15, cv2.INPAINT_TELEA)
save_webp(hb, '01_img_01.webp')

# 03 about background
ab = R[720:1540].copy()
ab_rects = shift([(276, 972, 450, 1071), (325, 1147, 505, 1225), (422, 1259, 642, 1306), (802, 1175, 1164, 1365), (800, 1375, 1166, 1486)], 0, 720)
abm = np.maximum(rect_mask(ab.shape, ab_rects), text_mask(ab, shift([(780, 880, 1180, 1172)], 0, 720), thr=14, dil=4))
save_webp(inpaint(ab, abm, 15), '01_img_03.webp')

# люди: вырезка + закрашенная плашка с именем
def person(raw, rects, name, wq=90):
    im = cv2.imread(CUT + '/' + raw, cv2.IMREAD_UNCHANGED)
    rgb = im[..., :3].copy(); a = im[..., 3].copy()
    mk = rect_mask(im.shape, rects)
    rgb = inpaint(rgb, mk, 13)
    a[mk > 0] = np.maximum(a[mk > 0], 0)
    save_webp(np.dstack([rgb, a]), name, wq)
person('hero.png', [(325, 372, 462, 522)], '01_img_02.webp')      # ref offset (640,56)
person('about.png', [(0, 352, 194, 398)], '01_img_04.webp')       # ref offset (448,908)
person('faq.png', [(350, 218, 474, 356)], '01_img_13.webp')       # ref offset (225,3633)

# прямоугольные вырезки на ровном фоне
def crop(x0, y0, x1, y1, name):
    save_webp(R[y0:y1, x0:x1].copy(), name)
hand = R[1700:2265, 730:1157].copy()                 # рука с телефоном и пузырём сообщения
CARD = (144, 176, 148)                                # цвет карточки #94B090, BGR
hand[0:82, 0:140] = CARD                              # убрать хвосты заголовка
hand[458:492, 0:140] = CARD                           # слоган рисует HTML
hand[492:, 0:235] = CARD                              # кнопку и бокс покупки рисует HTML
hand[458:, 380:] = CARD                               # угол карточки оригинала справа внизу
hand[553:, :] = CARD                                  # нижний край карточки оригинала
# хвосты белого текста у левого края (буквы «е», «ия», точка) — маска по яркости и inpaint
m = np.zeros(hand.shape[:2], np.uint8)
zone = hand[280:458, 0:40].astype(int)
m[280:458, 0:40] = ((zone.sum(2) > 600) * 255).astype(np.uint8)
m = cv2.dilate(m, np.ones((5, 5), np.uint8))
hand = cv2.inpaint(hand, m, 7, cv2.INPAINT_TELEA)
save_webp(hand, '01_img_05.webp')
crop(372, 1982, 438, 2058, '01_img_06.webp')    # свечи

# декоративные: фон нормируется к белому, на сайте mix-blend-mode: multiply
def multiply_crop(x0, y0, x1, y1, name, border=4, card=None):
    c = R[y0:y1, x0:x1].astype(np.float64)
    h, w = c.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w]
    ring = np.zeros((h, w), bool)
    ring[:border] = ring[-border:] = True; ring[:, :border] = ring[:, -border:] = True
    # только светлые пиксели рамки считаются фоном
    light = c.sum(2) > 690
    inside = np.zeros((h, w), bool)
    if card:  # серая карточка #F2F2F2 под картинкой: там фон известен
        cx0, cy0, cx1, cy1 = card
        inside[max(cy0 - y0, 0):max(cy1 - y0, 0), max(cx0 - x0, 0):max(cx1 - x0, 0)] = True
    sel = ring & light & ~inside
    X = np.stack([np.ones(sel.sum()), xs[sel] / w, ys[sel] / h, (xs[sel] / w) ** 2, (ys[sel] / h) ** 2, xs[sel] * ys[sel] / w / h], 1)
    Xa = np.stack([np.ones(h * w), xs.ravel() / w, ys.ravel() / h, (xs.ravel() / w) ** 2, (ys.ravel() / h) ** 2, xs.ravel() * ys.ravel() / w / h], 1)
    bg = np.zeros_like(c)
    for ch in range(3):
        coef, *_ = np.linalg.lstsq(X, c[..., ch][sel], rcond=None)
        bg[..., ch] = (Xa @ coef).reshape(h, w)
    bg[inside] = 242
    out = np.clip(c / np.clip(bg, 1, 255) * 255, 0, 255).astype(np.uint8)
    if card:  # убрать почти белые следы края карточки и оттенок фона
        out[(out > 236).all(2)] = 255
    save_webp(out, name)
multiply_crop(275, 18, 334, 88, '01_img_14.webp')       # логотип-звезда
multiply_crop(1150, 1620, 1440, 1790, '01_img_07.webp') # розовая лента справа от «Музы»
multiply_crop(0, 2180, 420, 2460, '01_img_08.webp')     # розовая лента снизу слева
multiply_crop(0, 2680, 180, 3170, '01_img_09.webp')     # зелёная лента слева
multiply_crop(1170, 2920, 1440, 3100, '01_img_10.webp') # зелёная лента справа
multiply_crop(270, 2545, 660, 2990, '01_img_11.webp', card=(530, 2612, 1158, 2968))   # круг с надписью и тень телефона
# планшет лежит поверх серой карточки: прозрачность по контуру планшета (четырёхугольник в перспективе),
# круг с надписью — отдельной картинкой под карточкой
def poly_crop(x0, y0, x1, y1, pts, name, round_r=0):
    c = R[y0:y1, x0:x1].copy()
    m = np.zeros(c.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.array(pts, np.int32)], 255, lineType=cv2.LINE_AA)
    if round_r:  # скруглить углы корпуса
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * round_r + 1, 2 * round_r + 1)))
    m = cv2.GaussianBlur(m, (0, 0), 1.0)
    save_webp(np.dstack([c, m]), name)
TABLET = [(7, 88), (367, 39), (459, 246), (100, 333)]
poly_crop(235, 3000, 705, 3385, TABLET, '01_img_12.webp')
multiply_crop(235, 3000, 690, 3385, '01_img_15.webp', card=(530, 3005, 1158, 3362))   # зелёный круг «Личное наставничество»
# телефон поверх серой карточки (как планшет); под ним остаётся 01_img_11 с кругом
PHONE = [(15, 36), (189, 11), (241, 367), (64, 394)]
poly_crop(330, 2545, 600, 2950, PHONE, '01_img_16.webp', round_r=24)
