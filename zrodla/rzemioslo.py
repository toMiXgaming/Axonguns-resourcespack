#!/usr/bin/env python3
"""Materiały pancerzy robionych ręcznie z tego, co leży na mapie: worki, płótno, skóra, futro,
blacha ze złomu, opony, liny, szwy i nity. Używają ich gen_warstwy.py (wygląd na postaci)
i gen_pancerze_ikony.py (ikony w ekwipunku). Wszystko losowane ze stałego ziarna."""
import random
from PIL import Image

# nazwa -> (rodzaj, kolor bazowy)
MAT = {
    'worek':      ('splot', (150, 124, 82)),
    'worek_c':    ('splot', (112, 90, 60)),
    'szmata':     ('plotno', (128, 112, 96)),
    'szmata_cz':  ('plotno', (138, 62, 48)),
    'plotno_z':   ('plotno', (92, 100, 64)),
    'plotno_c':   ('plotno', (62, 68, 46)),
    'plotno_o':   ('plotno', (190, 104, 44)),
    'drelich':    ('plotno', (78, 92, 112)),
    'welna_g':    ('welna', (44, 56, 84)),
    'welna_gc':   ('welna', (30, 38, 58)),
    'czarne':     ('plotno', (44, 43, 46)),
    'czarne_c':   ('plotno', (30, 29, 32)),
    'skora':      ('skora', (120, 76, 44)),
    'skora_c':    ('skora', (80, 50, 32)),
    'skora_j':    ('skora', (158, 110, 66)),
    'skora_cz':   ('skora', (52, 42, 40)),
    'futro':      ('futro', (122, 96, 66)),
    'futro_lis':  ('futro', (188, 98, 40)),
    'futro_b':    ('futro', (206, 192, 164)),
    'blacha':     ('blacha', (128, 128, 124)),
    'rdza':       ('rdza', (136, 82, 46)),
    'stal':       ('blacha', (92, 96, 102)),
    'lakier_z':   ('lakier', (96, 104, 66)),
    'lakier_zl':  ('lakier', (212, 168, 40)),
    'lakier_cz':  ('lakier', (164, 52, 40)),
    'lakier_b':   ('lakier', (206, 204, 192)),
    'lakier_g':   ('lakier', (70, 84, 100)),
    'guma':       ('guma', (42, 42, 44)),
    'lina':       ('lina', (172, 146, 100)),
    'karton':     ('karton', (164, 128, 82)),
}


def _c(col, k):
    return tuple(max(0, min(255, int(v * k))) for v in col) + (255,)


def tekstura(nazwa, w, h, seed=0, skala=1):
    """Kafel materiału w x h pikseli. skala = ile pikseli ma jedno „oczko” wzoru."""
    kind, base = MAT[nazwa]
    rnd = random.Random(sum(map(ord, nazwa)) * 131 + seed)
    gw, gh = w // skala + 2, h // skala + 2
    img = Image.new('RGBA', (gw, gh))
    p = img.load()
    for y in range(gh):
        for x in range(gw):
            k = 1.0 + rnd.uniform(-0.06, 0.06)
            if kind == 'splot':           # gruby splot worka
                k *= 1.12 if (x // 1 + y // 1) % 2 == 0 else 0.86
                if rnd.random() < 0.05:
                    k *= 0.75
            elif kind == 'plotno':
                k *= 1.05 if (x + 2 * y) % 4 < 2 else 0.95
            elif kind == 'welna':
                k *= 1.0 + rnd.uniform(-0.09, 0.09)
                if (x - y) % 4 == 0:
                    k *= 1.08
            elif kind == 'skora':
                k *= 1.0 + rnd.uniform(-0.05, 0.05)
            elif kind == 'futro':
                k *= (1.10, 1.0, 0.88)[((y + (x * 5) % 7) // 2) % 3] + rnd.uniform(-0.08, 0.08)
            elif kind == 'blacha':
                k *= 1.0 + 0.10 * (1 if (x * 3 + y) % 11 < 3 else 0)
            elif kind == 'guma':
                zig = (x + abs((y % 6) - 3)) % 5
                k *= 0.62 if zig == 0 else 1.0
            elif kind == 'lina':
                k *= (1.10, 0.98, 0.78)[(x + y) % 3]
            elif kind == 'karton':
                k *= 1.10 if x % 3 == 0 else (0.92 if x % 3 == 2 else 1.0)
            p[x, y] = _c(base, k)
    # plamy, pęknięcia, rdza, odpryski
    def plamy(n, r, col=None, k=0.8):
        for _ in range(n):
            cx, cy = rnd.randrange(gw), rnd.randrange(gh)
            rr = rnd.randint(1, r)
            for y in range(max(0, cy - rr), min(gh, cy + rr + 1)):
                for x in range(max(0, cx - rr), min(gw, cx + rr + 1)):
                    if (x - cx) ** 2 + (y - cy) ** 2 <= rr * rr and rnd.random() < 0.75:
                        p[x, y] = _c(col, 1 + rnd.uniform(-0.15, 0.15)) if col else _c(p[x, y][:3], k)

    def rysy(n, k, dl=5):
        for _ in range(n):
            x, y = rnd.randrange(gw), rnd.randrange(gh)
            dx = rnd.choice((-1, 1))
            for _ in range(rnd.randint(2, dl)):
                if 0 <= x < gw and 0 <= y < gh:
                    p[x, y] = _c(p[x, y][:3], k)
                x += dx
                y += rnd.choice((0, 1))

    area = max(1, gw * gh // 90)
    if kind in ('splot', 'plotno', 'welna'):
        plamy(area // 2 + 1, 2, k=0.82)
    elif kind == 'skora':
        plamy(area, 2, k=0.86)
        plamy(area // 2 + 1, 1, k=1.18)
        rysy(area, 0.7, 4)
    elif kind == 'blacha':
        plamy(area // 2 + 1, 2, col=(132, 80, 46))
        rysy(area, 1.35, 6)
        rysy(area // 2 + 1, 0.65, 4)
    elif kind == 'rdza':
        plamy(area * 2, 2, col=(98, 56, 34))
        plamy(area, 1, col=(178, 112, 58))
        plamy(area // 2 + 1, 2, col=(112, 108, 102))
        rysy(area, 1.3, 4)
    elif kind == 'lakier':
        plamy(area // 2 + 1, 2, col=(116, 74, 46))
        plamy(area // 3 + 1, 1, col=(140, 140, 136))
        rysy(area, 0.7, 6)
    if skala > 1:
        img = img.resize((gw * skala, gh * skala), Image.NEAREST)
    return img.crop((0, 0, w, h))
