"""Ikony przedmiotów AXON w 32x32 (v2).

Zamiast ręcznie stawianych pikseli 16x16: kształty (maski) + rampy kolorów + oświetlenie z lewej góry.
Każda część ma swoją „wysokość” (fazowana krawędź, walec albo płaska blacha), z której liczymy normalną,
jasność kwantyzujemy do rampy materiału (5-7 odcieni, jak w ręcznym pixel arcie), a na końcu:
- jasna krawędź od strony światła, ciemniejsza od cienia,
- kolorowy obrys (ciemniejszy odcień materiału, nie czysta czerń), od dołu i z prawej mocniejszy,
- drobne rysy i wytarcia, rdza tylko jako akcent.
Ikona czyta się w slocie: wyraźna sylwetka, 3 poziomy jasności, jeden kolor akcentu.
"""
import math
import random
import numpy as np
from PIL import Image, ImageDraw

N = 32
LIGHT = np.array([-0.55, -0.62, 0.56])
LIGHT = LIGHT / np.linalg.norm(LIGHT)

# rampy: od najciemniejszego do najjaśniejszego
RAMP = {
    'steel':  [(34, 38, 46), (58, 64, 74), (86, 94, 106), (120, 128, 140), (158, 166, 176), (198, 204, 212), (236, 240, 244)],
    'dsteel': [(24, 26, 32), (40, 44, 52), (60, 66, 76), (84, 92, 104), (112, 120, 132), (148, 156, 166)],
    'iron':   [(40, 40, 44), (68, 68, 72), (100, 100, 104), (136, 136, 140), (176, 176, 178), (214, 214, 214), (244, 244, 240)],
    'hqm':    [(30, 44, 58), (46, 70, 88), (66, 100, 120), (94, 136, 156), (132, 176, 192), (178, 214, 224), (226, 244, 248)],
    'copper': [(56, 26, 16), (96, 46, 26), (140, 72, 38), (182, 106, 56), (214, 146, 84), (240, 188, 128)],
    'brass':  [(64, 44, 14), (110, 80, 28), (156, 120, 44), (198, 162, 70), (230, 202, 112), (250, 236, 170)],
    'rust':   [(52, 24, 14), (86, 40, 22), (122, 60, 30), (156, 84, 42), (186, 114, 62)],
    'powder': [(24, 24, 26), (42, 42, 46), (62, 62, 66), (86, 86, 90), (112, 112, 116), (140, 140, 144)],
    'paper':  [(70, 92, 120), (96, 124, 156), (124, 156, 190), (156, 186, 214), (196, 216, 234)],
    'sulfur': [(92, 78, 14), (140, 120, 26), (186, 166, 44), (222, 206, 78), (246, 236, 140)],
    'wood':   [(46, 28, 16), (76, 48, 28), (110, 72, 42), (146, 100, 60), (182, 134, 84), (212, 170, 116)],
    'olive':  [(30, 36, 20), (48, 58, 32), (68, 82, 46), (92, 108, 62), (120, 138, 84), (156, 172, 112)],
    'red':    [(58, 16, 14), (98, 28, 22), (140, 44, 34), (180, 66, 50), (214, 104, 82)],
    'cloth':  [(60, 50, 36), (90, 76, 56), (122, 106, 80), (154, 138, 108), (186, 172, 142), (214, 204, 178)],
}


class Part:
    def __init__(self, mask, ramp, kind='bevel', bevel=2.0, axis=None, bias=0.0, rim=True):
        self.mask, self.ramp, self.kind, self.bevel, self.axis, self.bias, self.rim = mask, ramp, kind, bevel, axis, bias, rim
        self.idx = None          # wynik: indeksy rampy


def mask_poly(pts):
    im = Image.new('L', (N, N), 0)
    ImageDraw.Draw(im).polygon([tuple(p) for p in pts], fill=255)
    return np.array(im) > 0


def mask_ellipse(cx, cy, rx, ry):
    yy, xx = np.mgrid[0:N, 0:N]
    return ((xx + 0.5 - cx) / rx) ** 2 + ((yy + 0.5 - cy) / ry) ** 2 <= 1.0


def mask_rect(x0, y0, x1, y1):
    m = np.zeros((N, N), bool)
    m[max(0, y0):min(N, y1), max(0, x0):min(N, x1)] = True
    return m


def mask_rrect(x0, y0, x1, y1, r=1.5):
    yy, xx = np.mgrid[0:N, 0:N] + 0.5
    cx = np.clip(xx, x0 + r, x1 - r)
    cy = np.clip(yy, y0 + r, y1 - r)
    return (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r + 0.01


def mask_capsule(p0, p1, r):
    """Pręt / rura od p0 do p1 o promieniu r (w pikselach)."""
    yy, xx = np.mgrid[0:N, 0:N] + 0.5
    a, b = np.array(p0, float), np.array(p1, float)
    d = b - a
    L2 = max(1e-6, d @ d)
    t = np.clip(((xx - a[0]) * d[0] + (yy - a[1]) * d[1]) / L2, 0, 1)
    px, py = a[0] + t * d[0], a[1] + t * d[1]
    return (xx - px) ** 2 + (yy - py) ** 2 <= r * r


def mask_gear(cx, cy, r, teeth, depth=2.2, hole=2.0, phase=0.0):
    yy, xx = np.mgrid[0:N, 0:N] + 0.5
    dx, dy = xx - cx, yy - cy
    rr = np.hypot(dx, dy)
    ang = np.arctan2(dy, dx) + phase
    tooth = (np.cos(ang * teeth) > 0.05)
    outer = np.where(tooth, r, r - depth)
    return (rr <= outer) & (rr >= hole)


def dist_inside(mask):
    """Odległość (w pikselach, metryka 8-sąsiedztwa ~) od krawędzi maski, bez scipy."""
    d = np.zeros(mask.shape, float)
    cur = mask.copy()
    k = 0
    while cur.any() and k < 16:
        k += 1
        d[cur] = k
        p = np.pad(cur, 1)
        cur = cur & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
    return d


def height(part):
    m = part.mask
    if part.kind == 'flat':
        h = np.zeros(m.shape)
        h[m] = 1
        h = h + 0.0
        d = dist_inside(m)
        return np.minimum(d, 1.2) / 1.2
    if part.kind == 'cyl':
        # walec wzdłuż osi (dx, dy): wysokość = sqrt(1 - s^2), s = pozycja w poprzek
        ax = np.array(part.axis, float)
        ax /= np.linalg.norm(ax)
        nx = np.array([-ax[1], ax[0]])
        yy, xx = np.mgrid[0:N, 0:N] + 0.5
        s = xx * nx[0] + yy * nx[1]
        if not m.any():
            return np.zeros(m.shape)
        lo, hi = s[m].min() - 0.5, s[m].max() + 0.5
        u = (s - lo) / max(1e-6, hi - lo) * 2 - 1
        h = np.sqrt(np.clip(1 - u * u, 0, 1)) * (hi - lo) / 2
        return h * m
    d = dist_inside(m)
    return np.minimum(d, part.bevel) / part.bevel * part.bevel


def shade_part(part, rnd):
    h = height(part)
    gy, gx = np.gradient(h)
    nrm = np.stack([-gx, -gy, np.ones_like(h) * 0.9], -1)
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    lam = nrm @ LIGHT
    n = len(RAMP[part.ramp])
    v = (lam - 0.15) / 0.85 + part.bias
    noise = np.array([[rnd.uniform(-0.035, 0.035) for _ in range(N)] for _ in range(N)])
    idx = np.clip(np.round((v + noise) * (n - 1) * 0.9 + 0.5), 0, n - 1).astype(int)
    if part.rim:      # krawędź od strony światła +1, od cienia -1
        m = part.mask
        p = np.pad(m, 1)
        up_left = m & (~p[:-2, 1:-1] | ~p[1:-1, :-2])
        down_right = m & (~p[2:, 1:-1] | ~p[1:-1, 2:])
        idx = np.where(up_left & ~down_right, np.minimum(idx + 1, n - 1), idx)
        idx = np.where(down_right, np.maximum(idx - 1, 0), idx)
    part.idx = idx
    return idx


class Icon:
    def __init__(self, seed=0):
        self.parts = []
        self.rnd = random.Random(seed)
        self.post = []   # (x, y, ramp, idx) detale nanoszone na końcu

    def add(self, mask, ramp, **kw):
        p = Part(mask, ramp, **kw)
        self.parts.append(p)
        return p

    def px(self, x, y, ramp, i):
        self.post.append((x, y, ramp, i))

    def line(self, p0, p1, ramp, i):
        x0, y0 = p0
        x1, y1 = p1
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for k in range(n):
            t = k / max(1, n - 1)
            self.px(int(round(x0 + (x1 - x0) * t)), int(round(y0 + (y1 - y0) * t)), ramp, i)

    def render(self, outline=True):
        img = np.zeros((N, N, 4), np.uint8)
        owner = -np.ones((N, N), int)
        for k, p in enumerate(self.parts):
            idx = shade_part(p, self.rnd)
            r = np.array(RAMP[p.ramp], np.uint8)
            img[p.mask, :3] = r[idx[p.mask]]
            img[p.mask, 3] = 255
            owner[p.mask] = k
        for x, y, ramp, i in self.post:
            if 0 <= x < N and 0 <= y < N and img[y, x, 3]:
                r = RAMP[ramp]
                img[y, x, :3] = r[max(0, min(len(r) - 1, i if i >= 0 else len(r) + i))]
        if outline:
            a = img[..., 3] > 0
            p = np.pad(a, 1)
            po = np.pad(owner, 1, constant_values=-1)
            out = ~a & (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:])
            ys, xs = np.where(out)
            for y, x in zip(ys, xs):
                # kolor obrysu: najciemniejszy odcień sąsiedniej części; od dołu/prawej jeszcze ciemniej
                nb = [po[y + 1 + dy, x + 1 + dx] for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                nb = [o for o in nb if o >= 0]
                ramp = RAMP[self.parts[nb[0]].ramp]
                c = np.array(ramp[0], float)
                below_right = po[y, x + 1] >= 0 or po[y + 1, x] >= 0     # część jest nad / na lewo
                c = c * (0.55 if below_right else 0.8)
                img[y, x, :3] = c.astype(np.uint8)
                img[y, x, 3] = 255
        return Image.fromarray(img, 'RGBA')


# ------------------------------------------------------------------ ikony
I32 = {}


def gears():
    ic = Icon(3)
    ic.add(mask_gear(12.5, 12.5, 10.5, 9, depth=2.6, hole=3.2, phase=0.2), 'steel', bevel=2.5)
    m2 = mask_gear(23.0, 23.0, 7.2, 7, depth=2.2, hole=2.2, phase=0.5)
    ic.add(m2, 'copper', bevel=2.0)
    # piasta i otwory odciążające dużego koła
    ic.add(mask_ellipse(12.5, 12.5, 4.6, 4.6) & ~mask_ellipse(12.5, 12.5, 3.2, 3.2), 'steel', bevel=1.0, bias=0.12)
    for a in range(4):
        t = a * math.pi / 2 + 0.6
        cx, cy = 12.5 + 7.0 * math.cos(t), 12.5 + 7.0 * math.sin(t)
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            ic.px(int(cx) + dx - 1, int(cy) + dy - 1, 'steel', 0)
    ic.px(22, 22, 'copper', 0); ic.px(23, 22, 'copper', 0); ic.px(22, 23, 'copper', 0); ic.px(23, 23, 'copper', 0)
    for x, y in ((6, 18), (7, 18), (17, 6), (18, 7)):     # wytarcia / rdza akcentem
        ic.px(x, y, 'rust', 2)
    return ic.render()


def spring():
    """Sprężyna: zwoje jako elipsy, tylna połówka ciemna (widać ją przez prześwit), przednia jasna."""
    ic = Icon(5)
    yy, xx = np.mgrid[0:N, 0:N] + 0.5
    cx, rx, ry, w = 16.0, 8.6, 2.6, 1.35
    ys = [6.5 + i * 4.3 for i in range(6)]
    def ring(cy, front):
        r = np.hypot((xx - cx) / rx, (yy - cy) / ry)
        m = (r <= 1 + w / ry * 0.55) & (r >= 1 - w / ry * 0.55)
        return m & ((yy >= cy) if front else (yy < cy))
    for cy in ys:
        ic.add(ring(cy - 0.8, False), 'dsteel', kind='flat', bias=-0.1, rim=False)
    for cy in ys:
        ic.add(ring(cy, True), 'steel', kind='cyl', axis=(1, 0.0001), bias=0.05)
    return ic.render()


def pipe():
    """Rura z gwintowanymi końcówkami i ciemnym wylotem; lekka rdza w środku."""
    ic = Icon(7)
    ax = (1, -1)
    ic.add(mask_capsule((7, 25), (24, 8), 3.3), 'iron', kind='cyl', axis=ax)
    for c in ((8.5, 23.5), (22.5, 9.5)):
        ic.add(mask_capsule((c[0] - 1.6, c[1] + 1.6), (c[0] + 1.6, c[1] - 1.6), 3.9), 'dsteel', kind='cyl', axis=ax, bias=0.15)
    ic.add(mask_ellipse(25.0, 7.0, 2.3, 2.3), 'dsteel', kind='flat', bias=-0.6, rim=False)
    for k in range(5):
        ic.px(13 + k, 18 - k, 'rust', 2 + (k % 2))
    return ic.render()


def screw():
    ic = Icon(11)
    ax = (1, -1)
    ic.add(mask_capsule((9, 23), (21, 11), 2.6), 'steel', kind='cyl', axis=ax)
    for k in range(6):                       # gwint: ukośne jasne/ciemne pasy
        c = (10.5 + k * 1.9, 21.5 - k * 1.9)
        ic.line((c[0] - 2, c[1] - 2), (c[0] + 2, c[1] + 2), 'steel', 1)
    ic.add(mask_poly([(4, 28), (7, 23), (10, 26)]), 'steel', bevel=1.0, bias=-0.05)      # czubek
    head = mask_ellipse(23.5, 8.5, 5.4, 5.4)
    ic.add(head, 'steel', bevel=2.2, bias=0.1)
    ic.line((20, 11), (26, 5), 'steel', 0)                   # nacięcie
    ic.line((21, 11), (26, 6), 'steel', 1)
    return ic.render()


def metal_fragments():
    ic = Icon(17)
    shards = [[(5, 12), (11, 7), (14, 12), (9, 16)], [(15, 6), (21, 4), (23, 10), (17, 11)],
              [(18, 14), (26, 12), (27, 19), (20, 20)], [(6, 20), (13, 18), (15, 25), (8, 27)],
              [(16, 23), (22, 22), (21, 28)]]
    for i, s in enumerate(shards):
        ic.add(mask_poly(s), 'iron', bevel=1.3, bias=0.05 * (i % 3 - 1))
    ic.px(10, 12, 'rust', 2); ic.px(21, 17, 'rust', 3); ic.px(11, 22, 'rust', 2)
    return ic.render()


def ingot(ramp, seed, mark=None, glint=True):
    ic = Icon(seed)
    top = mask_poly([(4, 15), (16, 9), (28, 13), (16, 19)])
    front = mask_poly([(4, 15), (16, 19), (16, 25), (4, 21)])
    side = mask_poly([(16, 19), (28, 13), (28, 19), (16, 25)])
    ic.add(front, ramp, kind='flat', bias=-0.15)
    ic.add(side, ramp, kind='flat', bias=-0.4)
    ic.add(top, ramp, kind='flat', bias=0.35)
    if glint:
        ic.line((8, 14), (15, 17), ramp, -1)
        ic.line((17, 11), (21, 13), ramp, -1)
    if mark:          # wybity znak na wierzchu
        for x, y in mark:
            ic.px(x, y, ramp, 1)
    return ic


def hqm():
    ic = ingot('hqm', 13)
    for x, y in ((9, 20), (12, 21), (21, 19)):
        ic.px(x, y, 'hqm', 1)
    return ic.render()


def steel():
    """Stal to ciemny dwuteownik, żeby nie wyglądała jak sztabka żelaza."""
    ic = Icon(23)
    # ściany z prawej (cień), od góry: półka, środnik, dolna półka
    ic.add(mask_poly([(14, 11), (28, 5), (28, 8), (14, 14)]), 'dsteel', kind='flat', bias=-0.25)
    ic.add(mask_poly([(11, 14), (25, 8), (25, 15), (11, 21)]), 'dsteel', kind='flat', bias=-0.35)
    ic.add(mask_poly([(11, 21), (25, 15), (28, 15), (14, 21)]), 'dsteel', kind='flat', bias=0.25)
    ic.add(mask_poly([(14, 21), (28, 15), (28, 18), (14, 24)]), 'dsteel', kind='flat', bias=-0.25)
    # wierzch
    ic.add(mask_poly([(4, 11), (18, 5), (28, 5), (14, 11)]), 'dsteel', kind='flat', bias=0.45)
    # przekrój „I” z przodu
    ic.add(mask_rect(4, 11, 15, 15), 'dsteel', bevel=1.0, bias=0.1)
    ic.add(mask_rect(7, 15, 12, 21), 'dsteel', bevel=1.0)
    ic.add(mask_rect(4, 21, 15, 25), 'dsteel', bevel=1.0, bias=0.1)
    for x, y in ((18, 8), (23, 7)):
        ic.px(x, y, 'dsteel', 1)
    return ic.render()


def scrap():
    ic = Icon(21)
    ic.add(mask_poly([(3, 20), (10, 12), (20, 14), (27, 9), (29, 18), (21, 26), (9, 27)]), 'rust', bevel=1.6)
    ic.add(mask_poly([(6, 21), (11, 16), (19, 18), (17, 22), (9, 24)]), 'iron', bevel=1.0, bias=-0.1)   # odkryta blacha
    ic.add(mask_gear(10.5, 9.5, 7.0, 8, depth=2.0, hole=2.0, phase=0.3), 'steel', bevel=1.8)
    ic.add(mask_capsule((20, 25), (27, 21), 1.8), 'steel', kind='cyl', axis=(7, -4))
    ic.add(mask_rrect(18, 23, 22, 28, 1.0), 'dsteel', bevel=1.0)
    for x, y in ((14, 20), (22, 15), (25, 13)):
        ic.px(x, y, 'rust', 0)
    return ic.render()


def gunpowder():
    ic = Icon(23)
    ic.add(mask_ellipse(16, 23, 12.5, 6.0) | mask_poly([(6, 22), (16, 9), (26, 22)]), 'powder', bevel=4.0, bias=0.2)
    r = random.Random(4)
    for _ in range(26):
        x, y = r.randint(7, 25), r.randint(13, 27)
        ic.px(x, y, 'powder', r.choice([0, -1, 4]))
    for x, y in ((5, 28), (27, 27), (9, 29), (24, 29)):
        ic.add(mask_rect(x, y, x + 1, y + 1), 'powder', kind='flat', rim=False)
    return ic.render()


def cloth():
    ic = Icon(29)
    ic.add(mask_rrect(4, 15, 28, 27, 3), 'cloth', bevel=2.5, bias=-0.1)
    ic.add(mask_rrect(5, 8, 27, 19, 3), 'cloth', bevel=2.5, bias=0.05)
    for x in range(7, 26, 2):                      # szew
        ic.px(x, 10, 'cloth', 1)
    for y in (13, 21):
        ic.line((7, y), (25, y + 1), 'cloth', 2)
    ic.add(mask_rect(14, 7, 18, 28), 'olive', kind='flat', bias=0.0)   # sznurek / opaska
    return ic.render()


def stock():
    ic = Icon(31)
    ic.add(mask_poly([(3, 9), (20, 13), (29, 13), (29, 18), (20, 19), (9, 26), (3, 26)]), 'wood', bevel=2.2)
    ic.add(mask_rrect(2, 8, 5, 27, 1.0), 'dsteel', bevel=1.0)        # stopka
    ic.add(mask_rect(26, 12, 30, 19), 'dsteel', kind='flat')        # okucie
    for k in range(3):
        ic.line((9 + k * 3, 14 + k), (13 + k * 3, 15 + k), 'wood', 1)
    ic.px(23, 16, 'brass', 3); ic.px(24, 16, 'brass', 2)
    return ic.render()


def rivet():
    ic = Icon(37)
    for cx, cy in ((10, 10), (22, 10), (10, 22), (22, 22)):
        ic.add(mask_rect(cx - 1, cy, cx + 2, cy + 6), 'dsteel', kind='cyl', axis=(0, 1))
        ic.add(mask_ellipse(cx + 0.5, cy + 0.5, 4.2, 3.2), 'steel', bevel=2.2, bias=0.1)
    return ic.render()


def silencer():
    ic = Icon(41)
    ax = (1, -1)
    ic.add(mask_capsule((6, 26), (24, 8), 4.4), 'dsteel', kind='cyl', axis=ax)
    for k in range(5):
        c = (10 + k * 3.3, 22 - k * 3.3)
        ic.line((c[0] - 3, c[1] - 3), (c[0] + 3, c[1] + 3), 'dsteel', 1)
    ic.add(mask_ellipse(25.5, 6.5, 2.4, 2.4), 'dsteel', kind='flat', bias=-0.8, rim=False)
    ic.add(mask_capsule((4, 28), (6, 26), 3.0), 'steel', kind='cyl', axis=ax)     # gwint
    return ic.render()


def scope():
    ic = Icon(43)
    ax = (1, -1)
    ic.add(mask_capsule((7, 24), (24, 7), 3.2), 'dsteel', kind='cyl', axis=ax)
    ic.add(mask_capsule((4, 27), (8, 23), 4.6), 'dsteel', kind='cyl', axis=ax, bias=0.1)
    ic.add(mask_capsule((22, 9), (26, 5), 4.6), 'dsteel', kind='cyl', axis=ax, bias=0.1)
    ic.add(mask_ellipse(27, 4.5, 2.6, 2.6), 'hqm', kind='flat', bias=0.2)      # soczewka
    ic.px(26, 4, 'hqm', -1)
    for c in ((12, 19), (18, 13)):                     # montaż
        ic.add(mask_rect(c[0] + 1, c[1] + 2, c[0] + 4, c[1] + 6), 'steel', kind='flat', bias=-0.2)
    ic.add(mask_rect(15, 15, 18, 18), 'steel', bevel=1.0)          # pokrętło
    return ic.render()


def gun_body(seed, length, grip=True, mag=None, stock_w=0, wood=None, rail=False, barrel=0, xs=None, scope=False):
    """Korpus broni z boku (lufa w prawo): zamek, chwyt, spust, opcjonalnie magazynek, kolba, drewno."""
    ic = Icon(seed)
    x0 = 16 - length // 2 if xs is None else xs
    x1 = x0 + length
    if stock_w:
        ic.add(mask_poly([(1, 10), (x0 + 1, 11), (x0 + 1, 17), (5, 21), (1, 21)]), wood or 'dsteel', bevel=1.6)
    if grip:
        ic.add(mask_poly([(x0 + 3, 15), (x0 + 9, 15), (x0 + 8, 27), (x0 + 2, 27)]), 'dsteel', bevel=1.6, bias=-0.05)
        ic.add(mask_rect(x0 + 9, 16, x0 + 14, 17), 'dsteel', kind='flat')
        ic.add(mask_rect(x0 + 13, 16, x0 + 14, 21), 'dsteel', kind='flat')
        ic.add(mask_rect(x0 + 9, 20, x0 + 14, 21), 'dsteel', kind='flat')
    if mag:
        ic.add(mask_poly([(mag, 15), (mag + 4, 15), (mag + 6, 27), (mag + 2, 27)]), 'dsteel', bevel=1.2, bias=-0.15)
    ic.add(mask_rrect(x0, 9, x1, 16, 1.0), 'steel', bevel=2.0)
    if wood:
        ic.add(mask_rrect(x1 - 9, 12, x1 - 1, 17, 1.0), wood, bevel=1.4)
    if barrel:
        ic.add(mask_rect(x1, 11, min(N, x1 + barrel), 13), 'dsteel', kind='cyl', axis=(1, 0))
    if rail:
        for x in range(x0 + 2, x1 - 1, 2):
            ic.add(mask_rect(x, 7, x + 1, 9), 'dsteel', kind='flat', rim=False)
    if scope:
        ic.add(mask_capsule((x0 + 4, 5), (x0 + 13, 5), 2.0), 'dsteel', kind='cyl', axis=(1, 0))
        ic.add(mask_rect(x0 + 13, 3, x0 + 15, 8), 'dsteel', kind='flat')
        ic.px(x0 + 14, 5, 'hqm', -1)
    ic.line((x0 + 2, 11), (x1 - 3, 11), 'steel', -1)
    ic.add(mask_rect(x0 + length // 2, 12, x0 + length // 2 + 4, 14), 'dsteel', kind='flat', bias=-0.5, rim=False)  # okno wyrzutu
    return ic.render()


def pump_mechanism():
    ic = Icon(47)
    ic.add(mask_rect(2, 13, 30, 16), 'dsteel', kind='cyl', axis=(1, 0))            # rura magazynka
    ic.add(mask_rect(2, 9, 30, 12), 'steel', kind='cyl', axis=(1, 0))              # lufa
    ic.add(mask_rrect(9, 12, 23, 20, 2.0), 'wood', bevel=2.0)                       # czółenko
    for x in range(11, 22, 2):
        ic.line((x, 14), (x, 18), 'wood', 1)
    ic.add(mask_rect(5, 12, 7, 18), 'steel', kind='flat')
    ic.add(mask_rect(25, 12, 27, 18), 'steel', kind='flat')
    return ic.render()


def rusty_tools():
    ic = Icon(53)
    # klucz płaski
    ic.add(mask_capsule((7, 25), (22, 10), 2.2), 'rust', kind='cyl', axis=(1, -1))
    ic.add(mask_ellipse(24, 8, 5, 5) & ~mask_poly([(24, 8), (31, 1), (31, 8)]), 'rust', bevel=1.6)
    ic.add(mask_ellipse(6, 26, 3.4, 3.4) & ~mask_ellipse(6, 26, 1.5, 1.5), 'rust', bevel=1.2)
    # śrubokręt
    ic.add(mask_capsule((10, 7), (20, 17), 1.0), 'iron', kind='cyl', axis=(1, 1))
    ic.add(mask_capsule((20, 17), (27, 24), 2.4), 'red', kind='cyl', axis=(1, 1))
    for x, y in ((12, 20), (17, 15), (22, 9)):
        ic.px(x, y, 'iron', 2)
    return ic.render()


def repair_kit():
    ic = Icon(59)
    ic.add(mask_rrect(3, 10, 29, 27, 2.5), 'olive', bevel=2.2)
    ic.add(mask_rect(3, 15, 29, 16), 'olive', kind='flat', bias=-0.5, rim=False)
    ic.add(mask_rrect(11, 5, 21, 11, 2) & ~mask_rect(13, 7, 19, 11), 'dsteel', bevel=1.0)   # rączka
    for x0 in (5, 25):
        ic.add(mask_rect(x0, 14, x0 + 2, 18), 'steel', kind='flat')            # zatrzaski
    # klucz na wieku (żółty szablon)
    ic.line((11, 24), (20, 18), 'sulfur', 3)
    ic.line((12, 24), (21, 18), 'sulfur', 2)
    ic.add(mask_ellipse(21.5, 17.5, 2.0, 2.0), 'sulfur', kind='flat', bias=0.2)
    return ic.render()


def tech_notes():
    ic = Icon(61)
    ic.add(mask_rrect(5, 3, 26, 29, 1.5), 'paper', bevel=1.6, bias=-0.2)
    ic.add(mask_rect(8, 5, 26, 27), 'cloth', kind='flat', bias=0.45)          # kartki
    for y in range(9, 26, 3):
        ic.line((10, y), (23, y), 'paper', 1)
    for y in range(5, 28, 3):                                                 # spirala
        ic.add(mask_rect(4, y, 7, y + 1), 'steel', kind='flat', rim=False)
    ic.add(mask_rect(20, 1, 22, 9), 'red', kind='flat')                          # zakładka
    ic.line((11, 15), (16, 15), 'red', 2)
    return ic.render()


def blueprint():
    ic = Icon(67)
    ic.add(mask_rect(5, 5, 27, 27), 'paper', kind='flat', bias=-0.1)
    ic.add(mask_capsule((4, 5), (28, 5), 2.6), 'paper', kind='cyl', axis=(1, 0), bias=0.1)   # zwój u góry
    ic.add(mask_capsule((4, 27), (28, 27), 2.6), 'paper', kind='cyl', axis=(1, 0), bias=0.0)
    for x, y, w, h in ((9, 10, 9, 6), (20, 12, 4, 8), (9, 19, 7, 4)):
        ic.line((x, y), (x + w, y), 'paper', -1); ic.line((x, y + h), (x + w, y + h), 'paper', -1)
        ic.line((x, y), (x, y + h), 'paper', -1); ic.line((x + w, y), (x + w, y + h), 'paper', -1)
    ic.line((18, 13), (20, 13), 'paper', -1)
    return ic.render()


def korpus_granatu():
    ic = Icon(71)
    ic.add(mask_ellipse(16, 18, 9, 10.5), 'olive', bevel=4.0)
    for y in (12, 17, 22):
        ic.line((8, y), (24, y), 'olive', 1)
    for x in (12, 16, 20):
        ic.line((x, 9), (x, 27), 'olive', 1)
    ic.add(mask_rect(13, 4, 19, 9), 'dsteel', bevel=1.0)
    ic.add(mask_ellipse(16, 4, 3, 1.5), 'dsteel', kind='flat', bias=-0.6, rim=False)   # otwór na zapalnik
    return ic.render()


def zapalnik():
    ic = Icon(73)
    ic.add(mask_poly([(14, 8), (18, 8), (26, 26), (23, 28)]), 'olive', bevel=1.2)        # łyżka
    ic.add(mask_rrect(11, 8, 20, 18, 1.5), 'iron', bevel=1.6)                               # korpus
    ic.add(mask_rect(13, 18, 18, 25), 'brass', kind='cyl', axis=(0, 1))                    # gwint
    for y in (19, 21, 23):
        ic.line((13, y), (17, y), 'brass', 1)
    ring = mask_ellipse(7.5, 9, 5, 5) & ~mask_ellipse(7.5, 9, 3.4, 3.4)
    ic.add(ring, 'steel', bevel=1.0)                                                       # zawleczka
    ic.add(mask_rect(10, 11, 13, 12), 'steel', kind='flat')
    return ic.render()


def plastik():
    ic = Icon(79)
    ic.add(mask_rrect(3, 9, 29, 25, 1.5), 'cloth', bevel=1.8, bias=-0.05)
    ic.add(mask_rect(3, 13, 29, 21), 'olive', kind='flat', bias=0.0)          # owijka
    for x in (8, 15, 22):                                                    # „napisy” na owijce
        ic.add(mask_rect(x, 15, x + 4, 16), 'olive', kind='flat', bias=0.5, rim=False)
        ic.add(mask_rect(x, 18, x + 3, 19), 'olive', kind='flat', bias=0.5, rim=False)
    for y in (12, 22):
        ic.line((3, y), (28, y), 'cloth', 1)
    return ic.render()


def uklad_czasowy():
    ic = Icon(83)
    ic.add(mask_rrect(4, 6, 28, 22, 1.5), 'olive', bevel=1.4, bias=-0.25)          # płytka
    ic.add(mask_rect(8, 9, 24, 16), 'powder', kind='flat', bias=-0.6)            # wyświetlacz
    for i, x in enumerate((9, 13, 18, 22)):                                      # cyfry LED
        ic.add(mask_rect(x, 10, x + 2, 15) & ~mask_rect(x, 12, x + 1, 13) if i % 2 else mask_rect(x, 10, x + 2, 15),
               'red', kind='flat', bias=0.5, rim=False)
    ic.add(mask_rect(16, 11, 17, 12) | mask_rect(16, 13, 17, 14), 'red', kind='flat', bias=0.5, rim=False)
    for x in (8, 12, 20):
        ic.add(mask_rect(x, 18, x + 2, 20), 'dsteel', kind='flat')               # układy
    for x0, ramp in ((10, 'red'), (16, 'paper'), (22, 'sulfur')):               # kable
        ic.add(mask_capsule((x0, 22), (x0 - 3, 29), 1.0), ramp, kind='cyl', axis=(-3, 7))
    return ic.render()


I32['gears'] = gears()
I32['spring'] = spring()
I32['pipe'] = pipe()
I32['screw'] = screw()
I32['hqm'] = hqm()
I32['metal_fragments'] = metal_fragments()
I32['steel'] = steel()
I32['scrap'] = scrap()
I32['gunpowder'] = gunpowder()
I32['cloth'] = cloth()
I32['stock'] = stock()
I32['rivet'] = rivet()
I32['silencer'] = silencer()
I32['scope'] = scope()
I32['body_pistol'] = gun_body(89, 16, barrel=0)
I32['pump_mechanism'] = pump_mechanism()
I32['body_smg'] = gun_body(97, 17, mag=16, barrel=4, xs=5)
I32['body_semi'] = gun_body(101, 20, mag=15, wood='wood', barrel=6, xs=3)
I32['body_rifle'] = gun_body(103, 19, mag=17, stock_w=1, rail=True, barrel=6, xs=7)
I32['body_sniper'] = gun_body(107, 19, stock_w=1, wood='olive', barrel=8, xs=6, scope=True)
I32['rusty_tools'] = rusty_tools()
I32['repair_kit'] = repair_kit()
I32['tech_notes'] = tech_notes()
I32['blueprint'] = blueprint()
I32['korpus_granatu'] = korpus_granatu()
I32['zapalnik'] = zapalnik()
I32['plastik'] = plastik()
I32['uklad_czasowy'] = uklad_czasowy()
