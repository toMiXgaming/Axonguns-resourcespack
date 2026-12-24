#!/usr/bin/env python3
"""Reaktor działki (AxonPlot): modele bloku rdzenia w kilku skinach i tekstury ich stanów.

Plugin stawia na rdzeniu (crying obsidian) niewidzialny ItemDisplay z przedmiotem
crying_obsidian i custom_model_data jak niżej; ta paczka podmienia jego model na reaktor.
Bez paczki gracz widzi zwykły blok crying obsidian, więc nic się nie psuje.

Numer modelu: 7100 + 20 * numer skina + stan (1 zasilony, 2 mało paliwa, 3 wygaszony, 4 atak).
Kryształ nad reaktorem ma numer o 10 większy (wygaszony reaktor nie ma kryształu).

  skin 0 standard    7101..7104, kryształ 7111..7114
  skin 1 kwantowy    7121..7124, kryształ 7131..7134
  skin 2 pustka      7141..7144, kryształ 7151..7154
  skin 3 piekielny   7161..7164, kryształ 7171..7174
  skin 4 krolewski   7181..7184, kryształ 7191..7194
  skin 5 miedziany   7201..7204, kryształ 7211..7214
  skin 6 lodowy      7221..7224, kryształ 7231..7234
  skin 7 sloneczny   7241..7244, kryształ 7251..7254, aureola 7246..7249   (Elita)
  skin 8 pryzmatyczny 7261..7264, kryształ 7271..7274, aureola 7266..7269  (Elita)
  skin 9 plazmowy    7281..7284, kryształ 7291..7294, aureola 7286..7289   (Elita)

Skiny Elity mają aureolę: trzeci byt nad reaktorem (numer stanu + 5), plugin kręci nią w drugą
stronę niż kryształem. Wygaszony reaktor nie ma ani kryształu, ani aureoli.

Stany są takie same we wszystkich skinach, żeby gracz od razu je rozpoznał: zasilony świeci
kolorem skina, mało paliwa przygasa i mruga na żółto, atak pulsuje na czerwono, wygaszony jest ciemny.

Wynik: build/reactor/ (modele, tekstury, items/crying_obsidian.json).
"""
import json, math, os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'build', 'reactor')
T = 32          # tekstury 32x32 (2 teksele na piksel modelu)
FRAMES = 16     # klatki animowanych tekstur

STATE_IDS = {'active': 1, 'low': 2, 'off': 3, 'raid': 4}
LOW = (255, 186, 20)
RAID = (255, 36, 26)
DEAD = (70, 60, 60)
BLACK = (20, 20, 22)


def clamp(c):
    return tuple(max(0, min(255, int(round(v)))) for v in c)


def mix(a, b, k):
    return clamp([a[i] * (1 - k) + b[i] * k for i in range(3)])


def noise(x, y, seed=0):
    h = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    h = (h ^ (h >> 13)) * 1274126177 & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFF) / 255.0


# ----------------------------------------------------------------------
#  Skiny
# ----------------------------------------------------------------------

class Skin:
    def __init__(self, index, name, accent, metal, light, dark, core, trim, pillar, elements, deco=None):
        self.index, self.name, self.accent = index, name, accent
        self.metal, self.light, self.dark = metal, light, dark
        self.core, self.trim, self.pillar, self.elements = core, trim, pillar, elements
        self.deco = deco or light

    def states(self):
        # nazwa: (kolor energii, jasność, szybkość animacji, migotanie)
        return {
            'active': (self.accent, 1.0, 1.0, 0.0),
            'low': (LOW, 0.5, 0.5, 0.45),
            'off': (DEAD, 0.0, 0.0, 0.0),
            'raid': (RAID, 1.0, 2.0, 0.0),
        }

    def cmd(self, state, crystal=False):
        return 7100 + 20 * self.index + STATE_IDS[state] + (10 if crystal else 0)


def metal_tex(s, seed, rivets=True, sheen=True):
    """Płyta w barwach skina z ukośnym połyskiem, fazą przy krawędziach i nitami w rogach."""
    im = Image.new('RGBA', (T, T))
    px = im.load()
    for y in range(T):
        for x in range(T):
            c = mix(s.metal, s.light, 0.12 + 0.18 * noise(x, y, seed) + (0.15 * ((x + y) % 16 < 3) if sheen else 0))
            if x in (0, T - 1) or y in (0, T - 1):
                c = s.dark
            elif x == 1 or y == 1:
                c = mix(c, s.light, 0.6)
            elif x == T - 2 or y == T - 2:
                c = mix(c, s.dark, 0.5)
            px[x, y] = c + (255,)
    if rivets:
        for rx, ry in ((4, 4), (T - 5, 4), (4, T - 5), (T - 5, T - 5)):
            px[rx, ry] = s.light + (255,)
            px[rx + 1, ry + 1] = s.dark + (255,)
            px[rx + 1, ry] = mix(s.light, s.metal, 0.5) + (255,)
    return im


# Boki podstawy pokazują dół tekstury (auto UV: v = 16 - y), więc wzór rysujemy od dołu.

def trim_hazard(s):
    im = metal_tex(s, 3, rivets=False)
    px = im.load()
    for y in range(T):
        for x in range(T):
            if 26 <= y <= 30:
                px[x, y] = ((216, 127, 51) if ((x + y) // 3) % 2 == 0 else BLACK) + (255,)
            elif y in (25, 31):
                px[x, y] = s.dark + (255,)
    return im


def trim_seam(s):
    """Gładki biały panel z cienką szarą fugą i diodami."""
    im = metal_tex(s, 3, rivets=False, sheen=False)
    px = im.load()
    for x in range(T):
        px[x, 27] = s.dark + (255,)
        px[x, 28] = mix(s.dark, s.metal, 0.5) + (255,)
    for x in range(3, T, 8):
        px[x, 30] = (90, 100, 115, 255)
        px[x + 1, 30] = (90, 100, 115, 255)
    return im


def trim_endstone(s):
    """Ciemny obsydian, u dołu jasna skorupa kamienia Endu z kraterkami."""
    im = metal_tex(s, 3, rivets=False, sheen=False)
    px = im.load()
    for y in range(T):
        for x in range(T):
            edge = 25 + int(2 * noise(x, 0, 9))
            if y >= edge:
                c = mix((219, 222, 158), (190, 190, 130), noise(x, y, 4))
                if noise(x, y, 6) > 0.85:
                    c = (170, 165, 110)
                px[x, y] = c + (255,)
            elif y == edge - 1:
                px[x, y] = mix(s.dark, (120, 80, 160), 0.4) + (255,)
    return im


def trim_gold_band(s):
    """Czarny kamień z pasem złota."""
    im = metal_tex(s, 3, rivets=False, sheen=False)
    px = im.load()
    for y in range(T):
        for x in range(T):
            n = noise(x, y, 13)
            c = mix(s.metal, s.dark, 0.5 * n)
            if 27 <= y <= 29:
                c = mix((230, 180, 40), (255, 230, 110), 0.5 if (x + y) % 6 == 0 else 0.1 * n)
            elif y in (26, 30):
                c = (120, 85, 20)
            px[x, y] = c + (255,)
    return im


def trim_engraved(s):
    """Złoto z grawerem w romby."""
    im = metal_tex(s, 3, rivets=False)
    px = im.load()
    for y in range(22, T):
        for x in range(T):
            if (x + y) % 6 == 0 or (x - y) % 6 == 0:
                px[x, y] = s.dark + (255,)
    return im


def pillar_groove(s):
    im = metal_tex(s, 5)
    px = im.load()
    for y in range(4, T - 4):
        px[15, y] = s.dark + (255,)
        px[16, y] = mix(s.light, s.metal, 0.3) + (255,)
    return im


def pillar_obsidian(s):
    """Obsydian z fioletowymi błyskami."""
    im = Image.new('RGBA', (T, T))
    px = im.load()
    for y in range(T):
        for x in range(T):
            n = noise(x, y, 21)
            c = mix(s.metal, s.dark, 0.6 * n)
            if n > 0.92:
                c = (150, 90, 220)
            elif n > 0.85:
                c = mix(s.metal, (110, 60, 170), 0.6)
            if x in (0, T - 1):
                c = mix(c, (140, 100, 200), 0.6)
            elif x in (1, T - 2):
                c = mix(c, (90, 60, 140), 0.4)
            px[x, y] = c + (255,)
    return im


def pillar_banded(s):
    """Czarny kamień z trzema złotymi obręczami."""
    im = trim_gold_band(s).copy()
    px = im.load()
    for y in range(T):
        for x in range(T):
            n = noise(x, y, 31)
            c = mix(s.light, s.metal, 0.3 + 0.4 * n)
            if x in (0, T - 1):
                c = s.dark
            if y % 11 in (4, 5):
                c = mix((230, 180, 40), (255, 230, 110), 0.3 * n)
            elif y % 11 in (3, 6):
                c = (120, 85, 20)
            px[x, y] = c + (255,)
    return im


def pillar_fluted(s):
    """Złota kolumna z pionowymi żłobieniami."""
    im = Image.new('RGBA', (T, T))
    px = im.load()
    for y in range(T):
        for x in range(T):
            k = 0.5 + 0.5 * math.cos(x / T * 2 * math.pi * 4)
            c = mix(s.dark, s.light, 0.25 + 0.6 * k)
            if y < 3 or y > T - 4:
                c = mix(s.light, s.metal, 0.3)
            px[x, y] = c + (255,)
    return im


# Okno rdzenia: każda funkcja dostaje (x, y, t, stan) i zwraca kolor teksela.

def core_rods(color, bright, speed, flick, x, y, t):
    glass = mix((18, 20, 26), (30, 34, 44), 0.5 * noise(x, y, 11))
    wave = 0.5 + 0.5 * math.sin((y / T) * 2 * math.pi * 2 + t * 2 * math.pi * speed)
    if x % 8 in (3, 4) and bright > 0:
        k = bright * flick * (0.55 + 0.45 * wave)
        c = mix((40, 50, 40), color, k)
        if x % 8 == 3:
            c = mix(c, (255, 255, 230), 0.25 * k)
    elif x % 8 in (2, 5) and bright > 0:
        c = mix(glass, color, 0.28 * bright * flick * wave)
    elif x % 8 in (3, 4):
        c = (46, 42, 44)
    else:
        c = glass
    if (x - y) % 32 in (0, 1) and x < 14:
        c = mix(c, (200, 210, 230), 0.12)
    return c


def core_grid(color, bright, speed, flick, x, y, t):
    """Jasne szkło z siatką kwantową; po liniach siatki przesuwa się fala energii."""
    glass = mix((26, 34, 48), (40, 52, 70), 0.5 * noise(x, y, 12))
    line = x % 8 == 0 or y % 8 == 0
    node = x % 8 == 0 and y % 8 == 0
    wave = 0.5 + 0.5 * math.sin(((x + y) / T) * 2 * math.pi + t * 2 * math.pi * speed)
    if bright <= 0:
        return (60, 64, 72) if line else glass
    k = bright * flick
    if node:
        return mix(color, (255, 255, 255), 0.6 * k)
    if line:
        return mix((50, 60, 75), color, k * (0.45 + 0.55 * wave))
    # poświata w środku oczek
    d = min(x % 8, 8 - x % 8, y % 8, 8 - y % 8)
    return mix(glass, color, k * 0.18 * wave * (1 if d <= 1 else 0.4))


def core_stars(color, bright, speed, flick, x, y, t):
    """Pustka: czarne niebo z mgławicą, która wiruje, i migoczącymi gwiazdami."""
    cx, cy = x - 15.5, y - 15.5
    r = math.hypot(cx, cy)
    a = math.atan2(cy, cx)
    swirl = 0.5 + 0.5 * math.sin(a * 2 + r * 0.35 - t * 2 * math.pi * speed)
    c = mix((8, 4, 16), (22, 10, 38), noise(x, y, 14))
    if bright > 0:
        c = mix(c, color, bright * flick * (0.25 + 0.6 * swirl) * max(0.0, 1 - r / 24))
    n = noise(x, y, 15)
    if n > 0.93:
        tw = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 2 + n * 40)
        c = mix(c, (255, 255, 255) if bright > 0 else (90, 90, 110), 0.5 + 0.5 * tw)
    return c


def _cracks():
    """Sieć pęknięć: krawędzie komórek Woronoja na kafelku 32x32 (zawija się)."""
    pts = [(noise(i, 0, 40) * T, noise(i, 1, 40) * T) for i in range(16)]
    out = {}
    for y in range(T):
        for x in range(T):
            ds = sorted(min(math.hypot(x - px_ + dx, y - py_ + dy) for dx in (-T, 0, T) for dy in (-T, 0, T))
                        for px_, py_ in pts)
            out[x, y] = ds[1] - ds[0]
    return out


CRACKS = _cracks()


def core_cracks(color, bright, speed, flick, x, y, t):
    """Czarny kamień popękany; w szczelinach płynie ogień w kolorze stanu."""
    n = noise(x, y, 16)
    c = mix((40, 34, 38), (22, 18, 20), 0.6 * n)
    e = CRACKS[x, y]
    if e < 1.1:
        flow = 0.5 + 0.5 * math.sin(y / T * 2 * math.pi * 2 + t * 2 * math.pi * speed + x * 0.2)
        k = bright * flick * (0.6 + 0.4 * flow) * (1 if e < 0.6 else 0.5)
        c = mix((60, 30, 26) if bright <= 0 else (50, 20, 16), color, k)
        if e < 0.4 and bright > 0:
            c = mix(c, (255, 255, 230), 0.3 * k)
    return c


def core_facets(color, bright, speed, flick, x, y, t):
    """Klejnot: złota krata w romby, w każdym rombie szlif z błyskiem przesuwającym się po skosie."""
    u, v = (x + y) % 16, (x - y) % 16
    if u in (0, 15) or v in (0, 15):
        return (200, 150, 40) if (x + y) % 4 else (255, 225, 110)
    shade = 0.45 + 0.35 * (u / 15) + 0.2 * (1 - v / 15)
    gem = mix((30, 18, 34), color, (0.35 + 0.5 * shade) * bright * flick) if bright > 0 else mix((40, 34, 44), (70, 64, 74), shade)
    glint = ((x + y) / 2 - t * 2 * T * speed) % T
    if bright > 0 and glint < 2.5:
        gem = mix(gem, (255, 255, 255), 0.55 * bright)
    return gem


def energy_frames(s, state, core):
    color, bright, speed, flicker = s.states()[state]
    frames = []
    for f in range(FRAMES):
        t = f / FRAMES
        im = Image.new('RGBA', (T, T))
        px = im.load()
        flick = 1.0 - flicker * (0.5 + 0.5 * math.sin(t * 2 * math.pi * 3)) * (f % 5 == 0)
        for y in range(T):
            for x in range(T):
                px[x, y] = core(color, bright, speed, flick, x, y, t) + (255,)
        frames.append(im)
    return frames


def top_frames(s, state):
    """Górna płyta z emiterem: pierścień w kolorze stanu, w środku przesłona."""
    color, bright, speed, _ = s.states()[state]
    base = scrap_tex(s, 7, rivets=False) if s.index == 0 else metal_tex(s, 7)
    frames = []
    cx = cy = (T - 1) / 2
    for f in range(FRAMES):
        t = f / FRAMES
        im = base.copy()
        px = im.load()
        pulse = 0.75 + 0.25 * math.sin(t * 2 * math.pi * max(speed, 0.5))
        for y in range(T):
            for x in range(T):
                d = math.hypot(x - cx, y - cy)
                if d < 4:
                    px[x, y] = mix(s.dark, (10, 10, 12), 0.5) + (255,)
                elif d < 6.2:
                    px[x, y] = (mix((50, 40, 30), color, bright * pulse) if bright else (40, 38, 40)) + (255,)
                elif d < 7.4:
                    px[x, y] = s.dark + (255,)
                elif d < 8.4:
                    px[x, y] = s.light + (255,)
        for i in range(8, 13):
            for (sx, sy) in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                x, y = int(cx + sx * i * 0.72), int(cy + sy * i * 0.72)
                px[x, y] = (mix(s.dark, color, 0.5 * bright * pulse) if bright else s.dark) + (255,)
        frames.append(im)
    return frames


def glow_frames(s, state):
    """Świecące elementy ozdobne (pierścień, kamienie, żyły): czysty kolor stanu, pulsuje."""
    color, bright, speed, flicker = s.states()[state]
    frames = []
    for f in range(FRAMES):
        t = f / FRAMES
        im = Image.new('RGBA', (16, 16))
        px = im.load()
        pulse = 0.8 + 0.2 * math.sin(t * 2 * math.pi * max(speed, 0.5))
        if flicker and f % 5 == 0:
            pulse *= 0.5
        for y in range(16):
            for x in range(16):
                if bright <= 0:
                    c = mix((44, 40, 44), (60, 56, 60), noise(x, y, 3))
                else:
                    band = 0.5 + 0.5 * math.sin((x + y) / 16 * 2 * math.pi - t * 2 * math.pi * speed)
                    c = mix(mix(color, (40, 30, 30), 0.35), mix(color, (255, 255, 240), 0.35), pulse * (0.4 + 0.6 * band))
                px[x, y] = c + (255,)
        frames.append(im)
    return frames


def crystal_frames(s, state):
    color, bright, speed, flicker = s.states()[state]
    frames = []
    S = 16
    for f in range(FRAMES):
        t = f / FRAMES
        im = Image.new('RGBA', (S, S))
        px = im.load()
        pulse = 0.8 + 0.2 * math.sin(t * 2 * math.pi * max(speed, 0.5))
        if flicker and f % 5 == 0:
            pulse *= 0.6
        dark = mix(color, (20, 10, 20), 0.6)
        for y in range(S):
            for x in range(S):
                edge = min(x, y, S - 1 - x, S - 1 - y)
                k = 0.55 + 0.45 * (edge / 7.5)
                c = mix(mix(color, dark, 0.3 * (1 - k)), (255, 252, 235), 0.38 * k * k * pulse)
                if edge == 0:
                    c = mix(color, dark, 0.45)
                if x == y or x == S - 1 - y:
                    c = mix(c, (255, 255, 255), 0.2)
                px[x, y] = c + (255,)
        frames.append(im)
    return frames


# ----------------------------------------------------------------------
#  Bryły
# ----------------------------------------------------------------------

def face_uv(f, t, face):
    """UV jak automatyczne w grze, ale przesunięte do 0..16: elementy wystające poza blok
    (korony, obeliski) dostałyby inaczej UV spoza tekstury i próbkowały sąsiednie w atlasie."""
    x1, y1, z1 = f
    x2, y2, z2 = t
    uv = {
        'north': [16 - x2, 16 - y2, 16 - x1, 16 - y1],
        'south': [x1, 16 - y2, x2, 16 - y1],
        'east': [16 - z2, 16 - y2, 16 - z1, 16 - y1],
        'west': [z1, 16 - y2, z2, 16 - y1],
        'up': [x1, z1, x2, z2],
        'down': [x1, 16 - z2, x2, 16 - z1],
    }[face]
    for i in (0, 1):
        lo, hi = uv[i], uv[i + 2]
        shift = -lo if lo < 0 else 16 - hi if hi > 16 else 0
        uv[i], uv[i + 2] = round(lo + shift, 4), round(hi + shift, 4)
    return uv


def box(name, f, t, tex, which='nsewud', per_face=None):
    names = {'n': 'north', 's': 'south', 'e': 'east', 'w': 'west', 'u': 'up', 'd': 'down'}
    fc = {names[c]: {'texture': tex} for c in which}
    if per_face:
        for k, v in per_face.items():
            fc[k] = {'texture': v}
    for face, d in fc.items():
        d['uv'] = face_uv(f, t, face)
    return {'name': name, 'from': f, 'to': t, 'faces': fc}


def grille(els, ys, tex='#metal'):
    for y in ys:
        els.append(box('krata', [3, y, 0.5], [13, y + 1, 1.25], tex, which='nud'))
        els.append(box('krata', [3, y, 14.75], [13, y + 1, 15.5], tex, which='sud'))
        els.append(box('krata', [0.5, y, 3], [1.25, y + 1, 13], tex, which='wud'))
        els.append(box('krata', [14.75, y, 3], [15.5, y + 1, 13], tex, which='eud'))


def corners(size):
    return [(0, 0), (16 - size, 0), (0, 16 - size), (16 - size, 16 - size)]


# Rdzeń zawsze ma ściany 1.25 px w głąb: przy skali 1.2 to wciąż przed ścianą prawdziwego bloku,
# więc crying obsidian spod spodu nigdzie nie prześwituje.

# --- Standard v2: złomiarski reaktor (ręcznie zespawany z blach, rury, rdza, pas ostrzegawczy)

RUST = ((96, 50, 30), (138, 76, 40), (170, 102, 56))


def scrap_tex(s, seed, rivets=True):
    """Blacha ze złomu: plamy rdzy przy krawędziach, krzywa spoina, nity w nierównych miejscach, zacieki."""
    im = metal_tex(s, seed, rivets=False, sheen=False)
    px = im.load()
    for y in range(T):
        for x in range(T):
            c = px[x, y][:3]
            edge = min(x, y, T - 1 - x, T - 1 - y)
            n = noise(x // 2, y // 2, seed + 5)
            r = n * (1.0 if edge < 3 else 0.6) + 0.15 * noise(x, y, seed + 9)
            if r > 0.9:
                c = RUST[int(noise(x, y, seed + 2) * 2.99)]
            elif r > 0.82:
                c = mix(c, RUST[1], 0.35)
            if noise(x, 0, seed + 3) > 0.94 and y > 8 and noise(x, y // 4, seed + 4) > 0.45:   # zacieki
                c = mix(c, RUST[0], 0.3)
            px[x, y] = c + (255,)
    yy = 10 + int(noise(1, 1, seed) * 10)                    # krzywa spoina w poprzek płyty
    for x in range(2, T - 2):
        y = yy + (1 if noise(x // 3, 7, seed) > 0.6 else 0)
        px[x, y] = mix(s.dark, s.light, 0.3 + 0.4 * (x % 2)) + (255,)
        px[x, y + 1] = s.dark + (255,)
    if rivets:
        for rx, ry in ((3, 3), (T - 5, 4), (4, T - 5), (T - 4, T - 4), (15, 3)):
            px[rx, ry] = s.light + (255,)
            px[rx + 1, ry + 1] = s.dark + (255,)
            px[rx + 1, ry] = mix(s.light, s.metal, 0.5) + (255,)
    return im


def trim_scrap(s):
    """Podstawa: pas ostrzegawczy namalowany ręcznie (nierówne skosy, odpryski), nad nim rdza."""
    im = scrap_tex(s, 3, rivets=False)
    px = im.load()
    for y in range(T):
        for x in range(T):
            if 24 <= y <= 30:
                stripe = ((x + y) // 4) % 2 == 0
                c = (214, 160, 44) if stripe else BLACK
                if noise(x // 2, y // 2, 21) > 0.9:
                    c = mix(s.metal, RUST[1], noise(x, y, 22))
                px[x, y] = c + (255,)
            elif y in (23, 31):
                px[x, y] = s.dark + (255,)
    return im


def pillar_pipe_scrap(s):
    """Słup: gruba rura z obejmami na śruby, przy obejmach rdza."""
    im = scrap_tex(s, 5, rivets=False)
    px = im.load()
    for y in range(T):
        for x in range(T):
            k = abs(x - 15.5) / 15.5
            c = mix(mix(s.light, s.dark, k * k), px[x, y][:3], 0.45)
            px[x, y] = c + (255,)
    for y0 in (5, 18):
        for y in range(y0, y0 + 4):
            for x in range(T):
                c = s.dark if y in (y0, y0 + 3) else mix(s.metal, s.light, 0.4)
                if noise(x, y, 31) > 0.9:
                    c = RUST[1]
                px[x, y] = c + (255,)
        px[26, y0 + 1] = s.light + (255,)
        px[27, y0 + 2] = s.dark + (255,)
    return im


def els_standard():
    els = [
        box('podstawa', [0, 0, 0], [16, 2.5, 16], '#trim', per_face={'up': '#metal', 'down': '#metal'}),
        box('pokrywa', [0, 13.5, 0], [16, 16, 16], '#metal', per_face={'up': '#top'}),
        box('rdzen', [1.25, 2.5, 1.25], [14.75, 13.5, 14.75], '#core', which='nsew'),
        box('lata', [9.5, 16, 1.5], [14.5, 16.3, 5.5], '#metal', which='nsewu'),      # krzywo przyspawana łata
        box('ucho', [2.0, 16, 7.4], [2.6, 17.4, 8.6], '#pillar', which='nsewu'),      # ucho do podnoszenia
        box('ucho', [4.6, 16, 7.4], [5.2, 17.4, 8.6], '#pillar', which='nsewu'),
        box('ucho', [2.0, 17.0, 7.4], [5.2, 17.4, 8.6], '#pillar', which='nsewu'),
    ]
    for x, z in corners(3):
        els.append(box('slup', [x, 2.5, z], [x + 3, 13.5, z + 3], '#pillar', which='nsew'))
    grille(els, (4.75, 8, 11.25))
    # rury po bokach z obejmami
    els.append(box('rura', [5.2, 2.5, -0.6], [6.4, 13.5, 0.6], '#pillar'))
    els.append(box('rura', [15.4, 2.5, 9.6], [16.6, 13.5, 10.8], '#pillar'))
    els.append(box('obejma', [4.9, 6.0, -0.8], [6.7, 6.6, 0.8], '#metal'))
    els.append(box('obejma', [15.2, 9.5, 9.3], [16.8, 10.1, 11.1], '#metal'))
    # manometr na przodzie: tarcza świeci kolorem stanu
    els.append(box('manometr', [9.6, 9.0, -0.5], [12.0, 11.4, 0.5], '#metal'))
    els.append(box('tarcza', [9.9, 9.3, -0.55], [11.7, 11.1, -0.5], '#glow', which='n'))
    return els


def els_kwantowy():
    """Biała, gładka kapsuła: cienkie szyny w rogach, świecący pierścień w pasie, kopułka na górze."""
    els = [
        box('podstawa', [0, 0, 0], [16, 2, 16], '#trim', per_face={'up': '#metal', 'down': '#metal'}),
        box('pokrywa', [0, 14, 0], [16, 16, 16], '#metal', per_face={'up': '#top'}),
        box('rdzen', [1.25, 2, 1.25], [14.75, 14, 14.75], '#core', which='nsew'),
        box('pierscien', [0.5, 7.5, 0.5], [15.5, 8.5, 15.5], '#glow', which='nsewud'),
        box('kopula', [5, 16, 5], [11, 16.75, 11], '#metal', which='nsewu', per_face={'up': '#glow'}),
    ]
    for x, z in corners(2):
        els.append(box('szyna', [x, 2, z], [x + 2, 14, z + 2], '#pillar', which='nsew'))
    for y in (2.5, 13):
        els.append(box('listwa', [0.25, y, 0.25], [15.75, y + 0.5, 15.75], '#metal', which='nsewud'))
    return els


def els_pustka():
    """Obsydianowy ołtarz Endu: kamienna podstawa, cztery obeliski wyrastające ponad pokrywę."""
    els = [
        box('podstawa', [0, 0, 0], [16, 3, 16], '#trim', per_face={'up': '#metal', 'down': '#trim'}),
        box('pokrywa', [0, 13, 0], [16, 15.5, 16], '#metal', per_face={'up': '#top'}),
        box('rdzen', [1.25, 3, 1.25], [14.75, 13, 14.75], '#core', which='nsew'),
    ]
    for x, z in corners(2.5):
        els.append(box('obelisk', [x, 3, z], [x + 2.5, 19, z + 2.5], '#pillar', which='nsewu'))
        els.append(box('szczyt', [x + 0.5, 19, z + 0.5], [x + 2, 21, z + 2], '#pillar', which='nsewu'))
        els.append(box('runa', [x - 0.15, 16.25, z - 0.15], [x + 2.65, 17, z + 2.65], '#glow', which='nsew'))
    return els


def els_piekielny():
    """Piekielny piec z czarnego kamienia: grube słupy ze złotymi obręczami, misa na górze,
    nad którą unosi się kryształ jak płomień."""
    els = [
        box('podstawa', [0, 0, 0], [16, 3, 16], '#trim', per_face={'up': '#metal', 'down': '#metal'}),
        box('pokrywa', [0, 13, 0], [16, 15, 16], '#metal', per_face={'up': '#top'}),
        box('rdzen', [1.25, 3, 1.25], [14.75, 13, 14.75], '#core', which='nsew'),
    ]
    for x, z in corners(3.5):
        els.append(box('slup', [x, 3, z], [x + 3.5, 13, z + 3.5], '#pillar', which='nsew'))
    # misa: niskie ścianki wokół pokrywy
    els += [
        box('misa', [0, 15, 0], [16, 17, 1.5], '#trim', which='nsewu'),
        box('misa', [0, 15, 14.5], [16, 17, 16], '#trim', which='nsewu'),
        box('misa', [0, 15, 1.5], [1.5, 17, 14.5], '#trim', which='ewu'),
        box('misa', [14.5, 15, 1.5], [16, 17, 14.5], '#trim', which='ewu'),
        box('zar', [1.5, 15, 1.5], [14.5, 15.5, 14.5], '#core', which='u'),
    ]
    # żyły na środku każdej ściany
    els += [
        box('zyla', [7.5, 3, 0.75], [8.5, 13, 1.25], '#glow', which='nwe'),
        box('zyla', [7.5, 3, 14.75], [8.5, 13, 15.25], '#glow', which='swe'),
        box('zyla', [0.75, 3, 7.5], [1.25, 13, 8.5], '#glow', which='wns'),
        box('zyla', [14.75, 3, 7.5], [15.25, 13, 8.5], '#glow', which='ens'),
    ]
    return els


def els_krolewski():
    """Złoty relikwiarz: dwustopniowa podstawa, żłobione kolumny, korona z kamieniami na górze."""
    els = [
        box('podstawa', [0, 0, 0], [16, 1.5, 16], '#trim', per_face={'up': '#metal', 'down': '#metal'}),
        box('stopien', [0.75, 1.5, 0.75], [15.25, 3, 15.25], '#trim', per_face={'up': '#metal'}, which='nsewu'),
        box('pokrywa', [0, 13, 0], [16, 15, 16], '#metal', per_face={'up': '#top'}),
        box('rdzen', [1.25, 3, 1.25], [14.75, 13, 14.75], '#core', which='nsew'),
    ]
    for x, z in corners(2.5):
        els.append(box('kolumna', [x, 3, z], [x + 2.5, 12, z + 2.5], '#pillar', which='nsew'))
        els.append(box('kapitel', [x - 0.25 if x == 0 else x, 12, z - 0.25 if z == 0 else z],
                       [x + 2.75 if x == 0 else x + 2.5, 13, z + 2.75 if z == 0 else z + 2.5], '#metal'))
        # zęby korony w rogach z kamieniem
        els.append(box('zab', [x, 15, z], [x + 2.5, 18, z + 2.5], '#metal', which='nsewu'))
        els.append(box('kamien', [x + 0.75, 18, z + 0.75], [x + 1.75, 19, z + 1.75], '#glow'))
    for a, b in (([7, 15, 0], [9, 17, 1]), ([7, 15, 15], [9, 17, 16]), ([0, 15, 7], [1, 17, 9]), ([15, 15, 7], [16, 17, 9])):
        els.append(box('zab', a, b, '#metal', which='nsewu'))
    for a, b in (([7.5, 17, 0.25], [8.5, 17.75, 0.75]), ([7.5, 17, 15.25], [8.5, 17.75, 15.75]),
                 ([0.25, 17, 7.5], [0.75, 17.75, 8.5]), ([15.25, 17, 7.5], [15.75, 17.75, 8.5])):
        els.append(box('kamien', a, b, '#glow'))
    return els


# ---- Miedziany (steampunk) i Lodowy ---------------------------------------

def trim_copper(s):
    """Miedź z zieloną patyną przy dolnej krawędzi i rzędem nitów."""
    im = metal_tex(s, 3, rivets=False)
    px = im.load()
    for y in range(T):
        for x in range(T):
            n = noise(x, y, 17)
            if y >= 28 - int(3 * n):
                px[x, y] = mix((66, 160, 132), (96, 196, 160), n) + (255,)
            elif y == 24 and x % 4 == 1:
                px[x, y] = s.light + (255,)
            elif y == 25 and x % 4 == 2:
                px[x, y] = s.dark + (255,)
    return im


def pillar_pipe(s):
    """Rura: walcowy połysk w pionie, kołnierze co kawałek."""
    im = Image.new('RGBA', (T, T))
    px = im.load()
    for y in range(T):
        for x in range(T):
            k = math.sin((x + 0.5) / T * math.pi)
            c = mix(s.dark, s.light, 0.15 + 0.75 * k * k)
            if y % 16 in (0, 1, 2):
                c = mix(c, s.light, 0.35) if y % 16 == 0 else mix(c, s.dark, 0.25)
            if noise(x, y, 19) > 0.94:
                c = (78, 176, 146)
            px[x, y] = c + (255,)
    return im


def core_coils(color, bright, speed, flick, x, y, t):
    """Cewki z miedzianego drutu; w szczelinach między zwojami przeskakują iskry."""
    band = y % 6
    if band in (0, 1, 2):
        k = math.sin((band + 0.5) / 3 * math.pi)
        c = mix((110, 56, 32), (236, 160, 104), 0.2 + 0.7 * k)
        if (x + y // 6 * 3) % 8 == 0:
            c = mix(c, (80, 40, 24), 0.4)
        return c
    c = mix((14, 16, 14), (26, 28, 24), noise(x, y, 18))
    if bright <= 0:
        return c
    # łuk elektryczny: zygzak, który przesuwa się w poprzek
    row = y // 6
    arc = int((math.sin(x * 0.9 + t * 2 * math.pi * speed * 2 + row * 1.7) + 1) * 1.5) + 3
    glow = 0.25 + 0.15 * math.sin(t * 2 * math.pi * speed + row)
    if band == arc:
        return mix(color, (255, 255, 240), 0.35 * bright * flick)
    return mix(c, color, glow * bright * flick)


def els_miedziany():
    """Parowy generator z miedzi: rury w rogach, obręcze, dwa kominy na górze."""
    els = [
        box('podstawa', [0, 0, 0], [16, 2.5, 16], '#trim', per_face={'up': '#metal', 'down': '#metal'}),
        box('pokrywa', [0, 13.5, 0], [16, 16, 16], '#metal', per_face={'up': '#top'}),
        box('rdzen', [1.25, 2.5, 1.25], [14.75, 13.5, 14.75], '#core', which='nsew'),
    ]
    for x, z in corners(2.5):
        els.append(box('rura', [x, 2.5, z], [x + 2.5, 13.5, z + 2.5], '#pillar', which='nsew'))
    for y in (5, 10.75):
        els.append(box('obrecz', [2.5, y, 0.25], [13.5, y + 1.25, 1.25], '#pillar', which='nud'))
        els.append(box('obrecz', [2.5, y, 14.75], [13.5, y + 1.25, 15.75], '#pillar', which='sud'))
        els.append(box('obrecz', [0.25, y, 2.5], [1.25, y + 1.25, 13.5], '#pillar', which='wud'))
        els.append(box('obrecz', [14.75, y, 2.5], [15.75, y + 1.25, 13.5], '#pillar', which='eud'))
    for (x, z, h) in ((2, 2, 4.5), (11.5, 11.5, 3.5)):
        els.append(box('komin', [x, 16, z], [x + 2.5, 16 + h, z + 2.5], '#pillar', which='nsew'))
        els.append(box('kolnierz', [x - 0.25, 16 + h, z - 0.25], [x + 2.75, 16.75 + h, z + 2.75], '#metal', which='nsewd'))
        els.append(box('zar', [x, 16.5 + h, z], [x + 2.5, 16.75 + h, z + 2.5], '#glow', which='u'))
    return els


def trim_snow(s):
    """Ubity lód z bąbelkami powietrza, u dołu szron."""
    im = Image.new('RGBA', (T, T))
    px = im.load()
    for y in range(T):
        for x in range(T):
            n = noise(x, y, 23)
            c = mix(s.metal, s.light, 0.2 + 0.35 * n + 0.15 * ((x - y) % 12 < 2))
            if y >= 28:
                c = mix((236, 246, 255), (205, 225, 245), n)
            elif n > 0.95:
                c = (240, 250, 255)
            px[x, y] = c + (255,)
    return im


def pillar_ice(s):
    """Niebieski lód: pionowe smugi i jasne krawędzie."""
    im = Image.new('RGBA', (T, T))
    px = im.load()
    for y in range(T):
        for x in range(T):
            n = noise(x // 2, y // 5, 29)
            c = mix(s.dark, s.metal, 0.35 + 0.5 * n)
            if x in (0, 1, T - 1):
                c = mix(c, (240, 250, 255), 0.55)
            px[x, y] = c + (255,)
    return im


def core_frost(color, bright, speed, flick, x, y, t):
    """Głęboki lód ze śnieżynką; po jej ramionach biegnie światło od środka na zewnątrz."""
    cx, cy = x - 15.5, y - 15.5
    r = math.hypot(cx, cy)
    a = math.atan2(cy, cx)
    c = mix((10, 22, 48), (22, 44, 82), 0.5 * noise(x, y, 24) + 0.3 * (1 - min(1, r / 22)))
    # sześć ramion i odgałęzienia
    arm = abs(((a / (math.pi / 3)) % 1) - 0.5) * 2   # 1 na ramieniu, 0 pomiędzy
    on_arm = arm > 1 - 1.2 / max(r, 1.2) and r < 15
    branch = r > 5 and r < 13 and abs(((a / (math.pi / 3)) % 1) - 0.5) * 2 > 1 - (2.6 / max(r, 1)) and int(r) % 4 == 1
    if bright <= 0:
        return mix(c, (70, 90, 120), 0.6) if on_arm or branch else c
    if on_arm or branch:
        pulse = 0.5 + 0.5 * math.sin(r * 0.6 - t * 2 * math.pi * speed)
        return mix(mix(c, color, 0.55), (255, 255, 255), 0.45 * pulse * bright * flick) if bright else c
    return mix(c, color, 0.12 * bright * flick * max(0.0, 1 - r / 18))


def els_lodowy():
    """Lodowy rdzeń: sople pod pokrywą i cztery przechylone kryształy lodu na górze."""
    els = [
        box('podstawa', [0, 0, 0], [16, 2.5, 16], '#trim', per_face={'up': '#metal', 'down': '#trim'}),
        box('pokrywa', [0, 13.5, 0], [16, 16, 16], '#metal', per_face={'up': '#top'}),
        box('rdzen', [1.25, 2.5, 1.25], [14.75, 13.5, 14.75], '#core', which='nsew'),
    ]
    for x, z in corners(2):
        els.append(box('slup', [x, 2.5, z], [x + 2, 13.5, z + 2], '#pillar', which='nsew'))
    # sople pod pokrywą, różnej długości
    for i, (x, l) in enumerate(((3, 2.5), (5.5, 1.5), (8, 3), (10.5, 1.75), (12.5, 2.25))):
        els.append(box('sopel', [x, 13.5 - l, 0.25], [x + 1, 13.5, 1.25], '#pillar', which='nsewd'))
        els.append(box('sopel', [15 - x, 13.5 - l, 14.75], [16 - x, 13.5, 15.75], '#pillar', which='nsewd'))
        els.append(box('sopel', [0.25, 13.5 - l, 15 - x], [1.25, 13.5, 16 - x], '#pillar', which='nsewd'))
        els.append(box('sopel', [14.75, 13.5 - l, x], [15.75, 13.5, x + 1], '#pillar', which='nsewd'))
    # kryształy przechylone na zewnątrz (każdy w swoją stronę)
    for (x, z, axis, angle) in ((1.5, 7, 'z', 22.5), (12.5, 7, 'z', -22.5), (7, 1.5, 'x', -22.5), (7, 12.5, 'x', 22.5)):
        rot = {'origin': [x + 1, 16, z + 1], 'axis': axis, 'angle': angle}
        shard = box('krysztal_lodu', [x, 15, z], [x + 2, 19.5, z + 2], '#pillar', which='nsew')
        tip = box('czubek', [x + 0.5, 19.5, z + 0.5], [x + 1.5, 21, z + 1.5], '#glow', which='nsewu')
        shard['rotation'] = rot
        tip['rotation'] = dict(rot)
        els += [shard, tip]
    return els


# ---- Elita: Słoneczny, Pryzmatyczny, Plazmowy --------------------------------
# Skiny dla rangi Elita (AxonPlot, axonitems.elita). Mają więcej tekstur (#deco: druga
# materia obudowy) i trzeci byt nad reaktorem: aureolę (numer modelu stanu + 5), która
# kręci się w przeciwną stronę niż kryształ. Kryształ i aureola są w kolorze stanu.

def hsv(h, s, v):
    import colorsys
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, s, v)
    return (r * 255, g * 255, b * 255)


def deco_gold(s):
    """Polerowane złoto z białą emalią w paski."""
    im = Image.new('RGBA', (T, T))
    px = im.load()
    for y in range(T):
        for x in range(T):
            k = 0.5 + 0.5 * math.cos((x + y) / T * 2 * math.pi * 2)
            c = mix((150, 96, 20), (255, 236, 150), 0.25 + 0.6 * k)
            if y % 8 in (3, 4):
                c = mix((255, 250, 235), c, 0.25 * noise(x, y, 51))
            elif y % 8 in (2, 5):
                c = (120, 80, 18)
            px[x, y] = c + (255,)
    return im


def deco_glass(s):
    """Szkło pryzmatu: jasny błękit z ukośnymi refleksami i tęczową krawędzią."""
    im = Image.new('RGBA', (T, T))
    px = im.load()
    for y in range(T):
        for x in range(T):
            c = mix((150, 210, 240), (230, 250, 255), 0.3 * noise(x, y, 52) + 0.4 * ((x - y) % 16 < 3))
            if x in (0, T - 1) or y in (0, T - 1):
                c = clamp(hsv((x + y) / (2 * T), 0.55, 1.0))
            px[x, y] = c + (255,)
    return im


def deco_chrome(s):
    """Chrom toroidu: poziome odbicia nieba i ziemi."""
    im = Image.new('RGBA', (T, T))
    px = im.load()
    for y in range(T):
        k = 0.5 + 0.5 * math.cos(y / T * 2 * math.pi)
        for x in range(T):
            c = mix((54, 50, 70), (232, 236, 250), k * (0.85 + 0.15 * noise(x, y, 53)))
            if y in (T // 2, T // 2 + 1):
                c = mix(c, s.accent, 0.5)
            px[x, y] = c + (255,)
    return im


def pillar_twist(s):
    """Złota kolumna skręcona spiralnie z białym pasem."""
    im = Image.new('RGBA', (T, T))
    px = im.load()
    for y in range(T):
        for x in range(T):
            band = (x + y * 0.5) % 12
            k = math.sin((x + 0.5) / T * math.pi)
            c = mix(s.dark, s.light, 0.2 + 0.7 * k * k)
            if band < 3:
                c = mix((255, 248, 225), c, 0.3 * (1 - k))
            px[x, y] = c + (255,)
    return im


def pillar_crystal(s):
    """Kryształowy słup: jasne szkło z pionowymi krawędziami i tęczowym połyskiem."""
    im = Image.new('RGBA', (T, T))
    px = im.load()
    for y in range(T):
        for x in range(T):
            c = mix((120, 170, 210), (220, 245, 255), 0.35 + 0.4 * noise(x // 3, y // 6, 54))
            if x % 16 in (0, 1):
                c = (250, 255, 255)
            elif (x + y) % 24 < 2:
                c = clamp(hsv(y / T, 0.4, 1.0))
            px[x, y] = c + (255,)
    return im


def pillar_coil(s):
    """Cewka: miedziany drut w poziome zwoje na ciemnym rdzeniu."""
    im = Image.new('RGBA', (T, T))
    px = im.load()
    for y in range(T):
        for x in range(T):
            k = math.sin((x + 0.5) / T * math.pi)
            if y % 3 == 2:
                c = mix((30, 20, 16), (60, 40, 30), k)
            else:
                c = mix((110, 56, 30), (250, 180, 120), 0.2 + 0.7 * k * k * (1 if y % 3 == 0 else 0.8))
            px[x, y] = c + (255,)
    return im


def trim_sun(s):
    """Złoty cokół z grawerowanymi promieniami."""
    im = metal_tex(s, 3, rivets=False)
    px = im.load()
    for y in range(20, T):
        for x in range(T):
            if (x % 8 == 4 and y > 22) or (y == 21) or (y == 30):
                px[x, y] = s.dark + (255,)
            elif x % 8 in (3, 5) and y > 24:
                px[x, y] = mix(s.light, (255, 255, 255), 0.4) + (255,)
    return im


def trim_marble(s):
    """Biały marmur z żyłkami i tęczową listwą."""
    im = Image.new('RGBA', (T, T))
    px = im.load()
    for y in range(T):
        for x in range(T):
            v = math.sin(x * 0.35 + 3 * noise(x // 4, y // 4, 55) + y * 0.1)
            c = mix((236, 238, 246), (180, 186, 205), 0.5 + 0.5 * v if abs(v) > 0.92 else 0.1 * noise(x, y, 56))
            if 27 <= y <= 28:
                c = clamp(hsv(x / T, 0.55, 1.0))
            px[x, y] = c + (255,)
    return im


def trim_tech(s):
    """Ciemna płyta z wentylacją i fioletowym paskiem."""
    im = metal_tex(s, 3, rivets=True)
    px = im.load()
    for y in range(22, T - 2):
        for x in range(3, T - 3):
            if y % 3 == 0 and 4 <= x % 10 <= 8:
                px[x, y] = BLACK + (255,)
    for x in range(T):
        px[x, 28] = mix(s.accent, (40, 30, 60), 0.3) + (255,)
    return im


def core_sun(color, bright, speed, flick, x, y, t):
    """Powierzchnia słońca: wirująca plazma z granulacją; wygasłe to zastygła skorupa."""
    cx, cy = x - 15.5, y - 15.5
    r = math.hypot(cx, cy)
    a = math.atan2(cy, cx)
    gran = noise(x // 2, y // 2, 60)
    if bright <= 0:
        c = mix((40, 26, 20), (64, 44, 34), gran)
        return mix(c, (110, 50, 30), 0.5) if CRACKS[x, y] < 0.7 else c
    swirl = 0.5 + 0.5 * math.sin(a * 3 + r * 0.45 - t * 2 * math.pi * speed)
    k = bright * flick * (0.45 + 0.35 * swirl + 0.2 * gran)
    c = mix((120, 30, 8), color, min(1, k * 1.2))
    return mix(c, (255, 252, 230), max(0, k - 0.6) * 1.4 * bright)


def core_prism(color, bright, speed, flick, x, y, t):
    """Szlif w trójkąty; zasilony pryzmat przepuszcza tęczę płynącą po skosie."""
    u, v = x % 16, y % 16
    edge = u == 0 or v == 0 or (u + v) % 16 == 0
    if edge:
        return (235, 245, 255) if bright > 0 else (110, 116, 130)
    shade = 0.55 + 0.45 * ((u - v) / 30.0)
    if bright <= 0:
        return mix((40, 44, 56), (70, 76, 92), shade)
    if speed == 1.0 and bright >= 1:   # zasilony: tęcza
        base = hsv((x + y) / 64.0 - t * speed, 0.65, 1.0)
    else:
        base = color
    c = mix((20, 24, 40), base, (0.45 + 0.4 * shade) * bright * flick)
    glint = ((x - y) / 2 - t * 2 * T * speed) % T
    if glint < 2:
        c = mix(c, (255, 255, 255), 0.6 * bright)
    return c


def core_plasma(color, bright, speed, flick, x, y, t):
    """Ciemne szkło z trzema włóknami plazmy, które wiją się od dołu do góry."""
    c = mix((10, 8, 18), (24, 18, 40), noise(x, y, 61))
    if bright <= 0:
        return c
    best = 9.0
    for i in range(3):
        fx = 15.5 + 10 * math.sin(y * 0.2 + t * 2 * math.pi * speed + i * 2.1) * (0.5 + 0.5 * math.cos(y * 0.1 + i))
        best = min(best, abs(x - fx))
    k = bright * flick
    if best < 0.6:
        return mix(color, (255, 255, 255), 0.6 * k)
    if best < 1.5:
        return mix(c, color, 0.8 * k)
    halo = max(0.0, 1 - best / 5)
    return mix(c, color, 0.22 * halo * k)


def glow_rainbow_frames(s, state):
    """Jak glow_frames, ale zasilony przelewa się kolejnymi kolorami tęczy."""
    if state != 'active':
        return glow_frames(s, state)
    frames = []
    for f in range(FRAMES):
        t = f / FRAMES
        im = Image.new('RGBA', (16, 16))
        px = im.load()
        for y in range(16):
            for x in range(16):
                c = hsv((x + y) / 32.0 + t, 0.55, 1.0)
                px[x, y] = clamp(c) + (255,)
        frames.append(im)
    return frames


def halo_frames(s, state):
    """Aureola: jasny pas biegnący wzdłuż pierścienia (pętla), w kolorze stanu albo tęczy."""
    color, bright, speed, flicker = s.states()[state]
    frames = []
    for f in range(FRAMES):
        t = f / FRAMES
        im = Image.new('RGBA', (16, 16))
        px = im.load()
        for y in range(16):
            for x in range(16):
                band = 0.5 + 0.5 * math.cos((x / 16 - t * max(speed, 0.5)) * 2 * math.pi)
                base = clamp(hsv(x / 16 + t, 0.6, 1.0)) if s.rainbow and state == 'active' else color
                k = 0.45 + 0.55 * band
                if flicker and f % 5 == 0:
                    k *= 0.5
                c = mix(mix(base, (30, 20, 30), 0.4), mix(base, (255, 255, 245), 0.55), k)
                if y in (0, 15):
                    c = mix(c, (20, 16, 24), 0.4)
                px[x, y] = c + (255,)
        frames.append(im)
    return frames


def crystal_rainbow_frames(s, state):
    if state != 'active':
        return crystal_frames(s, state)
    frames = []
    S = 16
    for f in range(FRAMES):
        t = f / FRAMES
        im = Image.new('RGBA', (S, S))
        px = im.load()
        for y in range(S):
            for x in range(S):
                edge = min(x, y, S - 1 - x, S - 1 - y)
                k = 0.55 + 0.45 * (edge / 7.5)
                c = mix(clamp(hsv((x - y) / 32.0 + t, 0.6, 1.0)), (255, 255, 250), 0.35 * k * k)
                if edge == 0:
                    c = mix(c, (60, 60, 90), 0.4)
                px[x, y] = c + (255,)
        frames.append(im)
    return frames


def ring(name, y, radius, width, height, tex, axis='y'):
    """Pierścień z 16 odcinków (4 strony × obroty −22.5..45°) wokół środka bloku.
    axis='y': pierścień poziomy, axis='x': pionowy w płaszczyźnie YZ."""
    half = radius * math.tan(math.pi / 16) + 0.05
    els = []
    for q in range(4):
        for r in (-22.5, 0, 22.5, 45):
            if axis == 'y':
                f, t = [8 - half, y - height / 2, 8 - radius - width / 2], [8 + half, y + height / 2, 8 - radius + width / 2]
                if q % 2:   # wschód / zachód
                    f, t = [8 - radius - width / 2, y - height / 2, 8 - half], [8 - radius + width / 2, y + height / 2, 8 + half]
                if q >= 2:  # odbicie na drugą stronę
                    f, t = [16 - t[0], f[1], 16 - t[2]], [16 - f[0], t[1], 16 - f[2]]
            else:
                f, t = [8 - height / 2, y - half, 8 - radius - width / 2], [8 + height / 2, y + half, 8 - radius + width / 2]
                if q % 2:   # góra / dół
                    f, t = [8 - height / 2, y - radius - width / 2, 8 - half], [8 + height / 2, y - radius + width / 2, 8 + half]
                if q >= 2:
                    f, t = [f[0], 2 * y - t[1], 16 - t[2]], [t[0], 2 * y - f[1], 16 - f[2]]
            b = box(name, f, t, tex)
            b['rotation'] = {'origin': [8, y, 8], 'axis': axis, 'angle': r}
            els.append(b)
    return els


def halo_sun():
    els = ring('aureola', 8, 6.5, 1, 1, '#h')
    for r in (0, 45):
        for (f, t) in (([7.5, 7.5, 0], [8.5, 8.5, 1.5]), ([7.5, 7.5, 14.5], [8.5, 8.5, 16]),
                       ([0, 7.5, 7.5], [1.5, 8.5, 8.5]), ([14.5, 7.5, 7.5], [16, 8.5, 8.5])):
            b = box('promien', f, t, '#g')
            b['rotation'] = {'origin': [8, 8, 8], 'axis': 'y', 'angle': r}
            els.append(b)
    return els


def halo_prism():
    els = ring('aureola', 8, 6, 0.75, 0.75, '#h')
    for (x, z) in ((8, 1.25), (8, 14.75), (1.25, 8), (14.75, 8)):
        b = box('odlamek', [x - 0.9, 7.1, z - 0.9], [x + 0.9, 8.9, z + 0.9], '#g')
        b['rotation'] = {'origin': [x, 8, z], 'axis': 'y', 'angle': 45}
        els.append(b)
    els += ring('aureola2', 8, 4.5, 0.5, 0.5, '#g')
    return els


def halo_plasma():
    els = ring('zyroskop', 8, 6.5, 0.75, 0.75, '#h', 'y')
    els += ring('zyroskop2', 8, 5.5, 0.6, 0.6, '#h', 'x')
    for (x, z) in ((8, 1.5), (8, 14.5)):
        els.append(box('jon', [x - 0.6, 7.4, z - 0.6], [x + 0.6, 8.6, z + 0.6], '#g'))
    return els


def els_sloneczny():
    """Złoty ołtarz słońca: dwustopniowy cokół, skręcone kolumny, medaliony słońca na ścianach
    i korona ośmiu promieni na pokrywie."""
    els = [
        box('podstawa', [0, 0, 0], [16, 2, 16], '#trim', per_face={'up': '#deco', 'down': '#metal'}),
        box('stopien', [1, 2, 1], [15, 3, 15], '#deco', which='nsewu'),
        box('pokrywa', [0, 13.5, 0], [16, 15.5, 16], '#deco', per_face={'up': '#top', 'down': '#metal'}),
        box('rdzen', [1.25, 3, 1.25], [14.75, 13.5, 14.75], '#core', which='nsew'),
    ]
    for x, z in corners(2.5):
        els.append(box('kolumna', [x, 3, z], [x + 2.5, 13.5, z + 2.5], '#pillar', which='nsew'))
    for (f, t) in (([6, 6, 0.5], [10, 10, 1.25]), ([6, 6, 14.75], [10, 10, 15.5]),
                   ([0.5, 6, 6], [1.25, 10, 10]), ([14.75, 6, 6], [15.5, 10, 10])):
        els.append(box('medalion', f, t, '#glow'))
    for r in (0, 45):
        for (bf, bt, tf, tt) in (([7, 15.5, 1], [9, 16.5, 5], [7.5, 16.5, 1.5], [8.5, 17.5, 3.5]),
                                 ([7, 15.5, 11], [9, 16.5, 15], [7.5, 16.5, 12.5], [8.5, 17.5, 14.5]),
                                 ([1, 15.5, 7], [5, 16.5, 9], [1.5, 16.5, 7.5], [3.5, 17.5, 8.5]),
                                 ([11, 15.5, 7], [15, 16.5, 9], [12.5, 16.5, 7.5], [14.5, 17.5, 8.5])):
            for b in (box('promien_korony', bf, bt, '#deco', which='nsewu'), box('czubek', tf, tt, '#glow', which='nsewu')):
                b['rotation'] = {'origin': [8, 16, 8], 'axis': 'y', 'angle': r}
                els.append(b)
    return els


def els_pryzmatyczny():
    """Marmurowa kapsuła z kryształowymi słupami, tęczowymi listwami, odłamkami pryzmatu w rogach
    i schodkową piramidą pod kryształem."""
    els = [
        box('podstawa', [0, 0, 0], [16, 2, 16], '#trim', per_face={'up': '#metal', 'down': '#metal'}),
        box('pokrywa', [0, 14, 0], [16, 15.5, 16], '#metal', per_face={'up': '#top'}),
        box('rdzen', [1.25, 2, 1.25], [14.75, 14, 14.75], '#core', which='nsew'),
        box('piramida', [5, 15.5, 5], [11, 16.25, 11], '#deco', which='nsewu'),
        box('piramida', [6, 16.25, 6], [10, 17, 10], '#deco', which='nsewu'),
        box('szczyt', [7, 17, 7], [9, 17.5, 9], '#glow', which='nsewu'),
    ]
    for x, z in corners(2):
        els.append(box('slup', [x, 2, z], [x + 2, 14, z + 2], '#pillar', which='nsew'))
    for y in (2, 13.5):
        els.append(box('listwa', [0.25, y, 0.25], [15.75, y + 0.5, 15.75], '#glow', which='nsewud'))
    for (x, z, axis, angle) in ((1, 1, 'x', -22.5), (13, 13, 'x', 22.5), (1, 13, 'z', -22.5), (13, 1, 'z', 22.5)):
        rot = {'origin': [x + 1, 15.5, z + 1], 'axis': axis, 'angle': angle}
        shard = box('odlamek', [x, 15.5, z], [x + 2, 19, z + 2], '#deco', which='nsew')
        tip = box('czubek', [x + 0.5, 19, z + 0.5], [x + 1.5, 20.25, z + 1.5], '#glow', which='nsewu')
        shard['rotation'] = rot
        tip['rotation'] = dict(rot)
        els += [shard, tip]
    return els


def els_plazmowy():
    """Generator Tesli: cewki w rogach, klatka z prętów energii przed szybą i cztery toroidy z chromu
    na słupkach nad pokrywą."""
    els = [
        box('podstawa', [0, 0, 0], [16, 2.5, 16], '#trim', per_face={'up': '#metal', 'down': '#metal'}),
        box('pokrywa', [0, 13.5, 0], [16, 15, 16], '#metal', per_face={'up': '#top'}),
        box('rdzen', [1.25, 2.5, 1.25], [14.75, 13.5, 14.75], '#core', which='nsew'),
    ]
    for x, z in corners(3):
        els.append(box('cewka', [x, 2.5, z], [x + 3, 13.5, z + 3], '#pillar', which='nsew'))
        els.append(box('slupek', [x + 1, 15, z + 1], [x + 2, 16.75, z + 2], '#metal', which='nsew'))
        els.append(box('toroid', [x - 0.25, 16.75, z - 0.25], [x + 3.25, 17.75, z + 3.25], '#deco'))
        els.append(box('iskra', [x + 0.5, 17.75, z + 0.5], [x + 2.5, 18, z + 2.5], '#glow', which='u'))
    for c in (5.5, 10):
        els.append(box('pret', [c, 2.5, 0.75], [c + 0.5, 13.5, 1.25], '#glow', which='nwe'))
        els.append(box('pret', [c, 2.5, 14.75], [c + 0.5, 13.5, 15.25], '#glow', which='swe'))
        els.append(box('pret', [0.75, 2.5, c], [1.25, 13.5, c + 0.5], '#glow', which='wns'))
        els.append(box('pret', [14.75, 2.5, c], [15.25, 13.5, c + 0.5], '#glow', which='ens'))
    for y in (6, 10):
        els.append(box('obrecz', [3, y, 0.5], [13, y + 0.5, 1], '#deco', which='nud'))
        els.append(box('obrecz', [3, y, 15], [13, y + 0.5, 15.5], '#deco', which='sud'))
        els.append(box('obrecz', [0.5, y, 3], [1, y + 0.5, 13], '#deco', which='wud'))
        els.append(box('obrecz', [15, y, 3], [15.5, y + 0.5, 13], '#deco', which='eud'))
    return els


SKINS = {
    'standard': Skin(0, 'Standard', (60, 240, 90), (52, 54, 60), (84, 88, 96), (28, 29, 33),
                     core_rods, trim_scrap, pillar_pipe_scrap, els_standard),
    'kwantowy': Skin(1, 'Kwantowy', (40, 215, 255), (196, 202, 212), (236, 240, 246), (120, 128, 142),
                     core_grid, trim_seam, pillar_groove, els_kwantowy),
    'pustka': Skin(2, 'Pustka', (186, 84, 255), (34, 22, 50), (74, 52, 104), (12, 8, 20),
                   core_stars, trim_endstone, pillar_obsidian, els_pustka),
    'piekielny': Skin(3, 'Piekielny', (70, 225, 215), (44, 38, 42), (96, 84, 90), (20, 16, 18),
                      core_cracks, trim_gold_band, pillar_banded, els_piekielny),
    'krolewski': Skin(4, 'Królewski', (255, 70, 200), (214, 166, 46), (255, 230, 120), (130, 88, 20),
                      core_facets, trim_engraved, pillar_fluted, els_krolewski),
    'miedziany': Skin(5, 'Miedziany', (170, 255, 50), (184, 104, 62), (232, 156, 104), (104, 52, 30),
                      core_coils, trim_copper, pillar_pipe, els_miedziany),
    'lodowy': Skin(6, 'Lodowy', (215, 240, 255), (140, 182, 230), (206, 228, 250), (70, 100, 150),
                   core_frost, trim_snow, pillar_ice, els_lodowy),
    # Elita
    'sloneczny': Skin(7, 'Słoneczny', (255, 196, 60), (214, 160, 52), (255, 232, 140), (120, 76, 18),
                      core_sun, trim_sun, pillar_twist, els_sloneczny),
    'pryzmatyczny': Skin(8, 'Pryzmatyczny', (120, 240, 255), (226, 230, 240), (250, 252, 255), (150, 158, 180),
                         core_prism, trim_marble, pillar_crystal, els_pryzmatyczny),
    'plazmowy': Skin(9, 'Plazmowy', (190, 120, 255), (46, 42, 60), (96, 90, 120), (18, 16, 26),
                     core_plasma, trim_tech, pillar_coil, els_plazmowy),
}

# Dodatki elitarnych skinów: druga materia (#deco), aureola i tęcza w Pryzmatycznym.
ELITE = {
    'sloneczny': (deco_gold, halo_sun),
    'pryzmatyczny': (deco_glass, halo_prism),
    'plazmowy': (deco_chrome, halo_plasma),
}
for _sid, _s in SKINS.items():
    _s.elite = _sid in ELITE
    _s.rainbow = _sid == 'pryzmatyczny'


def strip(frames, frametime):
    w, h = frames[0].size
    im = Image.new('RGBA', (w, h * len(frames)))
    for i, fr in enumerate(frames):
        im.paste(fr, (0, i * h))
    return im, {'animation': {'frametime': frametime, 'interpolate': True}}


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if isinstance(data, Image.Image):
        data.save(path)
    else:
        with open(path, 'w') as fh:
            json.dump(data, fh, indent=1)


def write_anim(tex, name, frames, frametime, animated):
    if animated:
        im, meta = strip(frames, frametime)
        write(os.path.join(tex, name + '.png'), im)
        write(os.path.join(tex, name + '.png.mcmeta'), meta)
    else:
        write(os.path.join(tex, name + '.png'), frames[0])


def main():
    entries = []
    for sid, s in SKINS.items():
        ns = 'axon:block/reactor/' + sid + '/'
        tex = os.path.join(OUT, 'assets/axon/textures/block/reactor', sid)
        models = os.path.join(OUT, 'assets/axon/models/block/reactor', sid)
        write(os.path.join(tex, 'metal.png'), scrap_tex(s, 1) if s.index == 0 else metal_tex(s, 1))
        write(os.path.join(tex, 'trim.png'), s.trim(s))
        write(os.path.join(tex, 'pillar.png'), s.pillar(s))
        if s.elite:
            write(os.path.join(tex, 'deco.png'), ELITE[sid][0](s))
        glow_fn = glow_rainbow_frames if s.rainbow else glow_frames
        crystal_fn = crystal_rainbow_frames if s.rainbow else crystal_frames
        for st, (_, _, speed, _) in s.states().items():
            frametime = 2 if speed >= 1 else 3
            animated = st != 'off'
            write_anim(tex, 'core_' + st, energy_frames(s, st, s.core), frametime, animated)
            write_anim(tex, 'top_' + st, top_frames(s, st), frametime, animated)
            write_anim(tex, 'glow_' + st, glow_fn(s, st), frametime, animated)
            if st != 'off':
                write_anim(tex, 'crystal_' + st, crystal_fn(s, st), frametime, True)
                if s.elite:
                    write_anim(tex, 'halo_' + st, halo_frames(s, st), frametime, True)

        write(os.path.join(models, 'shell.json'), {
            'parent': 'minecraft:block/block',
            'textures': dict({'particle': ns + 'metal', 'metal': ns + 'metal', 'trim': ns + 'trim', 'pillar': ns + 'pillar'},
                             **({'deco': ns + 'deco'} if s.elite else {})),
            'elements': s.elements(),
        })
        for st in STATE_IDS:
            write(os.path.join(models, st + '.json'), {
                'parent': ns + 'shell',
                'textures': {'core': ns + 'core_' + st, 'top': ns + 'top_' + st, 'glow': ns + 'glow_' + st},
            })
            entries.append({'threshold': s.cmd(st), 'model': {'type': 'minecraft:model', 'model': ns + st}})
            if st == 'off':
                continue
            write(os.path.join(models, 'crystal_' + st + '.json'), {
                'textures': {'particle': ns + 'crystal_' + st, 'c': ns + 'crystal_' + st},
                'elements': [box('krysztal', [4.5, 4.5, 4.5], [11.5, 11.5, 11.5], '#c')],
            })
            entries.append({'threshold': s.cmd(st, True),
                            'model': {'type': 'minecraft:model', 'model': ns + 'crystal_' + st}})
            if s.elite:
                write(os.path.join(models, 'halo_' + st + '.json'), {
                    'textures': {'particle': ns + 'halo_' + st, 'h': ns + 'halo_' + st, 'g': ns + 'glow_' + st},
                    'elements': ELITE[sid][1](),
                })
                entries.append({'threshold': s.cmd(st) + 5,
                                'model': {'type': 'minecraft:model', 'model': ns + 'halo_' + st}})
    entries.sort(key=lambda e: e['threshold'])
    # Bez custom_model_data (albo z mniejszym) crying obsidian wygląda jak zwykle.
    write(os.path.join(OUT, 'assets/minecraft/items/crying_obsidian.json'), {'model': {
        'type': 'minecraft:range_dispatch', 'property': 'minecraft:custom_model_data', 'index': 0,
        'entries': entries,
        'fallback': {'type': 'minecraft:model', 'model': 'minecraft:block/crying_obsidian'},
    }})
    print('ok', OUT, len(entries), 'modeli')


if __name__ == '__main__':
    main()
