#!/usr/bin/env python3
"""Tekstury bloków bazowych P1–P5 (32×32) dla gen_bloki_bazowe.py.

Rysowane w numpy: kolor bazowy + szum wartości (zawijany, więc tekstura kafelkuje się bez szwów),
fazowane krawędzie (jasna góra i lewa, ciemny dół i prawa, jak światło w Minecrafcie), cień kontaktowy
przy elementach, które wystają, i zużycie na krawędziach. Każdy poziom ma wyraźny kolor i kształt:
P1 palisada z bali, P2 mur z polnych kamieni, P3 łatana blacha, P4 stalowe płyty w cegłę, P5 pancerz heksagonalny.
Bloki nie mają własnej ramki: wzory zawijają się na krawędziach, więc ściana wygląda jak jedna powierzchnia.
"""
import numpy as np
from PIL import Image

N = 32


# ------------------------------------------------------------------ narzędzia

def vnoise(seed, cells, size=N):
    """Szum wartości 0..1, zawijany (periodyczny) na krawędziach tekstury."""
    rnd = np.random.default_rng(seed)
    grid = rnd.random((cells, cells))
    t = np.arange(size) * cells / size
    i0 = np.floor(t).astype(int)
    f = t - i0
    f = f * f * (3 - 2 * f)
    i1 = (i0 + 1) % cells
    a = grid[np.ix_(i0, i0)]
    b = grid[np.ix_(i0, i1)]
    c = grid[np.ix_(i1, i0)]
    d = grid[np.ix_(i1, i1)]
    fx = f[None, :]
    fy = f[:, None]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(seed, size=N):
    return (vnoise(seed, 4, size) * 0.5 + vnoise(seed + 1, 8, size) * 0.3 + vnoise(seed + 2, 16, size) * 0.2)


def canvas(rgb):
    img = np.zeros((N, N, 3), float)
    img[:] = rgb
    return img


def tint(img, mask, rgb, alpha=1.0):
    rgb = np.array(rgb, float)
    m = mask[..., None] * alpha
    img[:] = img * (1 - m) + rgb * m


def shade(img, mask, k):
    """Mnoży jasność w masce przez k (k>1 rozjaśnia)."""
    img[mask] = img[mask] * k


def rect_mask(x0, y0, x1, y1):
    m = np.zeros((N, N), bool)
    m[y0:y1 + 1, x0:x1 + 1] = True
    return m


def bevel(img, x0, y0, x1, y1, light=1.22, dark=0.62, width=1):
    """Fazowana prostokątna płyta: jasna góra i lewa, ciemny dół i prawa."""
    for w in range(width):
        k_l = light - (light - 1) * w / width
        k_d = dark + (1 - dark) * w / width
        img[y0 + w, x0 + w:x1 + 1 - w] *= k_l
        img[y0 + w:y1 + 1 - w, x0 + w] *= k_l
        img[y1 - w, x0 + w:x1 + 1 - w] *= k_d
        img[y0 + w:y1 + 1 - w, x1 - w] *= k_d


def bolt(img, x, y, metal=(176, 180, 186), size=2):
    """Łeb śruby/nitu 2×2 z odblaskiem i cieniem pod spodem."""
    m = np.array(metal, float)
    img[y:y + size, x:x + size] = m
    img[y, x] = m * 1.35
    img[y + size - 1, x + size - 1] = m * 0.55
    if y + size < N:
        img[y + size, x:x + size] *= 0.7        # cień kontaktowy
    if x + size < N:
        img[y:y + size + 1, x + size] *= 0.78


def to_image(img):
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')


# ------------------------------------------------------------------ wspólne: Voronoi zawijany

def voronoi(points, yscale=1.0):
    """Dla każdego piksela: indeks najbliższego punktu, odległości F1 i F2 (z zawijaniem tekstury)."""
    yy, xx = np.mgrid[0:N, 0:N].astype(float)
    xx += 0.5
    yy += 0.5
    ds = []
    for px, py in points:
        dx = np.abs(xx - px)
        dx = np.minimum(dx, N - dx)
        dy = np.abs(yy - py)
        dy = np.minimum(dy, N - dy) * yscale
        ds.append(np.sqrt(dx * dx + dy * dy))
    ds = np.stack(ds)
    order = np.argsort(ds, axis=0)
    f = np.take_along_axis(ds, order, axis=0)
    return order[0], f[0], f[1]


def cell_bevel(img, idx, edge, light=1.25, dark=0.62):
    """Faza komórek: piksel przy krawędzi komórki jaśnieje, gdy sąsiad z innej komórki jest u góry/z lewej."""
    up = np.roll(idx, 1, axis=0) != idx
    left = np.roll(idx, 1, axis=1) != idx
    down = np.roll(idx, -1, axis=0) != idx
    right = np.roll(idx, -1, axis=1) != idx
    img[(up | left) & ~edge] *= light
    img[(down | right) & ~edge] *= dark


# ------------------------------------------------------------------ P1 palisada z bali

def p1():
    """Poziome okorowane bale ułożone jeden na drugim, z walcowym cieniowaniem, słojami i wiązaniem z liny.
    Bez ramki: bale przechodzą z bloku na blok, więc ściana wygląda jak jedna palisada."""
    img = np.zeros((N, N, 3), float)
    rnd = np.random.default_rng(101)
    ys = np.arange(N)
    xs = np.arange(N)
    base = np.array([150, 104, 58], float)
    grain_n = vnoise(102, 16)
    for log in range(4):
        y0 = log * 8
        tone = 0.9 + 0.18 * rnd.random()
        for y in range(y0, y0 + 8):
            t = (y - y0 + 0.5) / 8                       # 0..1 przez bal
            cyl = 0.62 + 0.55 * np.sin(np.pi * t) ** 0.7 - 0.18 * t   # światło z góry
            streak = 1 + 0.09 * np.sin(xs * 0.45 + y * 1.7 + log * 3) + 0.08 * (grain_n[y] - 0.5)
            img[y] = base * tone * cyl * streak[:, None]
        img[y0 + 7] *= 0.55                               # szpara między balami
        img[y0] *= 0.85
        # sęki
        for _ in range(int(rnd.integers(1, 3))):
            kx = int(rnd.integers(0, N))
            ky = y0 + int(rnd.integers(2, 5))
            for dx in range(-1, 2):
                img[ky, (kx + dx) % N] *= 0.6
                img[ky + 1, (kx + dx) % N] *= 0.75 if dx else 0.55
    img *= (0.92 + 0.14 * fbm(103))[..., None]
    # wiązanie liną: pionowe sploty co pół bloku, przesunięte, żeby nie wyglądały jak ramka
    rope = np.array([196, 170, 118], float)
    for rx in (11,):
        for y in range(N):
            if y % 8 == 7:
                continue
            k = 1.15 if (y // 2) % 2 == 0 else 0.85
            img[y, rx] = rope * k
            img[y, rx + 1] = rope * k * 0.78
        img[:, rx + 2] *= 0.7                             # cień liny na balu
    return to_image(img)


# ------------------------------------------------------------------ P2 mur z polnych kamieni

P2_POINTS = [(4, 5), (15, 3), (26, 6), (9, 13), (21, 14), (30, 17), (3, 21), (13, 23), (24, 25), (7, 30), (18, 31)]


def p2():
    """Nieregularne kamienie (Voronoi) wpuszczone w zaprawę, każdy z własnym odcieniem i fazą.
    Wzór zawija się na krawędziach, więc kamienie przechodzą na sąsiedni blok bez szwu."""
    rnd = np.random.default_rng(201)
    idx, f1, f2 = voronoi(P2_POINTS)
    edge = (f2 - f1) < 1.3
    tones = 112 + rnd.integers(-16, 20, len(P2_POINTS))
    warm = rnd.integers(-4, 8, len(P2_POINTS))
    img = np.zeros((N, N, 3), float)
    t = tones[idx].astype(float)
    w = warm[idx].astype(float)
    img[..., 0] = t + w
    img[..., 1] = t + w * 0.4
    img[..., 2] = t - w * 0.3 + 3
    # kopułka kamienia: jaśniejszy środek, ciemniejszy brzeg
    dome = np.clip((f2 - f1) / 6, 0, 1)
    img *= (0.8 + 0.25 * dome)[..., None]
    img *= (0.85 + 0.25 * fbm(202))[..., None]
    cell_bevel(img, np.where(edge, -1, idx), edge, 1.18, 0.7)
    mortar = np.array([150, 142, 126], float) * (0.85 + 0.2 * fbm(203))[..., None]
    img[edge] = mortar[edge] * 0.8
    # porosty na kilku kamieniach
    moss = (vnoise(204, 8) > 0.74) & ~edge
    tint(img, moss.astype(float), (92, 110, 62), 0.35)
    return to_image(img)


# ------------------------------------------------------------------ P3 łatana blacha

P3_PLATES = [(0, 0, 13, 15), (14, 0, 31, 15), (0, 16, 5, 31), (6, 16, 21, 31), (22, 16, 31, 31)]


def p3():
    """Spawane arkusze blachy różnej wielkości i odcienia (szara, ocynk, zardzewiała), z wgnieceniami,
    spawami i zaciekami. Brzegi arkuszy nie pokrywają się z brzegiem bloku, więc ściana nie ma kratki."""
    rnd = np.random.default_rng(301)
    img = np.zeros((N, N, 3), float)
    colors = [(166, 170, 174), (146, 122, 104), (184, 188, 182), (132, 140, 150), (158, 150, 138)]
    idx = np.zeros((N, N), int)
    # przesunięcie o 5 px w poziomie i 3 w pionie: szwy wypadają w środku bloku
    for k, (x0, y0, x1, y1) in enumerate(P3_PLATES):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                idx[(y + 3) % N, (x + 5) % N] = k
    for k, c in enumerate(colors):
        img[idx == k] = c
    img *= (0.88 + 0.2 * fbm(302))[..., None]
    dents = vnoise(303, 8)
    img *= (0.92 + 0.14 * dents)[..., None]
    seam = (np.roll(idx, 1, 0) != idx) | (np.roll(idx, 1, 1) != idx)
    cell_bevel(img, idx, np.zeros((N, N), bool), 1.22, 0.62)
    # spaw: koraliki wzdłuż szwów
    yy, xx = np.mgrid[0:N, 0:N]
    bead = seam & (((xx + yy) % 2) == 0)
    img[seam] = np.array([92, 86, 80], float)
    img[bead] = np.array([196, 180, 150], float)
    # zacieki rdzy w dół od szwów poziomych
    rust = np.array([142, 74, 38], float)
    for x in range(0, N, 3):
        for y in range(N):
            if seam[y, x] and np.roll(idx, 1, 0)[y, x] != idx[y, x] and rnd.random() < 0.5:
                length = int(rnd.integers(2, 7))
                for i in range(1, length):
                    a = 0.45 * (1 - i / length)
                    yy2 = (y + i) % N
                    img[yy2, x] = img[yy2, x] * (1 - a) + rust * a
    return to_image(img)


# ------------------------------------------------------------------ P4 stal zbrojona

def p4():
    """Grube płyty stalowe ułożone w cegłę (16×8, co drugi rząd przesunięty), szczotkowane, głęboko
    fazowane, ze śrubami na łączeniach. Chłodny niebieskawy grafit."""
    img = np.zeros((N, N, 3), float)
    rnd = np.random.default_rng(401)
    idx = np.zeros((N, N), int)
    yy, xx = np.mgrid[0:N, 0:N]
    row = yy // 8
    col = ((xx + (row % 2) * 8) % N) // 16
    idx = row * 2 + col
    tones = 0.88 + 0.2 * rnd.random(8)
    base = np.array([78, 90, 108], float)
    streak = np.convolve(np.tile(rnd.random(N), 3), np.ones(3) / 3, 'same')[N:2 * N]
    img[:] = base
    img *= tones[idx][..., None]
    img *= (0.9 + 0.16 * streak)[:, None, None]
    img *= (0.94 + 0.1 * fbm(402))[..., None]
    for w, (kl, kd) in enumerate(((1.32, 0.5), (1.12, 0.78))):
        up = np.roll(idx, 1 + w, 0) != idx
        left = np.roll(idx, 1 + w, 1) != idx
        down = np.roll(idx, -1 - w, 0) != idx
        right = np.roll(idx, -1 - w, 1) != idx
        img[up | left] *= kl
        img[(down | right) & ~(up | left)] *= kd
    # śruby na środku krótszych boków płyt
    for r in range(4):
        y = r * 8 + 3
        off = (r % 2) * 8
        for c in range(2):
            x = (c * 16 + 2 - off) % N
            bolt(img, x, y, (172, 182, 196))
    return to_image(img)


# ------------------------------------------------------------------ P5 pancerz heksagonalny

P5_POINTS = [(8, 8), (24, 8), (0, 24), (16, 24)]


def p5():
    """Heksagonalne płyty pancerza (zawijana siatka, ok. 16 px), grafitowo-oliwkowe, z fazą i
    wytłoczonym pierścieniem i śrubą w środku. Wzór łączy się przez bloki."""
    idx, f1, f2 = voronoi(P5_POINTS)
    edge = (f2 - f1) < 1.2
    img = np.zeros((N, N, 3), float)
    base = np.array([78, 88, 70], float)
    tones = [1.0, 0.9, 0.95, 1.06]
    img[:] = base
    img *= np.array(tones)[idx][..., None]
    img *= (0.9 + 0.16 * fbm(501))[..., None]
    # środek płyty lekko wypukły
    dome = np.clip((f2 - f1) / 8, 0, 1)
    img *= (0.84 + 0.26 * dome)[..., None]
    cell_bevel(img, np.where(edge, -1, idx), edge, 1.3, 0.62)
    img[edge] = np.array([24, 26, 24], float)
    # pierścień wokół środka płyty (wytłoczenie)
    ring = ~edge & (np.abs(f1 - 4.0) < 0.6)
    img[ring] *= 0.78
    ring_l = ~edge & (np.abs(f1 - 3.2) < 0.5)
    img[ring_l] *= 1.12
    # śruba w środku każdej płyty
    for px, py in P5_POINTS:
        bolt(img, int(px) - 1, int(py) - 1, (150, 158, 144))
    return to_image(img)


TEXTURES = {'p1': p1, 'p2': p2, 'p3': p3, 'p4': p4, 'p5': p5}
