#!/usr/bin/env python3
"""Tekstury bloków bazowych P1–P5 (32×32) dla gen_bloki_bazowe.py.

Rysowane w numpy: kolor bazowy + szum wartości (zawijany, więc tekstura kafelkuje się bez szwów),
fazowane krawędzie (jasna góra i lewa, ciemny dół i prawa, jak światło w Minecrafcie), cień kontaktowy
przy elementach, które wystają, i zużycie na krawędziach. Każdy poziom ma wyraźny kolor i kształt:
P1 drewniany szkielet, P2 kamień ciosany, P3 blacha falista, P4 stal zbrojona, P5 pancerz wojskowy.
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


# ------------------------------------------------------------------ P1 szkielet drewniany

def p1():
    """Pionowe deski z usłojeniem i sękami w ramie z ciemnych belek, ukośny zastrzał i gwoździe."""
    rnd = np.random.default_rng(11)
    img = np.zeros((N, N, 3), float)
    xs = np.arange(N)
    ys = np.arange(N)
    plank_cols = [(3, 9), (10, 16), (17, 22), (23, 28)]
    base = np.array([158, 112, 64], float)
    for i, (a, b) in enumerate(plank_cols):
        tone = 0.88 + 0.22 * rnd.random()
        phase = rnd.random() * 6
        for x in range(a, b + 1):
            grain = np.sin(ys * 0.55 + phase + (x - a) * 0.9 + np.sin(ys * 0.21 + i) * 1.6)
            k = tone * (1 + 0.07 * grain)
            img[:, x] = base * k[:, None]
        img[:, a] *= 1.12          # jasna krawędź deski
        img[:, b] *= 0.7           # szpara
        # sęk
        ky = int(rnd.integers(6, 26))
        kx = (a + b) // 2
        for dy in range(-2, 3):
            for dx in range(-1, 2):
                d = (dy / 2.2) ** 2 + (dx / 1.3) ** 2
                if d <= 1:
                    img[(ky + dy) % N, kx + dx] *= 0.62 + 0.3 * d
    img *= (0.94 + 0.12 * fbm(12))[..., None]
    beam = np.array([96, 62, 34], float)
    beam_n = (0.9 + 0.2 * fbm(13))[..., None]
    frame = np.zeros((N, N), bool)
    frame[:3, :] = frame[-3:, :] = True
    frame[:, :3] = frame[:, -3:] = True
    img[frame] = (beam * beam_n)[frame]
    # zastrzał: pas 3 px z lewego dołu do prawej góry
    yy, xx = np.mgrid[0:N, 0:N]
    dist = (xx + yy - (N - 1)) / np.sqrt(2)
    brace = (np.abs(dist) <= 1.6) & ~frame
    img[brace] = (beam * 1.08 * beam_n)[brace]
    img[(np.abs(dist - 1.9) < 0.6) & ~frame] *= 0.6       # cień pod zastrzałem
    img[(np.abs(dist + 1.9) < 0.6) & ~frame] *= 1.0
    # fazy belek
    bevel(img, 0, 0, N - 1, N - 1, 1.25, 0.6)
    img[3, 3:N - 3] *= 0.62       # cień ramy na deskach
    img[3:N - 3, 3] *= 0.7
    img[N - 4, 3:N - 3] *= 1.08
    for x, y in ((1, 1), (N - 3, 1), (1, N - 3), (N - 3, N - 3), (14, 14)):
        bolt(img, x, y, (92, 92, 98))
    return to_image(img)


# ------------------------------------------------------------------ P2 kamień ciosany

def p2():
    """Ciosy w trzech rzędach, każdy z własnym odcieniem i fazą, wpuszczone fugi i drobne rysy."""
    rnd = np.random.default_rng(21)
    img = canvas((86, 86, 90))           # fuga
    noise = fbm(22)
    speck = np.random.default_rng(23).random((N, N))
    rows = [(0, 9, [(0, 13), (14, 31)]), (10, 20, [(0, 6), (7, 22), (23, 31)]), (21, 31, [(0, 15), (16, 31)])]
    for y0, y1, stones in rows:
        for x0, x1 in stones:
            tone = 128 + rnd.integers(-14, 15)
            warm = rnd.integers(-3, 5)
            sx0, sy0, sx1, sy1 = x0 + 1, y0 + 1, x1, y1
            reg = (slice(sy0, sy1 + 1), slice(sx0, sx1 + 1))
            img[reg] = np.array([tone + warm, tone, tone - warm + 2], float)
            img[reg] *= (0.86 + 0.26 * noise[reg])[..., None]
            sp = speck[reg]
            img[reg][sp > 0.93] *= 0.8
            img[reg][sp < 0.05] *= 1.12
            bevel(img, sx0, sy0, sx1, sy1, 1.2, 0.68, width=2)
            # rysa
            if rnd.random() < 0.5 and sx1 - sx0 > 8:
                cx = int(rnd.integers(sx0 + 3, sx1 - 3))
                cy = sy0 + 2
                for _ in range(int(rnd.integers(3, 6))):
                    if cy >= sy1 - 1:
                        break
                    img[cy, cx] *= 0.68
                    cy += 1
                    cx += int(rnd.integers(-1, 2))
    # krawędź bloku
    bevel(img, 0, 0, N - 1, N - 1, 1.1, 0.75)
    return to_image(img)


# ------------------------------------------------------------------ P3 blacha falista

def p3():
    """Blacha falista z cieniowaniem fali, zakładka z nitami w połowie, zacieki rdzy i kątownik na brzegu."""
    img = np.zeros((N, N, 3), float)
    xs = np.arange(N)
    wave = 0.5 + 0.5 * np.cos(xs * 2 * np.pi / 8)          # 4 fale na blok
    slope = -np.sin(xs * 2 * np.pi / 8)                     # światło z lewej
    k = 0.78 + 0.22 * wave + 0.16 * slope
    base = np.array([172, 178, 184], float)
    img[:] = base * k[None, :, None]
    img *= (0.93 + 0.12 * fbm(31))[..., None]
    # zakładka: dolna blacha wchodzi pod górną w połowie
    img[15, :] *= 0.55
    img[16, :] *= 1.2
    # rdza: zacieki w dół od nitów i plamy
    rust = np.array([150, 82, 44], float)
    rn = vnoise(32, 8)
    patch = np.clip((rn - 0.7) / 0.2, 0, 1) * 0.3
    patch[14:18, :] = 0
    tint(img, patch, rust, 1.0)
    rnd = np.random.default_rng(33)
    for x in (6, 14, 22, 30):
        length = int(rnd.integers(4, 10))
        for i in range(length):
            a = 0.4 * (1 - i / length)
            y = 18 + i
            if y < N - 3:
                img[y, x - 1] = img[y, x - 1] * (1 - a) + rust * a
    # kątownik na brzegu
    frame_c = np.array([128, 132, 138], float)
    fr = np.zeros((N, N), bool)
    fr[:2, :] = fr[-2:, :] = True
    fr[:, :2] = fr[:, -2:] = True
    img[fr] = frame_c * (0.9 + 0.2 * fbm(34))[fr][..., None]
    bevel(img, 0, 0, N - 1, N - 1, 1.3, 0.55)
    img[2, 2:N - 2] *= 0.6
    img[2:N - 2, 2] *= 0.72
    # nity na zakładce i w rogach
    for x in (2, 9, 17, 25):
        bolt(img, x + 2, 16, (205, 208, 212))
    for x, y in ((0, 0), (N - 2, 0), (0, N - 2), (N - 2, N - 2)):
        bolt(img, x, y, (205, 208, 212))
    return to_image(img)


# ------------------------------------------------------------------ P4 stal zbrojona

def p4():
    """Szczotkowana ciemna stal w czterech polach, gruby krzyż z płaskowników, śruby sześciokątne."""
    img = np.zeros((N, N, 3), float)
    rnd = np.random.default_rng(41)
    streak = rnd.random(N)
    streak = np.convolve(np.tile(streak, 3), np.ones(3) / 3, 'same')[N:2 * N]
    base = np.array([82, 92, 106], float)
    img[:] = base * (0.9 + 0.16 * streak)[:, None, None]
    img *= (0.92 + 0.14 * fbm(42))[..., None]
    # pola (płyty) z fazą
    for x0, y0, x1, y1 in ((2, 2, 13, 13), (18, 2, 29, 13), (2, 18, 13, 29), (18, 18, 29, 29)):
        bevel(img, x0, y0, x1, y1, 1.18, 0.7)
    # płaskowniki
    strap = np.array([126, 136, 150], float)
    sn = (0.92 + 0.14 * fbm(43))[..., None]
    v = rect_mask(14, 0, 17, N - 1)
    h = rect_mask(0, 14, N - 1, 17)
    border = np.zeros((N, N), bool)
    border[:2, :] = border[-2:, :] = True
    border[:, :2] = border[:, -2:] = True
    m = v | h | border
    img[m] = (strap * sn)[m]
    bevel(img, 14, 0, 17, N - 1, 1.25, 0.6)
    bevel(img, 0, 14, N - 1, 17, 1.25, 0.6)
    bevel(img, 0, 0, N - 1, N - 1, 1.3, 0.5)
    # cień kontaktowy płaskowników na płycie
    img[2:14, 18] *= 0.65
    img[2:14, 13] *= 1.0
    img[18, 2:14] *= 0.65
    img[18, 18:30] *= 0.65
    img[2:14, 2] *= 0.75
    img[2, 2:14] *= 0.75
    # zużycie krawędzi: jaśniejsze piksele na rogach płaskowników
    wear = rnd.random((N, N)) > 0.86
    img[m & wear] *= 1.18
    # śruby
    for x, y in ((5, 5), (25, 5), (5, 25), (25, 25), (15, 15), (15, 4), (15, 26), (4, 15), (26, 15)):
        bolt(img, x, y, (190, 198, 210))
    return to_image(img)


# ------------------------------------------------------------------ P5 pancerz wojskowy

def p5():
    """Grafitowo-oliwkowy pancerz: blacha ryflowana w środku, gruba rama z fazą, pasy ostrzegawcze góra i dół."""
    img = np.zeros((N, N, 3), float)
    base = np.array([62, 68, 58], float)
    img[:] = base
    img *= (0.9 + 0.16 * fbm(51))[..., None]
    # blacha ryflowana w polu środkowym: krótkie wypukłe kreski na przemian / i \ w polach 4×4
    yy, xx = np.mgrid[0:N, 0:N]
    inner = rect_mask(6, 8, 25, 23)
    img[inner] *= 0.84
    for cy in range(8, 24, 4):
        for cx in range(6, 26, 4):
            slash = ((cx - 6) // 4 + (cy - 8) // 4) % 2 == 0
            pts = [(cx + 1, cy + 2), (cx + 2, cy + 1)] if slash else [(cx + 1, cy + 1), (cx + 2, cy + 2)]
            for px, py in pts:
                img[py, px] *= 1.6
            sx, sy = pts[-1] if slash else pts[-1]
            if sy + 1 <= 23:
                img[sy + 1, sx] *= 0.72
    bevel(img, 6, 8, 25, 23, 0.6, 1.35)          # wpuszczone pole: odwrócona faza
    # rama i narożne płyty
    for x0, y0, x1, y1 in ((0, 6, 5, 25), (26, 6, 31, 25)):
        bevel(img, x0, y0, x1, y1, 1.25, 0.6)
    # pasy ostrzegawcze góra i dół
    yellow = np.array([226, 178, 36], float)
    black = np.array([30, 30, 28], float)
    stripes = ((xx + yy) // 3) % 2 == 0
    band = (yy < 6) | (yy > 25)
    img[band & stripes] = yellow
    img[band & ~stripes] = black
    img[band] *= (0.85 + 0.2 * fbm(52))[band][..., None]
    # zarysowania farby na pasach
    rnd = np.random.default_rng(53)
    scratch = rnd.random((N, N)) > 0.9
    img[band & scratch] = (base * 1.3)
    bevel(img, 0, 0, N - 1, 5, 1.25, 0.55)
    bevel(img, 0, 26, N - 1, N - 1, 1.25, 0.55)
    bevel(img, 0, 0, N - 1, N - 1, 1.3, 0.5)
    # śruby
    for x, y in ((2, 9), (2, 21), (28, 9), (28, 21), (2, 15), (28, 15)):
        bolt(img, x, y, (150, 156, 144))
    return to_image(img)


TEXTURES = {'p1': p1, 'p2': p2, 'p3': p3, 'p4': p4, 'p5': p5}
