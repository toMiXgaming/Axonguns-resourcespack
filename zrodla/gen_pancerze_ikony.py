#!/usr/bin/env python3
"""Ikony pancerzy w ekwipunku: płaski pixel art 32x32 w tym samym stylu co warstwy z gen_warstwy.py.
pliki() daje tekstury i modele przedmiotów axon:<zestaw>_<element> (zastępują dawne modele 3D jako ikony)."""
import io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from PIL import Image, ImageChops, ImageDraw  # noqa: E402
from rzemioslo import MAT, tekstura  # noqa: E402

CZESCI = ['helm', 'kamizelka', 'ochraniacze', 'buty']
N = 32


class Ikona:
    def __init__(self, seed):
        self.img = Image.new('RGBA', (N, N), (0, 0, 0, 0))
        self.seed = seed

    def mask(self, shape):
        m = Image.new('L', (N, N), 0)
        d = ImageDraw.Draw(m)
        if shape[0] == 'e':
            d.ellipse(shape[1], fill=255)
        elif shape[0] == 'l':
            d.line(shape[1], fill=255, width=shape[2])
        elif shape[0] == 'r':
            d.rectangle(shape[1], fill=255)
        else:
            d.polygon(shape[1], fill=255)
        return m

    def put(self, shape, mat, raise_=True, inside=False):
        """Element z materiału; raise_ = jasna krawędź od góry, ciemna od dołu; inside = tylko na istniejącym."""
        self.seed += 1
        m = self.mask(shape)
        if inside:
            m = ImageChops.multiply(m, self.img.getchannel('A'))
        t = tekstura(mat, N, N, seed=self.seed)
        px, mp = t.load(), m.load()
        if raise_:
            for y in range(N):
                for x in range(N):
                    if not mp[x, y]:
                        continue
                    up = y > 0 and mp[x, y - 1]
                    left = x > 0 and mp[x - 1, y]
                    down = y < N - 1 and mp[x, y + 1]
                    right = x < N - 1 and mp[x + 1, y]
                    k = 1.35 if not up or not left else (0.62 if not down or not right else 1.0)
                    px[x, y] = tuple(min(255, int(v * k)) for v in px[x, y][:3]) + (255,)
            # cień pod elementem
            base = self.img.load()
            for y in range(1, N):
                for x in range(1, N):
                    if not mp[x, y] and (mp[x, y - 1] or mp[x - 1, y - 1]) and base[x, y][3]:
                        base[x, y] = tuple(int(v * 0.65) for v in base[x, y][:3]) + (255,)
        self.img.paste(t, (0, 0), m)

    def poly(self, pts, mat, **kw):
        self.put(('p', pts), mat, **kw)

    def rect(self, x0, y0, x1, y1, mat, **kw):
        self.put(('r', [x0, y0, x1, y1]), mat, **kw)

    def ell(self, x0, y0, x1, y1, mat, **kw):
        self.put(('e', [x0, y0, x1, y1]), mat, **kw)

    def line(self, pts, mat, w=2, **kw):
        self.put(('l', pts, w), mat, **kw)

    def dots(self, pts, col):
        d = ImageDraw.Draw(self.img)
        d.point(pts, fill=col + (255,) if len(col) == 3 else col)

    def draw(self):
        return ImageDraw.Draw(self.img)

    def cut(self, shape):
        """Wycina otwór (przezroczystość)."""
        m = self.mask(shape)
        self.img.paste((0, 0, 0, 0), (0, 0), m)

    def rivets(self, *pts):
        for x, y in pts:
            self.dots([(x, y)], (236, 232, 218))
            self.dots([(x + 1, y + 1)], (44, 36, 30))

    def stitches(self, x0, y0, x1, y1, col=(226, 208, 164), step=3):
        n = max(abs(x1 - x0), abs(y1 - y0)) // step
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i // max(1, n)
            y = y0 + (y1 - y0) * i // max(1, n)
            self.dots([(x, y)], col)
            self.dots([(x + 1, y + 1)], (52, 40, 28))

    def patch(self, x0, y0, x1, y1, mat):
        self.rect(x0, y0, x1, y1, mat)
        for x in range(x0 + 1, x1, 2):
            self.dots([(x, y0 + 1), (x, y1 - 1)], (226, 208, 164))
        for y in range(y0 + 1, y1, 2):
            self.dots([(x0 + 1, y), (x1 - 1, y)], (226, 208, 164))

    def fringe(self, x0, x1, y, depth=3, seed=0):
        """Postrzępiony dół: wycina zęby."""
        import random
        rnd = random.Random(self.seed * 7 + seed)
        for x in range(x0, x1 + 1):
            h = rnd.randint(0, depth)
            for yy in range(y - h + 1, y + 1):
                if 0 <= x < N and 0 <= yy < N:
                    self.img.putpixel((x, yy), (0, 0, 0, 0))

    def grass(self, count, cols, length=4):
        import random
        rnd = random.Random(self.seed * 13)
        a = self.img.getchannel('A').load()
        pts = [(x, y) for y in range(N) for x in range(N) if a[x, y]]
        d = self.draw()
        for _ in range(count):
            x, y = rnd.choice(pts)
            col = rnd.choice(cols)
            k = rnd.uniform(0.75, 1.25)
            col = tuple(min(255, int(v * k)) for v in col) + (255,)
            d.line([(x, y), (x + rnd.randint(-2, 2), y + rnd.randint(2, length))], fill=col)

    def outline(self):
        a = self.img.getchannel('A').load()
        out = self.img.copy()
        o = out.load()
        src = self.img.load()
        for y in range(N):
            for x in range(N):
                if a[x, y]:
                    continue
                near = [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                        if 0 <= x + dx < N and 0 <= y + dy < N and a[x + dx, y + dy]]
                if near:
                    c = src[near[0]]
                    o[x, y] = (int(c[0] * 0.28), int(c[1] * 0.25), int(c[2] * 0.24), 255)
        return out


# ------------------------------------------------------------ kształty wspólne

TORSO = [(7, 5), (12, 3), (13, 6), (19, 6), (20, 3), (25, 5), (27, 11), (24, 13), (25, 29), (7, 29), (8, 13), (5, 11)]
COAT = [(8, 5), (12, 3), (13, 6), (19, 6), (20, 3), (24, 5), (30, 17), (26, 19), (24, 14), (26, 29), (6, 29), (8, 14),
        (6, 19), (2, 17)]
PANTS = [(8, 3), (23, 3), (25, 29), (18, 29), (16, 14), (15, 14), (13, 29), (6, 29)]


def boot_pair(i, mat, high=6, sole='guma'):
    """Para butów: tylny (lewy, wyżej) i przedni."""
    for dx, dy in ((10, -2), (0, 1)):
        i.poly([(5 + dx, high + dy), (12 + dx, high + dy), (12 + dx, 20 + dy), (18 + dx, 23 + dy), (19 + dx, 27 + dy),
                (5 + dx, 27 + dy)], mat)
        i.rect(5 + dx, 27 + dy, 19 + dx, 29 + dy, sole)


def lace(i, x, y0, y1, col=(218, 204, 172)):
    for y in range(y0, y1, 3):
        i.dots([(x, y), (x + 1, y + 1), (x + 2, y), (x + 2, y + 2), (x, y + 2)], col)


def hood(i, mat):
    i.poly([(16, 2), (23, 5), (27, 12), (27, 24), (29, 29), (3, 29), (5, 24), (5, 12), (9, 5)], mat)
    i.poly([(16, 8), (21, 11), (22, 18), (20, 24), (12, 24), (10, 18), (11, 11)], 'czarne_c', raise_=False)


def dome(i, mat, brim_mat):
    i.poly([(16, 4), (23, 6), (27, 12), (28, 20), (4, 20), (5, 12), (9, 6)], mat)
    i.poly([(2, 19), (30, 19), (31, 22), (1, 22)], brim_mat)


def flaps(i, mat, fur):
    i.poly([(9, 5), (23, 5), (27, 11), (27, 17), (5, 17), (5, 11)], mat)
    i.poly([(4, 15), (10, 15), (10, 27), (7, 29), (3, 25)], fur)
    i.poly([(28, 15), (22, 15), (22, 27), (25, 29), (29, 25)], fur)
    i.rect(5, 13, 27, 18, fur)


# ------------------------------------------------------------ zestawy

def tulacz(i, c):
    if c == 'helm':
        i.poly([(10, 7), (19, 5), (25, 9), (27, 17), (24, 20), (8, 20), (5, 15), (6, 10)], 'szmata_cz')
        i.rect(5, 16, 27, 20, 'szmata')
        i.poly([(24, 17), (30, 19), (28, 23), (25, 21)], 'szmata_cz')
        i.poly([(23, 20), (27, 27), (23, 26), (21, 21)], 'szmata_cz')
        i.patch(9, 9, 15, 14, 'worek')
    elif c == 'kamizelka':
        i.poly(TORSO, 'worek')
        i.patch(10, 10, 15, 17, 'szmata')
        i.patch(18, 21, 23, 26, 'drelich')
        i.line([(9, 6), (21, 20)], 'lina', 2)
        i.rect(8, 19, 24, 21, 'lina')
        i.line([(15, 21), (14, 26)], 'lina', 2)
        i.fringe(7, 25, 29, 3)
    elif c == 'ochraniacze':
        i.poly(PANTS, 'drelich')
        i.rect(8, 3, 23, 5, 'lina')
        i.patch(8, 16, 13, 22, 'worek')
        i.patch(18, 8, 22, 12, 'szmata_cz')
        i.fringe(6, 25, 29, 2)
    else:
        boot_pair(i, 'worek_c', 12, 'skora_c')
        for dx, dy in ((10, -2), (0, 1)):
            for y in (15, 19, 23):
                i.line([(5 + dx, y + dy + 1), (12 + dx, y + dy - 1)], 'lina', 2, inside=True)


def zlomiarz(i, c):
    if c == 'helm':                                  # garnek
        i.poly([(7, 7), (24, 7), (26, 21), (5, 21)], 'blacha')
        i.ell(7, 4, 24, 10, 'blacha')
        i.rect(4, 20, 27, 23, 'stal')
        i.poly([(24, 11), (30, 11), (30, 17), (25, 17), (25, 15), (28, 15), (28, 13), (24, 13)], 'stal')
        i.patch(9, 12, 15, 18, 'rdza')
        i.line([(6, 23), (9, 29), (16, 30)], 'skora_c', 2)
        i.rivets((8, 21), (15, 21), (22, 21))
    elif c == 'kamizelka':
        i.poly(TORSO, 'szmata')
        i.poly([(8, 9), (24, 8), (23, 21), (9, 22)], 'lakier_zl')
        d = i.draw()
        d.polygon([(16, 10), (21, 19), (11, 19)], outline=(150, 44, 34, 255))
        d.line([(16, 13), (16, 16)], fill=(36, 30, 26, 255))
        d.point((16, 18), fill=(36, 30, 26, 255))
        i.rect(9, 22, 16, 28, 'rdza')
        i.rect(16, 23, 23, 28, 'blacha')
        i.poly([(5, 8), (8, 4), (12, 3), (11, 8), (6, 12)], 'guma')
        i.line([(9, 4), (10, 10)], 'guma', 3)
        i.line([(23, 4), (22, 9)], 'guma', 3)
        i.rivets((9, 9), (21, 9), (10, 20), (20, 19), (10, 23), (21, 25))
    elif c == 'ochraniacze':
        i.poly(PANTS, 'plotno_c')
        i.rect(8, 3, 23, 5, 'guma')
        i.poly([(6, 15), (14, 15), (13, 23), (7, 22)], 'rdza')
        i.poly([(17, 16), (25, 15), (24, 23), (18, 22)], 'blacha')
        for y in (17, 21):
            i.line([(6, y), (14, y)], 'guma', 1, inside=True)
            i.line([(17, y), (25, y)], 'guma', 1, inside=True)
        i.rect(18, 7, 23, 12, 'lakier_cz')
        i.rivets((8, 16), (19, 17), (19, 8))
    else:
        boot_pair(i, 'guma', 8, 'guma')
        for dx, dy in ((10, -2), (0, 1)):
            i.rect(5 + dx, 8 + dy, 12 + dx, 11 + dy, 'lakier_zl')
            i.poly([(12 + dx, 22 + dy), (18 + dx, 23 + dy), (19 + dx, 27 + dy), (12 + dx, 27 + dy)], 'blacha')
            i.rivets((13 + dx, 24 + dy))


def lowca(i, c):
    if c == 'helm':
        hood(i, 'skora')
        i.line([(16, 7), (22, 11), (23, 18), (21, 25)], 'futro_b', 3)
        i.line([(16, 7), (10, 11), (9, 18), (11, 25)], 'futro_b', 3)
        i.stitches(16, 2, 16, 6)
        i.rect(3, 26, 29, 29, 'futro', inside=True)
    elif c == 'kamizelka':
        i.poly(TORSO, 'skora')
        i.poly([(5, 8), (12, 2), (15, 8), (16, 10), (17, 8), (20, 2), (27, 8), (24, 12), (16, 14), (8, 12)], 'futro')
        for y in (15, 18, 21):
            i.rect(13, y, 19, y, 'skora_c', raise_=False)
            i.rect(15, y - 1, 16, y + 1, 'futro_b')
        i.line([(8, 12), (24, 25)], 'skora_c', 3, inside=True)
        i.rect(8, 24, 24, 26, 'skora_c')
        i.rect(14, 23, 18, 27, 'blacha')
        i.cut(('r', [15, 24, 16, 26]))
        i.rect(15, 24, 16, 26, 'skora_c', raise_=False)
        i.stitches(16, 12, 16, 28)
        i.fringe(7, 25, 29, 2)
    elif c == 'ochraniacze':
        i.poly(PANTS, 'skora_j')
        i.rect(8, 3, 23, 6, 'skora_c')
        i.rect(14, 3, 17, 6, 'blacha')
        i.patch(7, 16, 13, 22, 'skora_c')
        i.patch(18, 16, 24, 22, 'skora_c')
        i.stitches(9, 8, 7, 27)
        i.stitches(22, 8, 23, 27)
        i.fringe(6, 25, 29, 3)
    else:
        boot_pair(i, 'skora_c', 9, 'skora_cz')
        for dx, dy in ((10, -2), (0, 1)):
            i.poly([(4 + dx, 8 + dy), (13 + dx, 8 + dy), (13 + dx, 12 + dy), (11 + dx, 11 + dy), (9 + dx, 13 + dy),
                    (7 + dx, 11 + dy), (4 + dx, 13 + dy)], 'futro')
        lace(i, 8, 16, 26)


def cien(i, c):
    if c == 'helm':
        hood(i, 'czarne')
        i.poly([(10, 17), (22, 17), (20, 24), (12, 24)], 'czarne_c')
        i.rect(9, 12, 23, 14, 'skora_c')
        for x in (10, 18):
            i.ell(x, 10, x + 5, 15, 'rdza')
            d = i.draw()
            d.rectangle([x + 1, 11, x + 4, 14], fill=(62, 118, 108, 255))
            d.point([(x + 2, 12), (x + 1, 12)], fill=(190, 236, 218, 255))
        i.stitches(11, 19, 21, 19, (130, 116, 100))
    elif c == 'kamizelka':
        i.poly(COAT, 'skora_cz')
        i.poly([(13, 6), (19, 6), (18, 16), (14, 16)], 'czarne_c')
        i.stitches(12, 7, 12, 28, (130, 116, 100))
        i.stitches(20, 7, 20, 28, (130, 116, 100))
        i.line([(23, 6), (9, 23)], 'skora_c', 3, inside=True)
        for x, y in ((19, 9), (16, 12), (13, 15)):
            i.rect(x, y, x + 1, y + 3, 'blacha')
        i.rect(8, 22, 24, 24, 'skora_c')
        i.rect(14, 21, 18, 25, 'blacha')
        i.rect(15, 22, 17, 24, 'skora_cz', raise_=False)
        i.fringe(6, 26, 29, 2)
    elif c == 'ochraniacze':
        i.poly(PANTS, 'czarne')
        i.rect(8, 3, 23, 5, 'skora_c')
        i.poly([(7, 15), (14, 15), (13, 23), (8, 23)], 'skora_cz')
        i.poly([(17, 15), (24, 15), (23, 23), (18, 23)], 'skora_cz')
        i.rect(18, 8, 25, 9, 'skora_c')
        i.poly([(21, 7), (24, 7), (23, 14), (22, 14)], 'skora_c')
        i.rect(22, 4, 23, 7, 'blacha')
        i.rivets((9, 17), (19, 17))
    else:
        boot_pair(i, 'skora_cz', 5, 'guma')
        for dx, dy in ((10, -2), (0, 1)):
            for y in (9, 14, 19):
                i.rect(5 + dx, y + dy, 12 + dx, y + dy + 1, 'skora_c')
                i.dots([(9 + dx, y + dy), (10 + dx, y + dy)], (220, 196, 116))


def lis(i, c):
    if c == 'helm':
        flaps(i, 'futro_lis', 'futro_lis')
        i.poly([(9, 8), (4, 2), (12, 5)], 'futro_lis')
        i.poly([(23, 8), (28, 2), (20, 5)], 'futro_lis')
        i.dots([(6, 4), (7, 5), (26, 4), (25, 5)], (232, 214, 188))
        i.poly([(13, 13), (19, 13), (17, 18), (15, 18)], 'futro_b')
        i.dots([(12, 10), (20, 10)], (40, 24, 16))
        i.line([(7, 28), (10, 30)], 'skora_c', 2)
        i.line([(25, 28), (22, 30)], 'skora_c', 2)
    elif c == 'kamizelka':
        i.poly(TORSO, 'plotno_z')
        i.rect(15, 12, 17, 29, 'plotno_c')
        i.poly([(9, 5), (23, 5), (21, 10), (16, 15), (11, 10)], 'plotno_o')
        i.patch(9, 19, 14, 26, 'skora')
        i.patch(18, 19, 23, 26, 'skora')
        i.rect(9, 19, 14, 21, 'skora_c')
        i.rect(18, 19, 23, 21, 'skora_c')
        i.rivets((11, 20), (20, 20))
        i.patch(9, 11, 13, 15, 'szmata')
        i.rect(8, 27, 24, 28, 'lina')
    elif c == 'ochraniacze':
        i.poly(PANTS, 'plotno_z')
        i.rect(8, 3, 23, 6, 'skora')
        i.rect(14, 3, 17, 6, 'blacha')
        i.patch(7, 15, 13, 21, 'plotno_o')
        i.patch(18, 15, 24, 21, 'plotno_o')
        i.patch(18, 8, 23, 13, 'plotno_c')
        i.rect(6, 24, 14, 25, 'lina')
        i.rect(17, 24, 25, 25, 'lina')
    else:
        boot_pair(i, 'skora', 9, 'skora_cz')
        for dx, dy in ((10, -2), (0, 1)):
            i.rect(4 + dx, 8 + dy, 13 + dx, 11 + dy, 'futro_lis')
        lace(i, 8, 14, 26)


def ranger(i, c):
    if c == 'helm':
        flaps(i, 'welna_g', 'futro')
        i.ell(13, 6, 19, 12, 'blacha')
        i.dots([(15, 8), (17, 8), (16, 9), (15, 10), (17, 10)], (86, 66, 34))
        i.line([(7, 28), (16, 30), (25, 28)], 'skora_c', 1)
    elif c == 'kamizelka':
        i.poly(COAT, 'welna_g')
        i.poly([(11, 4), (16, 9), (21, 4), (20, 3), (16, 6), (12, 3)], 'welna_gc')
        i.stitches(18, 9, 18, 28, (140, 148, 172))
        for y in (11, 15, 19):
            i.rect(15, y, 16, y + 1, 'blacha')
        d = i.draw()
        d.polygon([(22, 9), (23, 11), (25, 11), (23, 13), (24, 15), (22, 14), (20, 15), (21, 13), (19, 11), (21, 11)],
                  fill=(222, 188, 92, 255), outline=(110, 86, 36, 255))
        i.line([(24, 5), (10, 21)], 'skora', 2, inside=True)
        i.rect(8, 21, 24, 24, 'skora')
        i.rect(14, 21, 18, 24, 'blacha')
        i.rect(15, 22, 17, 23, 'skora_c', raise_=False)
        i.patch(8, 24, 12, 28, 'skora_c')
    elif c == 'ochraniacze':
        i.poly(PANTS, 'welna_gc')
        i.rect(8, 3, 23, 6, 'skora')
        i.rect(14, 3, 17, 6, 'blacha')
        i.line([(9, 7), (7, 28)], 'szmata_cz', 2, inside=True)
        i.line([(22, 7), (23, 28)], 'szmata_cz', 2, inside=True)
        i.patch(9, 16, 13, 22, 'skora')
        i.patch(18, 16, 22, 22, 'skora')
    else:
        boot_pair(i, 'skora_cz', 6, 'guma')
        for dx, dy in ((10, -2), (0, 1)):
            i.rect(5 + dx, 8 + dy, 12 + dx, 10 + dy, 'skora')
        lace(i, 8, 12, 26)


TRAWA = ((86, 110, 46), (58, 84, 34), (130, 128, 62), (150, 124, 82))


def ghillie(i, c):
    if c == 'helm':
        hood(i, 'plotno_c')
        i.grass(70, TRAWA, 5)
        i.poly([(16, 10), (20, 13), (21, 19), (19, 23), (13, 23), (11, 19), (12, 13)], 'czarne_c', raise_=False)
        i.grass(10, TRAWA, 3)
    elif c == 'kamizelka':
        i.poly(COAT, 'plotno_c')
        i.grass(130, TRAWA, 6)
        i.rect(8, 20, 24, 21, 'lina')
        i.line([(23, 6), (10, 20)], 'skora_c', 2, inside=True)
        i.fringe(2, 30, 30, 3)
    elif c == 'ochraniacze':
        i.poly(PANTS, 'plotno_c')
        i.grass(90, TRAWA, 6)
        i.rect(8, 4, 23, 5, 'lina')
        i.fringe(5, 26, 30, 3)
    else:
        boot_pair(i, 'worek_c', 10, 'skora_c')
        i.grass(40, TRAWA, 5)
        for dx, dy in ((10, -2), (0, 1)):
            i.rect(5 + dx, 21 + dy, 12 + dx, 21 + dy, 'lina')


def legion(i, c):
    if c == 'helm':
        dome(i, 'lakier_z', 'stal')
        i.rect(5, 15, 27, 17, 'guma')
        i.patch(8, 8, 14, 13, 'worek_c')
        i.line([(6, 22), (10, 29), (16, 30)], 'skora', 2)
        i.line([(26, 22), (22, 29), (16, 30)], 'skora', 2)
        i.rivets((20, 11), (24, 19), (6, 19))
    elif c == 'kamizelka':
        i.poly(TORSO, 'plotno_c')
        i.poly([(8, 8), (24, 8), (23, 17), (9, 17)], 'lakier_z')
        i.rect(9, 18, 23, 22, 'lakier_z')
        i.rect(10, 23, 22, 26, 'blacha')
        i.poly([(4, 10), (7, 4), (12, 3), (11, 9), (6, 13)], 'lakier_z')
        i.poly([(28, 10), (25, 4), (20, 3), (21, 9), (26, 13)], 'lakier_z')
        i.line([(11, 3), (11, 8)], 'skora', 2)
        i.line([(21, 3), (21, 8)], 'skora', 2)
        d = i.draw()
        d.line([(11, 10), (14, 10), (12, 15)], fill=(226, 222, 200, 255))
        i.rect(8, 27, 24, 28, 'skora')
        i.rivets((9, 9), (21, 9), (10, 15), (20, 15), (10, 19), (20, 19), (11, 24), (19, 24))
    elif c == 'ochraniacze':
        i.poly(PANTS, 'plotno_c')
        i.rect(8, 3, 23, 6, 'skora')
        i.rect(14, 3, 17, 6, 'blacha')
        for x in (7, 17):
            i.poly([(x, 12), (x + 7, 12), (x + 7, 18), (x, 18)], 'lakier_z')
            i.poly([(x + 1, 20), (x + 6, 20), (x + 6, 26), (x + 1, 26)], 'stal')
            i.rivets((x + 1, 13), (x + 5, 13), (x + 2, 21))
    else:
        boot_pair(i, 'skora_c', 8, 'guma')
        for dx, dy in ((10, -2), (0, 1)):
            i.poly([(5 + dx, 12 + dy), (12 + dx, 12 + dy), (12 + dx, 20 + dy), (5 + dx, 19 + dy)], 'lakier_z')
            i.poly([(12 + dx, 22 + dy), (18 + dx, 23 + dy), (19 + dx, 27 + dy), (12 + dx, 27 + dy)], 'stal')
            i.rivets((6 + dx, 13 + dy), (13 + dx, 24 + dy))


def hazard(i, x0, y0, x1, y1):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if i.img.getpixel((x, y))[3]:
                i.img.putpixel((x, y), (218, 170, 36, 255) if ((x + y) // 3) % 2 == 0 else (38, 34, 30, 255))


def bastion(i, c):
    if c == 'helm':                                  # maska spawalnicza
        i.ell(4, 3, 28, 22, 'stal')
        i.poly([(7, 8), (25, 8), (26, 22), (21, 29), (11, 29), (6, 22)], 'rdza')
        hazard(i, 9, 9, 23, 11)
        i.rect(9, 13, 23, 19, 'guma')
        d = i.draw()
        d.rectangle([11, 15, 21, 17], fill=(18, 32, 34, 255))
        d.line([(12, 15), (15, 15)], fill=(124, 220, 204, 255))
        for x in (12, 15, 18):
            d.rectangle([x, 22, x + 1, 26], fill=(32, 26, 22, 255))
        i.ell(2, 13, 7, 18, 'blacha')
        i.ell(25, 13, 30, 18, 'blacha')
        i.rivets((8, 12), (23, 12), (8, 21), (23, 21))
    elif c == 'kamizelka':
        i.poly(TORSO, 'guma')
        i.poly([(8, 7), (24, 7), (23, 18), (9, 18)], 'stal')
        i.rect(9, 19, 23, 21, 'stal')
        hazard(i, 9, 19, 23, 21)
        i.rect(9, 22, 23, 25, 'rdza')
        i.rect(11, 26, 21, 28, 'stal')
        i.rect(13, 10, 19, 15, 'lakier_cz')
        i.ell(2, 3, 12, 13, 'guma')
        i.ell(20, 3, 30, 13, 'guma')
        i.ell(5, 6, 9, 10, 'blacha')
        i.ell(23, 6, 27, 10, 'blacha')
        for k, (x, y) in enumerate(((10, 9), (12, 11), (14, 13), (15, 15), (17, 13), (19, 11), (21, 9))):
            d = i.draw()
            d.rectangle([x, y, x + 1, y + 2] if k % 2 else [x - 1, y, x + 1, y + 1], outline=(190, 190, 182, 255))
        i.rivets((9, 8), (22, 8), (10, 23), (20, 23))
    elif c == 'ochraniacze':
        i.poly(PANTS, 'guma')
        i.rect(8, 3, 23, 6, 'stal')
        for x in (6, 17):
            i.poly([(x + 1, 7), (x + 7, 7), (x + 7, 14), (x + 1, 14)], 'stal')
            i.ell(x + 1, 14, x + 7, 20, 'guma')
            i.ell(x + 3, 16, x + 5, 18, 'blacha')
            i.poly([(x, 20), (x + 8, 20), (x + 7, 28), (x + 1, 28)], 'rdza')
            i.rivets((x + 2, 8), (x + 5, 8), (x + 2, 22), (x + 5, 22))
        hazard(i, 18, 11, 24, 13)
    else:
        boot_pair(i, 'stal', 6, 'guma')
        for dx, dy in ((10, -2), (0, 1)):
            i.rect(4 + dx, 6 + dy, 13 + dx, 10 + dy, 'guma')
            i.poly([(5 + dx, 13 + dy), (13 + dx, 13 + dy), (13 + dx, 20 + dy), (5 + dx, 20 + dy)], 'rdza')
            i.poly([(12 + dx, 21 + dy), (19 + dx, 23 + dy), (20 + dx, 27 + dy), (12 + dx, 27 + dy)], 'rdza')
            i.rivets((6 + dx, 14 + dy), (10 + dx, 14 + dy), (14 + dx, 24 + dy))


ZESTAWY = {'tulacz': tulacz, 'zlomiarz': zlomiarz, 'lowca': lowca, 'cien': cien, 'lis': lis,
           'ranger': ranger, 'ghillie': ghillie, 'legion': legion, 'bastion': bastion}


def ikona(zestaw, czesc):
    i = Ikona(sum(map(ord, zestaw + czesc)))
    ZESTAWY[zestaw](i, czesc)
    return i.outline()


def nazwa(zestaw, czesc):
    return '%s_%s' % (zestaw, 'spodnie' if zestaw == 'ghillie' and czesc == 'ochraniacze' else czesc)


def pliki():
    """Pliki ikon dla paczki: {ścieżka w zipie: bajty}."""
    files = {}
    for z in ZESTAWY:
        for c in CZESCI:
            n = nazwa(z, c)
            buf = io.BytesIO()
            ikona(z, c).save(buf, 'PNG', optimize=True)
            files['assets/axon/textures/item/%s.png' % n] = buf.getvalue()
            files['assets/axon/models/block/%s.json' % n] = json.dumps(
                {'parent': 'minecraft:item/generated', 'textures': {'layer0': 'axon:item/' + n}}, indent=1).encode()
            files['assets/axon/items/%s.json' % n] = json.dumps(
                {'model': {'type': 'minecraft:model', 'model': 'axon:block/' + n}}, indent=1).encode()
    return files
