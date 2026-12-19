#!/usr/bin/env python3
"""Tekstury bloków bazowych P1–P5 (32×32) dla gen_bloki_bazowe.py.

Nie pikselowy styl Minecrafta, tylko realistyczny render: dla każdego materiału liczymy w 128×128 mapę
wysokości, z niej normalne, i oświetlamy ją jak w programie 3D (światło z lewej góry, rozproszenie, połysk
metalu, cienie w zagłębieniach). Kolor (albedo) ma zużycie, rdzę, odpryski farby. Wynik jest zmniejszany
do 32×32 filtrem Lanczosa, więc cieniowanie jest gładkie, a nie z płaskich plam pikseli. Wszystkie mapy są
zawijane (periodyczne), więc tekstura kafelkuje się bez szwu i ściana wygląda jak jedna powierzchnia.

P1 palisada z bali, P2 mur z polnych kamieni, P3 łatana blacha, P4 stalowe płyty w cegłę, P5 pancerz z
sześciokątnych płyt.
"""
import numpy as np
from PIL import Image

N = 128          # rozdzielczość renderu
OUT = 32         # rozdzielczość tekstury w paczce
LIGHT = np.array([-0.48, -0.58, 0.66])
LIGHT = LIGHT / np.linalg.norm(LIGHT)
HALF = LIGHT + np.array([0, 0, 1.0])
HALF = HALF / np.linalg.norm(HALF)


# ------------------------------------------------------------------ szum i filtry (zawijane)

def vnoise(seed, cx, cy=None, size=N):
    """Szum wartości 0..1, periodyczny; cx, cy = liczba oczek siatki w poziomie i pionie."""
    cy = cx if cy is None else cy
    rnd = np.random.default_rng(seed)
    grid = rnd.random((cy, cx))

    def axis(cells):
        t = np.arange(size) * cells / size
        i0 = np.floor(t).astype(int)
        f = t - i0
        return i0, (i0 + 1) % cells, f * f * (3 - 2 * f)

    y0, y1, fy = axis(cy)
    x0, x1, fx = axis(cx)
    a = grid[np.ix_(y0, x0)]
    b = grid[np.ix_(y0, x1)]
    c = grid[np.ix_(y1, x0)]
    d = grid[np.ix_(y1, x1)]
    fx = fx[None, :]
    fy = fy[:, None]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(seed, base=4, octaves=4, sx=1, sy=1):
    out = np.zeros((N, N))
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        cells = base * 2 ** o
        out += amp * vnoise(seed + o, max(1, cells * sx), max(1, cells * sy))
        tot += amp
        amp *= 0.5
    return out / tot


def blur(a, sigma):
    """Rozmycie Gaussa przez FFT (z natury periodyczne)."""
    f = np.fft.fftfreq(N)
    g = np.exp(-2 * (np.pi * sigma) ** 2 * (f[:, None] ** 2 + f[None, :] ** 2))
    return np.real(np.fft.ifft2(np.fft.fft2(a) * g))


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


YY, XX = np.mgrid[0:N, 0:N].astype(float) + 0.5


def wrap_dist(px, py):
    dx = np.abs(XX - px)
    dx = np.minimum(dx, N - dx)
    dy = np.abs(YY - py)
    dy = np.minimum(dy, N - dy)
    return np.hypot(dx, dy)


def voronoi(points):
    """Indeks najbliższego punktu oraz F1, F2 (odległości do dwóch najbliższych), z zawijaniem."""
    ds = np.stack([wrap_dist(px, py) for px, py in points])
    order = np.argsort(ds, axis=0)
    f = np.take_along_axis(ds, order, axis=0)
    return order[0], f[0], f[1]


def dome(px, py, r, hgt):
    d = wrap_dist(px, py)
    return hgt * np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1)), d < r


# ------------------------------------------------------------------ oświetlenie

def render(height, albedo, metal=0.0, gloss=24.0, spec=0.35, ao_k=0.09):
    """Oświetla mapę wysokości (w pikselach renderu) kolorem albedo (N×N×3, 0..255).
    metal: 0..1 (skalar albo mapa) – ile połysku; gloss – ostrość odblasku."""
    h = height
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2
    n = np.stack([-gx, -gy, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    diff = np.clip(n @ LIGHT, 0, 1)
    ao = np.clip(1 - ao_k * np.clip(blur(h, 5) - h, 0, None), 0.35, 1)
    ao *= np.clip(1 - 0.5 * ao_k * np.clip(blur(h, 2) - h, 0, None), 0.5, 1)
    sp = np.clip(n @ HALF, 0, 1) ** gloss
    metal = np.broadcast_to(np.asarray(metal, float), h.shape)
    col = albedo * (0.30 + 0.85 * diff)[..., None] * ao[..., None]
    col += (255 * spec * sp * metal * ao)[..., None] * np.array([1.0, 1.0, 1.02])
    return col


def mix(a, b, t):
    t = np.asarray(t, float)
    if t.ndim == 2:
        t = t[..., None]
    return a * (1 - t) + b * t


def solid(rgb):
    out = np.zeros((N, N, 3))
    out[:] = rgb
    return out


def to_image(img, size=OUT):
    """Zmniejsza render do rozmiaru tekstury. Obraz jest najpierw powielany 3×3, żeby filtr na brzegach
    brał piksele z sąsiedniego kafla (tekstura dalej kafelkuje się bez szwu)."""
    big = Image.fromarray(np.clip(np.tile(img, (3, 3, 1)), 0, 255).astype(np.uint8), 'RGB')
    small = big.resize((3 * size, 3 * size), Image.LANCZOS)
    return small.crop((size, size, 2 * size, 2 * size)).convert('RGBA')


# ------------------------------------------------------------------ P1 palisada z bali

def p1():
    """Cztery poziome bale z korą (bruzdy wzdłuż bala), przetarte jaśniejsze drewno na wierzchu,
    głębokie szpary i oplot z liny w środku bloku."""
    rnd = np.random.default_rng(101)
    logs = 4
    lh = N / logs
    t = (YY % lh) / lh
    idx = (YY // lh).astype(int)
    profile = np.sqrt(np.clip(1 - (2 * t - 1) ** 2, 0, 1))
    bark = fbm(102, base=2, sx=1, sy=6)
    bark_fine = fbm(103, base=8, sx=1, sy=4)
    h = 14 * profile + 3 * bark + 1.2 * bark_fine
    bark_col = np.array([84, 58, 36])
    wood_col = np.array([182, 134, 82])
    worn = smoothstep(0.5, 0.72, bark) * smoothstep(0.5, 0.95, profile)
    tone = np.ones((N, N))
    for k in range(logs):
        tone[idx == k] = 0.9 + 0.2 * rnd.random()
    alb = mix(solid(bark_col), solid(wood_col), worn * 0.9)
    alb *= (tone * (0.85 + 0.3 * fbm(104, base=8)))[..., None]
    # oplot z liny (pionowy)
    rx0, rw = 0.38 * N, 12
    in_rope = (XX > rx0) & (XX < rx0 + rw)
    rope_t = (XX - rx0) / rw
    twist = 0.5 + 0.5 * np.sin(YY * 0.9 + XX * 0.6)
    rope_h = 17 + 3 * np.sqrt(np.clip(1 - (2 * rope_t - 1) ** 2, 0, 1)) + 1.5 * twist
    h = np.where(in_rope, rope_h, h)
    rope_col = np.array([196, 170, 118]) * (0.8 + 0.3 * twist)[..., None]
    alb = np.where(in_rope[..., None], rope_col, alb)
    return to_image(render(h, alb, metal=0.0, spec=0.05, ao_k=0.07))


# ------------------------------------------------------------------ P2 mur z polnych kamieni

P2_POINTS = [(16, 20), (60, 12), (104, 24), (36, 52), (84, 56), (120, 68), (12, 84), (52, 92), (96, 100), (28, 120), (72, 124)]


def p2():
    """Polne kamienie (Voronoi) wypukłe i chropowate, różne odcienie, zaprawa w głębi i mech w szparach."""
    rnd = np.random.default_rng(201)
    idx, f1, f2 = voronoi(P2_POINTS)
    edge = (f2 - f1) / 2
    stone = smoothstep(1.5, 9, edge)
    rough = fbm(202, base=8)
    h = 14 * np.sqrt(stone) + 3 * rough * stone + 1.2 * fbm(203, base=16)
    tones = rnd.uniform(0.8, 1.12, len(P2_POINTS))
    hue = rnd.uniform(-1, 1, len(P2_POINTS))
    alb = np.array([140, 136, 130]) * tones[idx][..., None]
    alb[..., 0] += 12 * hue[idx]
    alb[..., 2] -= 10 * hue[idx]
    alb *= (0.85 + 0.3 * rough)[..., None]
    mortar = np.array([116, 108, 94]) * (0.8 + 0.3 * fbm(205, base=16))[..., None]
    alb = mix(mortar, alb, stone)
    moss = smoothstep(0.5, 0.7, fbm(206, base=4)) * (1 - smoothstep(2, 7, edge))
    alb = mix(alb, solid((76, 104, 54)), moss * 0.85)
    return to_image(render(h, alb, metal=0.0, spec=0.06, ao_k=0.1))


# ------------------------------------------------------------------ P3 łatana blacha

P3_PLATES = [(0, 0, 55, 63, True), (56, 0, 127, 63, False), (0, 64, 23, 127, False),
             (24, 64, 87, 127, True), (88, 64, 127, 127, False)]


def p3():
    """Arkusze blachy (falista i płaska) różnej wielkości ze spawami na łączeniach, nitami,
    wgnieceniami, rdzą i zaciekami. Szwy przesunięte względem brzegu bloku."""
    sx, sy = 20, 12
    X = (XX - sx) % N
    Y = (YY - sy) % N
    idx = np.zeros((N, N), int)
    corr = np.zeros((N, N), bool)
    for k, (x0, y0, x1, y1, c) in enumerate(P3_PLATES):
        m = (X >= x0) & (X < x1 + 1) & (Y >= y0) & (Y < y1 + 1)
        idx[m] = k
        if c:
            corr |= m
    seam = (np.roll(idx, 1, 0) != idx) | (np.roll(idx, 1, 1) != idx)
    near = seam | np.roll(seam, 1, 0) | np.roll(seam, -1, 0) | np.roll(seam, 1, 1) | np.roll(seam, -1, 1)
    h = np.where(corr, 2.4 * np.sin(XX * 2 * np.pi / 16), 0.0)
    h += 3 * (fbm(302, base=4) - 0.5) + 0.6 * fbm(303, base=16)
    h += 1.5 * idx
    h = np.where(near, h + 2.5 + 1.2 * np.sin((XX + YY) * 1.6), h)
    for k, (x0, y0, x1, y1, c) in enumerate(P3_PLATES):
        for x in np.arange(x0 + 7, x1 - 3, 14):
            for y in (y0 + 6, y1 - 5):
                dh, m = dome((x + sx) % N, (y + sy) % N, 3.2, 3.0)
                h = np.where(m, h + dh, h)
    shades = np.array([(172, 176, 180), (150, 156, 162), (180, 178, 170), (140, 146, 154), (164, 162, 152)], float)
    alb = shades[idx] * (0.85 + 0.25 * fbm(304, base=8))[..., None]
    rust = smoothstep(0.58, 0.78, fbm(305, base=4))
    drip = np.zeros((N, N))
    streak = np.random.default_rng(306).random(N)
    hseam = np.roll(idx, 1, 0) != idx
    for x in range(N):
        if streak[x] < 0.4:
            length = int(10 + 30 * streak[x])
            for y0 in np.where(hseam[:, x])[0]:
                ys = (y0 + np.arange(length)) % N
                drip[ys, x] = np.maximum(drip[ys, x], 1 - np.arange(length) / length)
    drip = blur(drip, 0.8)
    rust = np.clip(rust * 0.85 + drip * 0.8, 0, 1)
    alb = mix(alb, np.array([140, 72, 34]) * (0.8 + 0.4 * fbm(307, base=16))[..., None], rust)
    alb = np.where(near[..., None], np.array([92, 86, 80]) * (0.9 + 0.3 * fbm(308, base=32))[..., None], alb)
    metal = (1 - rust) * 0.9
    return to_image(render(h, alb, metal=metal, gloss=18, spec=0.45, ao_k=0.12))


# ------------------------------------------------------------------ P4 stalowe płyty w cegłę

def p4():
    """Grube płyty ze stali (połowa × ćwierć bloku, co drugi rząd przesunięty), szczotkowane, z fazą,
    śrubami sześciokątnymi i przetarciami do gołego metalu na krawędziach."""
    rnd = np.random.default_rng(401)
    pw, ph = 64, 32
    row = (YY // ph).astype(int)
    xs = (XX + (row % 2) * pw / 2) % N
    lx = xs % pw
    ly = YY % ph
    edge = np.minimum(np.minimum(lx, pw - lx), np.minimum(ly, ph - ly))
    bevel = np.clip(edge, 0, 5)
    brushed = fbm(403, base=2, sx=1, sy=24)
    h = 3.0 * bevel + 0.6 * (fbm(402, base=4) - 0.5) + 0.4 * brushed
    plate_id = row * 2 + (xs // pw).astype(int)
    tones = rnd.uniform(0.9, 1.08, 8)
    alb = np.array([88, 100, 118]) * tones[plate_id][..., None] * (0.85 + 0.3 * brushed)[..., None]
    wear = (bevel < 4.5) & (bevel > 0.5) & (fbm(404, base=16) > 0.5)
    alb = np.where(wear[..., None], np.array([170, 178, 188]) * (0.9 + 0.2 * brushed)[..., None], alb)
    for r in range(N // ph):
        off = (r % 2) * pw / 2
        for c in range(N // pw):
            for ex in (10, pw - 10):
                px = (c * pw + ex - off) % N
                py = r * ph + ph / 2
                d = wrap_dist(px, py)
                dx = XX - px
                dx = (dx + N / 2) % N - N / 2
                ang = np.arctan2(YY - py, dx)
                hexr = 4.6 / np.cos(((ang + np.pi / 6) % (np.pi / 3)) - np.pi / 6)
                m = d < hexr
                washer = (d < 7) & ~m
                h = np.where(washer, 15.5, h)
                h = np.where(m, 17 + 2.0 * (1 - d / 5), h)
                alb = np.where((m | washer)[..., None], np.array([150, 156, 164]), alb)
    return to_image(render(h, alb, metal=1.0, gloss=30, spec=0.5, ao_k=0.11))


# ------------------------------------------------------------------ P5 pancerz heksagonalny

P5_POINTS = [(32, 32), (96, 32), (0, 96), (64, 96)]


def p5():
    """Sześciokątne płyty pancerza w wojskowej oliwkowej farbie: faza, wytłoczony pierścień i śruba
    w środku, odpryski farby do metalu na krawędziach, ciemne szczeliny."""
    idx, f1, f2 = voronoi(P5_POINTS)
    edge = (f2 - f1) / 2
    bev = np.clip(edge - 1.5, 0, 6)
    h = 2.6 * bev
    h -= 3.5 * np.exp(-((f1 - 20) / 2.2) ** 2)
    h += 0.5 * fbm(501, base=8)
    center = 1 - smoothstep(5, 8, f1)
    h += 6 * center * np.sqrt(np.clip(1 - (f1 / 8) ** 2, 0, 1))
    tones = np.array([1.0, 0.92, 0.96, 1.05])
    paint = np.array([96, 108, 78]) * tones[idx][..., None]
    paint = mix(paint, np.array([70, 76, 58]), smoothstep(0.5, 0.6, fbm(502, base=3)) * 0.6)
    paint *= (0.88 + 0.2 * fbm(503, base=16))[..., None]
    chip = ((bev < 3.5) & (bev > 0.2) & (fbm(504, base=16) > 0.56)) | (fbm(505, base=32) > 0.8)
    metal_col = np.array([152, 154, 152]) * (0.9 + 0.2 * fbm(506, base=16))[..., None]
    alb = np.where(chip[..., None], metal_col, paint)
    alb = np.where((edge < 1.5)[..., None], np.array([22, 24, 22]), alb)
    alb = np.where((center > 0.5)[..., None], np.array([124, 128, 120]), alb)
    metal = np.where(chip | (center > 0.5), 1.0, 0.15)
    return to_image(render(h, alb, metal=metal, gloss=26, spec=0.45, ao_k=0.11))


# ------------------------------------------------------------------ styl spokojny
#
# Mniej detali i kontrastu niż wersje wyżej (zostają do porównania): deski, ciosy, gładka blacha z nitami,
# szczotkowana płyta stalowa ze śrubami, matowa płyta pancerna.

def soft_render(h, alb, metal=0.0, spec=0.18, gloss=20):
    return render(h, alb, metal=metal, gloss=gloss, spec=spec, ao_k=0.05)

def s1():
    # deski pionowe, 4 na blok, delikatne słoje
    rnd = np.random.default_rng(1)
    pw = N / 4
    k = (XX // pw).astype(int)
    lx = XX % pw
    tone = rnd.uniform(0.92, 1.06, 4)[k]
    grain = fbm(2, base=2, sx=6, sy=1)
    h = 1.5 * np.clip(np.minimum(lx, pw - lx), 0, 2) + 0.6 * grain
    alb = np.array([164, 122, 78]) * (tone * (0.92 + 0.12 * grain))[..., None]
    return to_image(soft_render(h, alb, spec=0.04))

def s2():
    # duże ciosy: 2 rzędy, przesunięte, płaskie z lekką fazą
    ph, pw = 64, 64
    row = (YY // ph).astype(int)
    xs = (XX + (row % 2) * 32) % N
    e = np.minimum(np.minimum(xs % pw, pw - xs % pw), np.minimum(YY % ph, ph - YY % ph))
    rnd = np.random.default_rng(3)
    idx = row * 2 + (xs // pw).astype(int)
    tone = rnd.uniform(0.93, 1.05, 4)[idx]
    h = 1.6 * np.clip(e, 0, 3) + 0.8 * fbm(4, base=8)
    alb = np.array([146, 144, 140]) * (tone * (0.93 + 0.1 * fbm(5, base=8)))[..., None]
    return to_image(soft_render(h, alb, spec=0.04))

def s3():
    # gładka blacha, jedna pozioma zakładka, kilka nitów
    h = 0.5 * fbm(6, base=4) + np.where(YY > 64, 1.2, 0)
    alb = np.array([168, 172, 176]) * (0.94 + 0.08 * fbm(7, base=4))[..., None]
    for x in (16, 48, 80, 112):
        dh, m = dome(x, 70, 2.8, 2.0)
        h = np.where(m, h + dh, h)
    return to_image(soft_render(h, alb, metal=0.7, spec=0.25))

def s4():
    # płyta stalowa z delikatną fazą i 4 śrubami
    e = np.minimum(np.minimum(XX, N - XX), np.minimum(YY, N - YY))
    brushed = fbm(8, base=2, sx=1, sy=20)
    h = 1.4 * np.clip(e, 0, 4) + 0.3 * brushed
    alb = np.array([104, 114, 128]) * (0.94 + 0.1 * brushed)[..., None]
    for x, y in ((16, 16), (112, 16), (16, 112), (112, 112)):
        dh, m = dome(x, y, 4.0, 3.0)
        h = np.where(m, h + dh, h)
    return to_image(soft_render(h, alb, metal=0.9, spec=0.3, gloss=26))

def s5():
    # ciemna płyta pancerna, dwie poziome fugi, matowa oliwkowo-grafitowa
    e = np.minimum(np.minimum(XX, N - XX), np.minimum(YY, N - YY))
    band = np.abs(((YY + 21) % 43) - 21.5)
    h = 1.4 * np.clip(e, 0, 4) + 0.4 * fbm(9, base=6)
    alb = np.array([70, 76, 66]) * (0.94 + 0.08 * fbm(10, base=4))[..., None]
    for x, y in ((16, 16), (112, 16), (16, 112), (112, 112)):
        dh, m = dome(x, y, 3.5, 2.5)
        h = np.where(m, h + dh, h)
    return to_image(soft_render(h, alb, metal=0.5, spec=0.2))


# ------------------------------------------------------------------ styl średni
#
# Spokojna baza ze stylu wyżej plus kilka detali na poziom: okucia i sęki, obite krawędzie ciosów,
# rdza przy nitach, żebro i przetarcia na stali, nakładka i pas ostrzegawczy na pancerzu.

def R(h, alb, metal=0.0, spec=0.2, gloss=22):
    return render(h, alb, metal=metal, gloss=gloss, spec=spec, ao_k=0.07)

def edge():
    return np.minimum(np.minimum(XX, N - XX), np.minimum(YY, N - YY))

def bolts(h, alb, pts, r=3.6, hh=2.6, col=(150, 152, 156)):
    m_all = np.zeros((N, N), bool)
    for x, y in pts:
        dh, m = dome(x, y, r, hh)
        h = np.where(m, h + dh, h)
        m_all |= m
    alb = np.where(m_all[..., None], np.array(col), alb)
    return h, alb, m_all

def m1():
    """Deski pionowe z sękami i słojami, poziome okucie z blachy u góry i u dołu z gwoździami."""
    rnd = np.random.default_rng(1)
    pw = N / 4
    k = (XX // pw).astype(int)
    lx = XX % pw
    tone = rnd.uniform(0.9, 1.08, 4)[k]
    grain = fbm(2, base=2, sx=8, sy=1)
    h = 1.6 * np.clip(np.minimum(lx, pw - lx), 0, 2) + 1.0 * grain
    alb = np.array([166, 122, 76]) * (tone * (0.86 + 0.22 * grain))[..., None]
    for i in range(4):                                    # sęki
        kx, ky = i * pw + rnd.uniform(8, pw - 8), rnd.uniform(15, N - 15)
        d = np.hypot((XX - kx) * 1.4, YY - ky)
        alb = mix(alb, np.array([96, 64, 38]), np.clip(1 - d / 5, 0, 1) * 0.85)
        h -= np.clip(1 - d / 5, 0, 1) * 0.8
    strap = ((YY > 14) & (YY < 26)) | ((YY > N - 26) & (YY < N - 14))
    h = np.where(strap, 5 + 0.4 * fbm(3, base=16), h)
    alb = np.where(strap[..., None], np.array([92, 92, 96]) * (0.9 + 0.2 * fbm(4, base=8))[..., None], alb)
    pts = [(i * pw + pw / 2, y) for i in range(4) for y in (20, N - 20)]
    h, alb, _ = bolts(h, alb, pts, 2.8, 2.0, (120, 120, 124))
    metal = np.where(strap, 0.7, 0.0)
    return to_image(R(h, alb, metal=metal, spec=0.25))

def m2():
    """Duże ciosy z lekko obitymi krawędziami, różnym odcieniem i drobnymi rysami."""
    ph, pw = 64, 64
    row = (YY // ph).astype(int)
    xs = (XX + (row % 2) * 32) % N
    lx, ly = xs % pw, YY % ph
    chip = fbm(5, base=16)
    e = np.minimum(np.minimum(lx, pw - lx), np.minimum(ly, ph - ly)) - 2.5 * chip
    rnd = np.random.default_rng(3)
    idx = row * 2 + (xs // pw).astype(int)
    tone = rnd.uniform(0.88, 1.08, 4)[idx]
    rough = fbm(6, base=8)
    h = 2.0 * np.clip(e, 0, 4) + 1.4 * rough
    alb = np.array([148, 144, 138]) * (tone * (0.86 + 0.2 * rough))[..., None]
    alb = np.where((e < 1)[..., None], np.array([92, 88, 82]), alb)
    crack = np.abs(fbm(7, base=3) - 0.5) < 0.012
    alb = np.where((crack & (e > 4))[..., None], alb * 0.7, alb)
    return to_image(R(h, alb, spec=0.05))

def m3():
    """Blacha z łagodną falą, zakładką z nitami i śladami rdzy przy nitach."""
    wave = np.sin(XX * 2 * np.pi / 32)
    h = 1.6 * wave + 0.5 * fbm(8, base=4) + np.where(YY > 64, 1.5, 0)
    alb = np.array([166, 170, 174]) * (0.9 + 0.14 * fbm(9, base=4))[..., None]
    pts = [(x, 71) for x in range(8, N, 16)]
    rust = np.zeros((N, N))
    for x, y in pts:
        d = np.hypot((XX - x) * 1.6, np.clip(YY - y, 0, None) * 0.35 + np.clip(y - YY, 0, None) * 2)
        rust = np.maximum(rust, np.clip(1 - d / 9, 0, 1))
    rust *= 0.7 + 0.5 * fbm(10, base=16)
    alb = mix(alb, np.array([136, 80, 44]), np.clip(rust, 0, 0.8))
    h, alb, _ = bolts(h, alb, pts, 2.8, 2.2, (184, 186, 188))
    alb[YY.astype(int) == 64] *= 0.6
    return to_image(R(h, alb, metal=(1 - np.clip(rust, 0, 1)) * 0.8, spec=0.3))

def m4():
    """Szczotkowana płyta stalowa z wpuszczonym polem, poziomym żebrem wzmacniającym i śrubami; przetarte krawędzie."""
    e = edge()
    brushed = fbm(11, base=2, sx=1, sy=20)
    inset = (e > 12)
    h = 1.6 * np.clip(e, 0, 4) - np.where(inset, 2.0, 0) + 0.3 * brushed
    rib = np.abs(YY - N / 2) < 6
    h = np.where(rib, 4 + 1.5 * np.cos((YY - N / 2) / 6 * np.pi / 2), h)
    alb = np.array([100, 112, 128]) * (0.9 + 0.16 * brushed)[..., None]
    wear = (e < 4) & (fbm(12, base=16) > 0.55)
    alb = np.where(wear[..., None], np.array([168, 176, 186]), alb)
    pts = [(10, 10), (N - 10, 10), (10, N - 10), (N - 10, N - 10), (22, N / 2), (N - 22, N / 2)]
    h, alb, _ = bolts(h, alb, pts, 4.0, 3.0, (156, 162, 170))
    return to_image(R(h, alb, metal=0.9, spec=0.35, gloss=28))

def m5():
    """Matowa płyta pancerna z fazowanymi rogami, wypukłą nakładką w środku, pasem ostrzegawczym i śrubami."""
    e = edge()
    corner = np.minimum(np.minimum(XX + YY, (N - XX) + YY), np.minimum(XX + (N - YY), (N - XX) + (N - YY))) / np.sqrt(2)
    ee = np.minimum(e, corner - 10)
    h = 1.8 * np.clip(ee, 0, 5) + 0.4 * fbm(13, base=6)
    paint = np.array([74, 82, 66]) * (0.9 + 0.14 * fbm(14, base=4))[..., None]
    cx, cy = np.abs(XX - N / 2), np.abs(YY - N / 2 + 6)
    plate_e = np.minimum(36 - cx, 30 - cy)
    raised = plate_e > 0
    h = np.where(raised, h + 1.6 * np.clip(plate_e, 0, 3), h)
    alb = paint
    chip = (ee < 5) & (ee > 0.5) & (fbm(15, base=16) > 0.6)
    alb = np.where(chip[..., None], np.array([150, 152, 150]), alb)
    tab = (YY > N - 30) & (YY < N - 14) & (XX > N / 2 - 30) & (XX < N / 2 + 30)
    stripes = (((XX + YY) // 8) % 2 == 0)
    alb = np.where((tab & stripes)[..., None], np.array([210, 170, 44]), alb)
    alb = np.where((tab & ~stripes)[..., None], np.array([34, 34, 30]), alb)
    alb = np.where((ee < 0.5)[..., None], np.array([30, 32, 30]), alb)
    pts = [(16, 16), (N - 16, 16), (16, N - 16), (N - 16, N - 16)]
    h, alb, bm = bolts(h, alb, pts, 3.6, 2.6, (140, 146, 136))
    metal = np.where(chip | bm, 0.9, 0.2)
    return to_image(R(h, alb, metal=metal, spec=0.3))


# ------------------------------------------------------------------ styl surowy (używany w paczce)
#
# Klimat survivalowej bazy: szkielet z gałęzi, mur z polnego kamienia, zardzewiała blacha falista,
# spawana stal z nitami, ciężki malowany pancerz z włazem.

def RR(h, alb, metal=0.0, spec=0.15, gloss=18, ao=0.09):
    return render(h, alb, metal=metal, gloss=gloss, spec=spec, ao_k=ao)

def stick(h, alb, mask_fn, dist, radius, hbase, col, rough_seed):
    """Walcowy patyk: dist = odległość od osi."""
    m = dist < radius
    prof = np.sqrt(np.clip(1 - (dist / radius) ** 2, 0, 1))
    bark = fbm(rough_seed, base=4, sx=1, sy=6) if mask_fn == 'v' else fbm(rough_seed, base=4, sx=6, sy=1)
    hh = hbase + radius * 0.8 * prof + 0.8 * bark
    upd = m & (hh > h)
    h = np.where(upd, hh, h)
    c = np.array(col) * (0.75 + 0.4 * bark)[..., None] * (0.8 + 0.25 * prof)[..., None]
    alb = np.where(upd[..., None], c, alb)
    return h, alb

def r1():
    """Szkielet z gałęzi: ciemna pustka w środku, trzy poziome żerdzie, gęste pionowe, lekko krzywe witki."""
    rnd = np.random.default_rng(1)
    h = np.zeros((N, N)) + 0.5 * fbm(2, base=8)
    alb = np.array([28, 24, 20]) * (0.8 + 0.4 * fbm(3, base=8))[..., None]   # cień w głębi
    # pionowe witki
    for i in range(9):
        x0 = (i + 0.5) * N / 9 + rnd.uniform(-3, 3)
        amp = rnd.uniform(1, 3.5)
        ph = rnd.uniform(0, 6)
        r = rnd.uniform(2.2, 3.6)
        xc = x0 + amp * np.sin(YY * 2 * np.pi / N + ph)
        d = np.abs(((XX - xc) + N / 2) % N - N / 2)
        col = (150, 118, 80) if i % 3 else (126, 104, 80)
        h, alb = stick(h, alb, 'v', d, r, 2, col, 10 + i)
    # poziome żerdzie
    for j, y0 in enumerate((20, 84)):
        yc = y0 + 1.5 * np.sin(XX * 2 * np.pi / N + j)
        d = np.abs(YY - yc)
        h, alb = stick(h, alb, 'h', d, 7.0, 6, (132, 104, 74), 40 + j)
    return to_image(RR(h, alb, ao=0.11))

def r2():
    """Mur z nieregularnych kamieni (dużo drobnych i średnich), piaskowo-szary, chropowaty, zaprawa w głębi."""
    rnd = np.random.default_rng(5)
    pts = []
    for gy in range(4):
        for gx in range(4):
            pts.append(((gx + 0.5 + rnd.uniform(-0.3, 0.3)) * N / 4 + (gy % 2) * N / 8,
                        (gy + 0.5 + rnd.uniform(-0.25, 0.25)) * N / 4))
    idx, f1, f2 = voronoi([(x % N, y % N) for x, y in pts])
    e = (f2 - f1) / 2 - 1.5 * fbm(6, base=16)
    stone = smoothstep(0.6, 4, e)
    rough = fbm(7, base=8)
    h = 9 * np.sqrt(stone) + 3.5 * rough * stone + 1.2 * fbm(8, base=32)
    tones = rnd.uniform(0.82, 1.12, len(pts))
    warm = rnd.uniform(-1, 1, len(pts))
    alb = np.array([166, 154, 128]) * tones[idx][..., None]
    alb[..., 0] += 10 * warm[idx]
    alb[..., 2] -= 10 * warm[idx]
    alb *= (0.8 + 0.35 * rough)[..., None]
    mortar = np.array([132, 122, 100]) * (0.8 + 0.3 * fbm(9, base=16))[..., None]
    alb = mix(mortar, alb, stone)
    return to_image(RR(h, alb, spec=0.05, ao=0.1))

def corrugated(seed, rust_amt, base_grey, period=12):
    wave = np.sin(XX * 2 * np.pi / period)
    h = 2.4 * wave + 1.0 * (fbm(seed, base=3) - 0.5) * 3
    # dwa arkusze na zakładkę: górny wchodzi na dolny na wysokości 70
    lower = YY > 70
    h = np.where(lower, h, h + 2.0)
    seam = np.abs(YY - 70) < 1.2
    rust = np.clip(fbm(seed + 1, base=3) * 1.4 - 0.7 + rust_amt, 0, 1)
    streak = fbm(seed + 2, base=2, sx=8, sy=1)
    rust = np.clip(rust + 0.5 * (streak - 0.4), 0, 1)
    grey = np.array(base_grey) * (0.85 + 0.25 * fbm(seed + 3, base=8))[..., None]
    rust_col = mix(np.array([150, 74, 34]), np.array([96, 52, 30]), fbm(seed + 4, base=8))
    alb = mix(grey, rust_col, rust)
    alb = np.where(seam[..., None], alb * 0.45, alb)
    # gwoździe na zakładce i u góry
    for y in (74, 6):
        for x in range(6, N, 24):
            dh, m = dome(x, y, 2.2, 1.8)
            h = np.where(m, h + dh + 2, h)
            alb = np.where(m[..., None], np.array([70, 62, 56]), alb)
    return h, alb, rust

def r3():
    """Zardzewiała blacha falista, pionowe fale, dwa arkusze na zakładkę, rdza z prześwitami szarego metalu."""
    h, alb, rust = corrugated(20, 0.75, (150, 150, 146))
    return to_image(RR(h, alb, metal=(1 - rust) * 0.8, spec=0.3))

def r4():
    """Stal spawana z arkuszy różnej wielkości, szara z lekkim nalotem, grube spawy i nity na łączeniach."""
    plates = [(0, 0, 70, 52), (70, 0, 128, 52), (0, 52, 40, 128), (40, 52, 100, 128), (100, 52, 128, 128)]
    sx, sy = 14, 20
    X = (XX - sx) % N
    Y = (YY - sy) % N
    idx = np.zeros((N, N), int)
    for k, (x0, y0, x1, y1) in enumerate(plates):
        idx[(X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)] = k
    seam = (np.roll(idx, 1, 0) != idx) | (np.roll(idx, 1, 1) != idx)
    near = seam | np.roll(seam, 1, 0) | np.roll(seam, -1, 0) | np.roll(seam, 1, 1) | np.roll(seam, -1, 1)
    h = 1.0 * idx % 2 + 2.0 * (fbm(30, base=4) - 0.5) + 0.4 * fbm(31, base=16)
    h = np.where(near, h + 2.4 + np.sin((XX + YY) * 1.4), h)
    tones = np.array([1.0, 0.92, 1.06, 0.96, 1.02])
    alb = np.array([128, 130, 128]) * tones[idx][..., None] * (0.85 + 0.25 * fbm(32, base=8))[..., None]
    rust = np.clip(fbm(33, base=4) * 1.5 - 0.85, 0, 1)
    alb = mix(alb, np.array([128, 74, 40]), rust * 0.8)
    alb = np.where(near[..., None], np.array([84, 78, 72]), alb)
    for k, (x0, y0, x1, y1) in enumerate(plates):
        for x in np.arange(x0 + 8, x1 - 4, 16):
            for y in (y0 + 6, y1 - 6):
                dh, m = dome((x + sx) % N, (y + sy) % N, 2.8, 2.4)
                h = np.where(m, h + dh, h)
                alb = np.where(m[..., None], np.array([150, 150, 148]), alb)
    return to_image(RR(h, alb, metal=(1 - rust) * 0.85, spec=0.35, gloss=22))

def r5():
    """Ciężki pancerz: gładka szaro-beżowa płyta malowana, gruby pas u góry z wycięciami, właz z uchwytem
    w środku, rzędy nitów, rdzawy pas u dołu."""
    h = 0.6 * fbm(40, base=6)
    paint = np.array([136, 130, 120]) * (0.9 + 0.14 * fbm(41, base=4))[..., None]
    alb = paint.copy()
    # górny pas z wycięciami
    band = (YY > 6) & (YY < 24)
    teeth = band & ((XX % 32) > 10) & ((XX % 32) < 22) & (YY < 13)
    h = np.where(band & ~teeth, h + 4, h)
    alb = np.where(band[..., None], alb * 0.92, alb)
    alb = np.where(teeth[..., None], np.array([40, 38, 36]), alb)
    # środkowy pas poziomy
    mid = np.abs(YY - 64) < 3
    h = np.where(mid, h - 1.5, h)
    alb = np.where(mid[..., None], alb * 0.6, alb)
    # właz
    hx, hy = np.abs(XX - 64), np.abs(YY - 72)
    hatch_e = np.minimum(18 - hx, 12 - hy)
    hatch = hatch_e > 0
    h = np.where(hatch, h + 1.5 * np.clip(hatch_e, 0, 2), h)
    handle = (np.abs(YY - 72) < 2.5) & (np.abs(XX - 64) < 8)
    h = np.where(handle, h + 4, h)
    alb = np.where(handle[..., None], np.array([60, 58, 54]), alb)
    # dolny pas rdzawy
    low = YY > 100
    rust = np.clip(fbm(42, base=4) * 1.3 - 0.35, 0, 1) * low
    alb = mix(alb, np.array([130, 70, 38]), rust * 0.9)
    alb = np.where((np.abs(YY - 100) < 1.2)[..., None], alb * 0.5, alb)
    # zacieki i zabrudzenia
    dirt = fbm(43, base=2, sx=6, sy=1)
    alb *= (0.88 + 0.18 * dirt)[..., None]
    # nity
    for y in (30, 94, 110, 122):
        for x in range(8, N, 16):
            dh, m = dome(x, y, 2.6, 2.2)
            h = np.where(m, h + dh, h)
            alb = np.where(m[..., None], alb * 1.15, alb)
    return to_image(RR(h, alb, metal=0.35, spec=0.25, gloss=20))


TEXTURES = {'p1': r1, 'p2': r2, 'p3': r3, 'p4': r4, 'p5': r5}

