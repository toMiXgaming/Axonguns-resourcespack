#!/usr/bin/env python3
"""Tekstury drzwi bazowych P2–P5 (dwie połówki po 32×32) dla gen_bloki_bazowe.py.

Ta sama metoda co tekstury_bloki_bazowe.py (mapa wysokości oświetlona jak w programie 3D, potem zmniejszenie
filtrem Lanczosa), ale drzwi są jednym obrazem 128×256: górna połowa to `top`, dolna `bottom`. Drzwi nie
kafelkują się, więc mają ramę dookoła.

P2 drzwi z desek okute żelazem, P3 drzwi z zardzewiałej blachy w stalowej ramie, P4 stalowe drzwi spawane
z okienkiem z kratą, P5 drzwi pancerne z grubymi płytami, ryglami i pasem ostrzegawczym.
"""
import numpy as np
from PIL import Image

from tekstury_bloki_bazowe import LIGHT, HALF, mix, OUT

W, H = 128, 256
YY, XX = np.mgrid[0:H, 0:W].astype(float) + 0.5


def vnoise(seed, cx, cy):
    rnd = np.random.default_rng(seed)
    grid = rnd.random((cy, cx))

    def axis(cells, size):
        t = np.arange(size) * cells / size
        i0 = np.floor(t).astype(int)
        f = t - i0
        return i0, (i0 + 1) % cells, f * f * (3 - 2 * f)

    y0, y1, fy = axis(cy, H)
    x0, x1, fx = axis(cx, W)
    a, b = grid[np.ix_(y0, x0)], grid[np.ix_(y0, x1)]
    c, d = grid[np.ix_(y1, x0)], grid[np.ix_(y1, x1)]
    fx, fy = fx[None, :], fy[:, None]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(seed, base=4, octaves=4, sx=1, sy=2):
    out = np.zeros((H, W))
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        cells = base * 2 ** o
        out += amp * vnoise(seed + o, max(1, cells * sx), max(1, cells * sy))
        tot += amp
        amp *= 0.5
    return out / tot


def blur(a, sigma):
    fy = np.fft.fftfreq(H)[:, None]
    fx = np.fft.fftfreq(W)[None, :]
    g = np.exp(-2 * (np.pi * sigma) ** 2 * (fx ** 2 + fy ** 2))
    return np.real(np.fft.ifft2(np.fft.fft2(a) * g))


def render(h, alb, metal=0.0, gloss=22.0, spec=0.2, ao_k=0.09):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2
    n = np.stack([-gx, -gy, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    diff = np.clip(n @ LIGHT, 0, 1)
    ao = np.clip(1 - ao_k * np.clip(blur(h, 5) - h, 0, None), 0.35, 1)
    ao *= np.clip(1 - 0.5 * ao_k * np.clip(blur(h, 2) - h, 0, None), 0.5, 1)
    sp = np.clip(n @ HALF, 0, 1) ** gloss
    metal = np.broadcast_to(np.asarray(metal, float), h.shape)
    col = alb * (0.30 + 0.85 * diff)[..., None] * ao[..., None]
    col += (255 * spec * sp * metal * ao)[..., None] * np.array([1.0, 1.0, 1.02])
    return col


def dome(px, py, r, hgt):
    d = np.hypot(XX - px, YY - py)
    return hgt * np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1)), d < r


def rivets(h, alb, pts, r=3.0, hh=2.4, col=None, k=1.15):
    for x, y in pts:
        dh, m = dome(x, y, r, hh)
        h = np.where(m, h + dh, h)
        alb = np.where(m[..., None], np.array(col) if col is not None else alb * k, alb)
    return h, alb


def frame_dist():
    """Odległość od brzegu drzwi."""
    return np.minimum(np.minimum(XX, W - XX), np.minimum(YY, H - YY))


def halves(img):
    """Render 128×256 → (top, bottom) po 32×32."""
    big = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGB')
    small = big.resize((OUT, 2 * OUT), Image.LANCZOS).convert('RGBA')
    return small.crop((0, 0, OUT, OUT)), small.crop((0, OUT, OUT, 2 * OUT))


# ------------------------------------------------------------------ P2 deski okute żelazem

def d2():
    """Pionowe deski różnej szerokości, trzy poziome okucia z nitami, zawiasy po lewej, uchwyt-pierścień."""
    edges = [0, 30, 58, 92, 128]
    idx = np.digitize(XX, edges[1:-1])
    grain = fbm(60, base=3, sx=1, sy=10)
    h = 1.2 * grain + 0.6 * fbm(61, base=8)
    tones = np.array([1.0, 0.9, 1.06, 0.94])
    alb = np.array([120, 86, 54]) * tones[idx][..., None] * (0.72 + 0.45 * grain)[..., None]
    gap = np.zeros_like(XX, bool)
    for e in edges[1:-1]:
        gap |= np.abs(XX - e) < 1.3
    h = np.where(gap, h - 3, h)
    alb = np.where(gap[..., None], alb * 0.35, alb)
    # okucia
    metal = np.zeros_like(h)
    for y0 in (22, 128, 232):
        band = np.abs(YY - y0) < 7
        h = np.where(band, h + 3 + 0.4 * fbm(62, base=16), h)
        rust = np.clip(fbm(63, base=6) * 1.6 - 0.7, 0, 1)
        iron = mix(np.array([70, 70, 72]), np.array([120, 66, 36]), rust)
        alb = np.where(band[..., None], iron, alb)
        metal = np.where(band, 0.6, metal)
        h, alb = rivets(h, alb, [(x, y0) for x in range(12, W, 22)], 2.6, 2.0, (150, 148, 146))
    # zawiasy (lewa strona)
    for y0 in (40, 216):
        hinge = (XX < 26) & (np.abs(YY - y0) < 5)
        h = np.where(hinge, h + 3.5, h)
        alb = np.where(hinge[..., None], np.array([60, 58, 58]), alb)
        metal = np.where(hinge, 0.7, metal)
    # pierścień
    d = np.hypot(XX - 104, YY - 140)
    ring = np.abs(d - 7) < 1.8
    h = np.where(ring, h + 3, h)
    alb = np.where(ring[..., None], np.array([60, 58, 56]), alb)
    fd = frame_dist()
    alb = np.where((fd < 2)[..., None], alb * 0.5, alb)
    return halves(render(h, alb, metal=metal, spec=0.25))


# ------------------------------------------------------------------ P3 blacha falista w stalowej ramie

def d3():
    """Stalowa rama z kątownika, w środku pionowa blacha falista z rdzą, poprzeczka na środku, uchwyt."""
    fd = frame_dist()
    inner = fd > 10
    wave = np.sin(XX * 2 * np.pi / 12)
    rust = np.clip(fbm(70, base=3) * 1.4 - 0.55 + 0.4 * (YY / H), 0, 1)
    streak = fbm(71, base=2, sx=8, sy=1)
    rust = np.clip(rust + 0.4 * (streak - 0.4), 0, 1)
    grey = np.array([146, 146, 142]) * (0.85 + 0.25 * fbm(72, base=8))[..., None]
    rust_col = mix(np.array([150, 74, 34]), np.array([96, 52, 30]), fbm(73, base=8))
    sheet = mix(grey, rust_col, rust)
    h = np.where(inner, 2.2 * wave + 0.8 * fbm(74, base=6), 5 + 0.4 * fbm(75, base=16))
    steel = np.array([92, 94, 96]) * (0.85 + 0.25 * fbm(76, base=8))[..., None]
    steel = mix(steel, np.array([120, 70, 40]), np.clip(fbm(77, base=6) * 1.5 - 0.9, 0, 1))
    alb = np.where(inner[..., None], sheet, steel)
    metal = np.where(inner, (1 - rust) * 0.8, 0.7)
    # poprzeczka i przekątna
    bar = np.abs(YY - 128) < 6
    diag = (np.abs((YY - 10) - (XX - 10) * (236 / 108)) < 9) & inner
    for m in (bar, diag):
        h = np.where(m & (fd > 0), 5 + 0.4 * fbm(78, base=16), h)
        alb = np.where(m[..., None], steel, alb)
        metal = np.where(m, 0.7, metal)
    edge = (np.abs(fd - 10) < 1.2) | (np.abs(np.abs(YY - 128) - 6) < 1) & inner
    alb = np.where(edge[..., None], alb * 0.5, alb)
    pts = [(5, y) for y in range(12, H, 30)] + [(W - 5, y) for y in range(12, H, 30)] + [(x, 128) for x in range(18, W, 22)]
    h, alb = rivets(h, alb, pts, 2.4, 2.0, (150, 150, 148))
    # uchwyt
    handle = (np.abs(XX - 106) < 2.5) & (np.abs(YY - 146) < 12)
    h = np.where(handle, h + 5, h)
    alb = np.where(handle[..., None], np.array([54, 52, 50]), alb)
    alb = np.where((fd < 1.5)[..., None], alb * 0.5, alb)
    return halves(render(h, alb, metal=metal, spec=0.3))


# ------------------------------------------------------------------ P4 spawana stal z okienkiem

def d4():
    """Dwie płyty stalowe ze spawem, gruba rama z nitami, okienko z kratą u góry, zamek i klamka."""
    fd = frame_dist()
    h = 0.8 * (fbm(80, base=4) - 0.5) + 0.3 * fbm(81, base=16)
    plate = (YY > 120).astype(float)
    h += plate * 0.8
    alb = np.array([126, 128, 126]) * (0.86 + 0.22 * fbm(82, base=8))[..., None]
    alb = alb * np.where(YY > 120, 0.95, 1.03)[..., None]
    rust = np.clip(fbm(83, base=4) * 1.5 - 0.9, 0, 1)
    alb = mix(alb, np.array([128, 74, 40]), rust * 0.8)
    # rama
    fr = fd < 12
    h = np.where(fr, h + 3, h)
    alb = np.where(fr[..., None], alb * 0.88, alb)
    weld = (np.abs(fd - 12) < 1.6) | (np.abs(YY - 120) < 1.6)
    h = np.where(weld, h + 1.5 + np.sin((XX + YY) * 1.5), h)
    alb = np.where(weld[..., None], np.array([86, 80, 74]), alb)
    # okienko z kratą
    win = (np.abs(XX - 64) < 26) & (np.abs(YY - 56) < 20)
    h = np.where(win, h - 5, h)
    alb = np.where(win[..., None], np.array([22, 24, 26]), alb)
    bars = win & ((np.abs(XX - 48) < 2) | (np.abs(XX - 64) < 2) | (np.abs(XX - 80) < 2))
    h = np.where(bars, h + 6, h)
    alb = np.where(bars[..., None], np.array([96, 98, 100]), alb)
    wf = (np.abs(XX - 64) < 30) & (np.abs(YY - 56) < 24) & ~win
    h = np.where(wf, h + 1.5, h)
    pts = [(6, y) for y in range(14, H, 24)] + [(W - 6, y) for y in range(14, H, 24)]
    pts += [(x, 6) for x in range(18, W - 10, 22)] + [(x, H - 6) for x in range(18, W - 10, 22)]
    h, alb = rivets(h, alb, pts, 2.8, 2.4, (156, 158, 156))
    # zamek i klamka
    lock = (np.abs(XX - 104) < 7) & (np.abs(YY - 146) < 12)
    h = np.where(lock, h + 2.5, h)
    alb = np.where(lock[..., None], np.array([70, 72, 74]), alb)
    lever = (np.abs(YY - 140) < 2.2) & (XX > 88) & (XX < 108)
    h = np.where(lever, h + 5, h)
    alb = np.where(lever[..., None], np.array([46, 46, 48]), alb)
    alb = np.where((fd < 1.5)[..., None], alb * 0.5, alb)
    return halves(render(h, alb, metal=(1 - rust) * 0.85, spec=0.35))


# ------------------------------------------------------------------ P5 drzwi pancerne

def d5():
    """Gruba malowana płyta pancerna z fazowaną ramą, trzy nakładki, rygle po prawej, pas ostrzegawczy u dołu,
    wizjer i duże śruby."""
    fd = frame_dist()
    h = 0.5 * fbm(90, base=6)
    paint = np.array([136, 130, 120]) * (0.9 + 0.14 * fbm(91, base=4))[..., None]
    alb = paint.copy()
    # fazowana rama
    fr = fd < 14
    h = np.where(fr, h + 2 + 0.3 * np.clip(fd, 0, 14), h)
    alb = np.where(fr[..., None], alb * 0.86, alb)
    # nakładki
    metal = np.full_like(h, 0.3)
    for y0, y1 in ((22, 96), (104, 178), (186, 214)):
        e = np.minimum(np.minimum(XX - 22, W - 22 - XX), np.minimum(YY - y0, y1 - YY))
        m = e > 0
        h = np.where(m, h + 1.6 * np.clip(e, 0, 3), h)
        alb = np.where((m & (e < 1.2))[..., None], alb * 0.6, alb)
    # wizjer
    slot = (np.abs(XX - 64) < 18) & (np.abs(YY - 44) < 3)
    h = np.where(slot, h - 4, h)
    alb = np.where(slot[..., None], np.array([18, 18, 20]), alb)
    # rygle po prawej
    for y0 in (60, 140):
        bolt = (XX > W - 30) & (XX < W - 4) & (np.abs(YY - y0) < 5)
        h = np.where(bolt, h + 5, h)
        alb = np.where(bolt[..., None], np.array([150, 152, 154]), alb)
        metal = np.where(bolt, 0.9, metal)
    # pas ostrzegawczy
    tab = (YY > 222) & (YY < 242) & (fd > 14)
    stripes = (((XX + YY) // 10) % 2 == 0)
    alb = np.where((tab & stripes)[..., None], np.array([206, 166, 44]), alb)
    alb = np.where((tab & ~stripes)[..., None], np.array([34, 34, 30]), alb)
    # zużycie: odpryski i rdza na dole
    chip = (fbm(92, base=16) > 0.64) & fr
    alb = np.where(chip[..., None], np.array([150, 152, 150]), alb)
    metal = np.where(chip, 0.9, metal)
    rust = np.clip(fbm(93, base=4) * 1.3 - 0.4, 0, 1) * (YY > 200)
    alb = mix(alb, np.array([130, 70, 38]), rust * 0.7)
    alb *= (0.88 + 0.18 * fbm(94, base=2, sx=6, sy=1))[..., None]
    pts = [(7, y) for y in range(16, H, 28)] + [(W - 7, y) for y in range(16, H, 28)]
    pts += [(30, y) for y in (30, 88, 112, 170)] + [(W - 30, y) for y in (30, 88, 112, 170)]
    h, alb = rivets(h, alb, pts, 3.4, 2.8, (160, 162, 158))
    alb = np.where((fd < 1.5)[..., None], alb * 0.45, alb)
    return halves(render(h, alb, metal=metal, spec=0.3))


DOORS = {'p2': d2, 'p3': d3, 'p4': d4, 'p5': d5}


def icon(top, bottom):
    """Ikona przedmiotu 32×32: drzwi zwężone do 16 px w środku."""
    img = Image.new('RGBA', (OUT, OUT), (0, 0, 0, 0))
    door = Image.new('RGBA', (OUT, 2 * OUT))
    door.paste(top, (0, 0))
    door.paste(bottom, (0, OUT))
    door = door.resize((OUT // 2, OUT), Image.LANCZOS)
    img.paste(door, (OUT // 4, 0))
    return img


if __name__ == '__main__':
    import sys
    out = Image.new('RGBA', (len(DOORS) * (OUT + 8) * 4, 2 * OUT * 4), (40, 40, 40, 255))
    for i, fn in enumerate(DOORS.values()):
        t, b = fn()
        door = Image.new('RGBA', (OUT, 2 * OUT))
        door.paste(t, (0, 0))
        door.paste(b, (0, OUT))
        out.paste(door.resize((OUT * 4, 2 * OUT * 4), Image.NEAREST), (i * (OUT + 8) * 4, 0))
    out.save(sys.argv[1] if len(sys.argv) > 1 else '/tmp/drzwi.png')
