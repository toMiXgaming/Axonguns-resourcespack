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


def hqm():
    ic = Icon(13)
    top = mask_poly([(4, 15), (16, 9), (28, 13), (16, 19)])
    front = mask_poly([(4, 15), (16, 19), (16, 25), (4, 21)])
    side = mask_poly([(16, 19), (28, 13), (28, 19), (16, 25)])
    ic.add(front, 'hqm', kind='flat', bias=-0.15)
    ic.add(side, 'hqm', kind='flat', bias=-0.4)
    ic.add(top, 'hqm', kind='flat', bias=0.35)
    ic.line((8, 14), (15, 17), 'hqm', -1)          # połysk
    ic.line((17, 11), (21, 13), 'hqm', -1)
    for x, y in ((9, 20), (12, 21), (21, 19)):
        ic.px(x, y, 'hqm', 1)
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


I32['gears'] = gears()
I32['spring'] = spring()
I32['pipe'] = pipe()
I32['screw'] = screw()
I32['hqm'] = hqm()
I32['metal_fragments'] = metal_fragments()
