#!/usr/bin/env python3
"""Bloki bazowe AxonPlot (P1–P5) i Młotek budowlany.

W świecie blok bazowy to trzon grzyba (`minecraft:mushroom_stem`) z umówionym układem ścian
(`base-blocks.tiers.<n>.state` w AxonPlot: bity góra 1, dół 2, północ 4, południe 8, wschód 16, zachód 32).
Poziomy mają stany 1–5, naturalne trzony mają 15 (pień grzyba) i 63, a gracz nigdy nie zrobi innego układu,
bo AxonPlot pilnuje aktualizacji od sąsiadów.

Skrypt robi:
- `assets/minecraft/blockstates/mushroom_stem.json` z wariantami dla wszystkich 64 układów: stany 1–5 to
  `axon:block/blok_p1` … `blok_p5`, pozostałe wyglądają jak w vanilli (strona `true` = kora trzonu,
  `false` = wnętrze grzyba), zrobione jednym modelem na układ (`axon:block/trzon/<maska>`),
- tekstury 16×16 każdego poziomu (`axon:block/blok_bazowy/p1` …) i modele bloków,
- model okienka handlowego `axon:okienko` i wieżyczki (`axon:wiezyczka`, stojak, głowica, schemat),
- definicje przedmiotów `axon:blok_p1` … `axon:blok_p5` (komponent `item_model`, AxonPlot
  `base-blocks.tiers.<n>.item-model`) i `axon:mlotek_budowlany` (model 3D młotka),
- podgląd `podglady/bloki-bazowe.png`.

Użycie: python3 zrodla/gen_bloki_bazowe.py plik.zip [...]  (build_pack.py i buduj_1_21_11.py wołają `patch`).
"""
import hashlib
import io
import json
import math
import os
import random
import zlib
import sys
import zipfile

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# kolejność bitów jak w AxonPlot (BaseBlockManager.applyState)
FACES = ['up', 'down', 'north', 'south', 'east', 'west']
TIERS = {1: 'p1', 2: 'p2', 3: 'p3', 4: 'p4', 5: 'p5'}


# ------------------------------------------------------------------ tekstury

def _noise(img, rnd, amount):
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            d = rnd.randint(-amount, amount)
            px[x, y] = (max(0, min(255, r + d)), max(0, min(255, g + d)), max(0, min(255, b + d)), a)


def _frame(d, light, dark):
    """Ramka 1 px: jasna góra/lewo, ciemny dół/prawo (wypukła krawędź bloku)."""
    d.line([(0, 0), (15, 0)], fill=light)
    d.line([(0, 0), (0, 15)], fill=light)
    d.line([(0, 15), (15, 15)], fill=dark)
    d.line([(15, 0), (15, 15)], fill=dark)


def _rivet(px, x, y, top, shadow):
    px[x, y] = top
    px[x + 1, y + 1] = shadow


def tex_p1():
    """Szkielet drewniany: deski poziome w grubej ramie z belek i ukośnym zastrzałem."""
    rnd = random.Random(1)
    img = Image.new('RGBA', (16, 16), (150, 108, 62, 255))
    d = ImageDraw.Draw(img)
    for y in (4, 8, 12):
        d.line([(0, y), (15, y)], fill=(104, 72, 38, 255))
    for x, y0 in ((5, 0), (11, 4), (3, 8), (9, 12)):
        d.line([(x, y0 + 1), (x, y0 + 3)], fill=(118, 82, 44, 255))
    _noise(img, rnd, 8)
    d = ImageDraw.Draw(img)
    beam, beam_d = (92, 60, 30, 255), (66, 42, 20, 255)
    d.rectangle([0, 0, 15, 1], fill=beam)
    d.rectangle([0, 14, 15, 15], fill=beam_d)
    d.rectangle([0, 0, 1, 15], fill=beam)
    d.rectangle([14, 0, 15, 15], fill=beam_d)
    for i in range(2, 14):            # zastrzał z lewego dołu do prawej góry
        d.point((i, 15 - i), fill=beam)
        d.point((i + 1, 15 - i), fill=beam_d)
    px = img.load()
    for x, y in ((2, 2), (12, 2), (2, 12), (12, 12)):
        _rivet(px, x, y, (60, 60, 64, 255), (30, 30, 32, 255))
    return img


def tex_p2():
    """Kamień ciosany: duże ciosy w przesuniętym układzie, jasne fugi, ramka."""
    rnd = random.Random(2)
    img = Image.new('RGBA', (16, 16), (128, 128, 128, 255))
    d = ImageDraw.Draw(img)
    rows = [(1, 5, 0), (6, 10, 4), (11, 14, 0)]
    for y0, y1, off in rows:
        x = 1 - off
        while x < 15:
            w = 7
            tone = rnd.randint(112, 140)
            d.rectangle([max(1, x), y0, min(14, x + w - 1), y1], fill=(tone, tone, tone + 2, 255))
            d.line([(max(1, x), y0), (min(14, x + w - 1), y0)], fill=(tone + 18, tone + 18, tone + 20, 255))
            d.line([(min(14, x + w - 1), y0), (min(14, x + w - 1), y1)], fill=(tone - 30, tone - 30, tone - 28, 255))
            x += w + 1
    _noise(img, rnd, 6)
    d = ImageDraw.Draw(img)
    _frame(d, (176, 176, 178, 255), (70, 70, 72, 255))
    return img


def tex_p3():
    """Blacha: pionowe przetłoczenia, nity w rogach, lekkie zacieki rdzy."""
    rnd = random.Random(3)
    img = Image.new('RGBA', (16, 16), (168, 172, 176, 255))
    px = img.load()
    for x in range(16):
        k = x % 4
        tone = (196, 184, 160, 140)[k]
        for y in range(16):
            px[x, y] = (tone, tone + 3, tone + 7, 255)
    for x in (3, 9, 13):             # zacieki rdzy pod nitami
        for y in range(3, 3 + rnd.randint(2, 6)):
            r, g, b, a = px[x, y]
            px[x, y] = (min(255, r + 10), g - 18, b - 40, 255)
    _noise(img, rnd, 5)
    d = ImageDraw.Draw(img)
    _frame(d, (220, 224, 228, 255), (96, 98, 104, 255))
    px = img.load()
    for x, y in ((2, 2), (12, 2), (2, 12), (12, 12), (7, 2), (7, 12)):
        _rivet(px, x, y, (230, 232, 236, 255), (86, 88, 92, 255))
    return img


def tex_p4():
    """Stal zbrojona: ciemna płyta z grubym krzyżem z płaskowników i śrubami, chłodny odcień."""
    rnd = random.Random(4)
    img = Image.new('RGBA', (16, 16), (74, 82, 94, 255))
    _noise(img, rnd, 6)
    d = ImageDraw.Draw(img)
    strap, strap_l, strap_d = (112, 122, 136, 255), (146, 156, 170, 255), (44, 50, 58, 255)
    d.rectangle([6, 0, 9, 15], fill=strap)
    d.rectangle([0, 6, 15, 9], fill=strap)
    d.line([(6, 0), (6, 15)], fill=strap_l)
    d.line([(0, 6), (15, 6)], fill=strap_l)
    d.line([(9, 0), (9, 15)], fill=strap_d)
    d.line([(0, 9), (15, 9)], fill=strap_d)
    d.rectangle([0, 0, 15, 1], fill=strap)
    d.rectangle([0, 14, 15, 15], fill=strap_d)
    d.rectangle([0, 0, 1, 15], fill=strap)
    d.rectangle([14, 0, 15, 15], fill=strap_d)
    d.line([(0, 0), (15, 0)], fill=strap_l)
    d.line([(0, 0), (0, 15)], fill=strap_l)
    px = img.load()
    for x, y in ((3, 3), (11, 3), (3, 11), (11, 11), (7, 7)):
        _rivet(px, x, y, (190, 198, 210, 255), (30, 34, 40, 255))
    return img


def tex_p5():
    """Pancerz wojskowy: grafitowe płyty z żółto-czarnym pasem ostrzegawczym na brzegu."""
    rnd = random.Random(5)
    img = Image.new('RGBA', (16, 16), (52, 56, 50, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([3, 3, 7, 7], fill=(64, 70, 60, 255))
    d.rectangle([8, 3, 12, 7], fill=(58, 64, 55, 255))
    d.rectangle([3, 8, 7, 12], fill=(58, 64, 55, 255))
    d.rectangle([8, 8, 12, 12], fill=(64, 70, 60, 255))
    for x0, y0 in ((3, 3), (8, 3), (3, 8), (8, 8)):
        d.line([(x0, y0), (x0 + 4, y0)], fill=(92, 98, 86, 255))
        d.line([(x0 + 4, y0), (x0 + 4, y0 + 4)], fill=(32, 34, 30, 255))
    _noise(img, rnd, 4)
    px = img.load()
    yellow, black = (232, 184, 32, 255), (28, 28, 26, 255)
    for y in range(16):
        for x in range(16):
            if x < 2 or y < 2 or x > 13 or y > 13:
                px[x, y] = yellow if ((x + y) // 2) % 2 == 0 else black
    for x, y in ((4, 4), (10, 4), (4, 10), (10, 10)):
        px[x, y] = (150, 156, 144, 255)
    return img


def tex_mlotek():
    """Tekstura młotka 16×16: trzonek (drewno) w górnej połowie, obuch (stal) w dolnej."""
    rnd = random.Random(6)
    img = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 15, 7], fill=(132, 92, 52, 255))
    for x in range(0, 16, 3):
        d.line([(x, 0), (x, 7)], fill=(112, 76, 40, 255))
    d.rectangle([0, 8, 15, 15], fill=(120, 124, 130, 255))
    d.line([(0, 8), (15, 8)], fill=(170, 174, 180, 255))
    d.line([(0, 15), (15, 15)], fill=(70, 72, 76, 255))
    d.rectangle([0, 12, 15, 13], fill=(232, 184, 32, 255))   # żółta opaska na obuchu
    _noise(img, rnd, 6)
    return img


def tex_plan():
    """Ikona Planu budowy 32×32: niebieski arkusz planu z białą siatką i zarysem ściany z drzwiami,
    lekko zwinięty u góry (rulon), z cieniem pod spodem."""
    S = 4                      # rysujemy w 128×128 i zmniejszamy, żeby linie były gładkie
    W = 32 * S
    img = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 5 * S, 7 * S, 27 * S, 28 * S
    d.rectangle([x0 + S, y0 + S, x1 + S, y1 + S], fill=(10, 20, 40, 110))           # cień
    d.rectangle([x0, y0, x1, y1], fill=(36, 92, 168, 255))
    for i in range(x0 + 3 * S, x1, 3 * S):
        d.line([(i, y0), (i, y1)], fill=(70, 128, 200, 255), width=1)
    for j in range(y0 + 3 * S, y1, 3 * S):
        d.line([(x0, j), (x1, j)], fill=(70, 128, 200, 255), width=1)
    # zarys ściany z drzwiami
    line = (236, 244, 255, 255)
    d.rectangle([x0 + 4 * S, y0 + 6 * S, x1 - 4 * S, y1 - 3 * S], outline=line, width=S)
    d.line([(x0 + 4 * S, y0 + 6 * S), ((x0 + x1) // 2, y0 + 2 * S), (x1 - 4 * S, y0 + 6 * S)], fill=line, width=S)
    d.rectangle([(x0 + x1) // 2 - 2 * S, y1 - 9 * S, (x0 + x1) // 2 + 2 * S, y1 - 3 * S], outline=line, width=S)
    # rulon u góry
    d.rounded_rectangle([x0 - S, y0 - 3 * S, x1 + S, y0 + S], radius=2 * S, fill=(26, 70, 136, 255))
    d.line([(x0, y0 - 2 * S), (x1, y0 - 2 * S)], fill=(92, 150, 220, 255), width=S)
    d.rectangle([x0 - 2 * S, y0 - 2 * S, x0, y0], fill=(190, 150, 90, 255))       # drewniany wałek
    d.rectangle([x1, y0 - 2 * S, x1 + 2 * S, y0], fill=(190, 150, 90, 255))
    return img.resize((32, 32), Image.LANCZOS)


from tekstury_bloki_bazowe import TEXTURES   # 32×32, numpy (tekstury_bloki_bazowe.py)
from tekstury_drzwi_bazowe import DOORS, icon as door_icon   # drzwi P2–P5, dwie połówki 32×32

# Nośniki półbloków i drzwi bazowych (AxonPlot BaseBlockManager.SLAB_CARRIERS / DOOR_CARRIERS).
# Gracz nie zrobi ich zwykłą recepturą (allowed-recipes.yml w AxonItems), a woskowanie i zdrapywanie
# na częściach bazowych blokuje AxonPlot, więc w świecie zawsze wyglądają jak poziom.
SLAB_CARRIERS = {'p1': 'petrified_oak_slab', 'p2': 'waxed_cut_copper_slab', 'p3': 'waxed_exposed_cut_copper_slab',
                 'p4': 'waxed_weathered_cut_copper_slab', 'p5': 'waxed_oxidized_cut_copper_slab'}
# Stopnie schodów (AxonPlot STAIRS_CARRIERS).
STAIRS_CARRIERS = {'p1': 'purpur_stairs', 'p2': 'waxed_cut_copper_stairs', 'p3': 'waxed_exposed_cut_copper_stairs',
                   'p4': 'waxed_weathered_cut_copper_stairs', 'p5': 'waxed_oxidized_cut_copper_stairs'}
DOOR_CARRIERS = {'p2': 'waxed_copper_door', 'p3': 'waxed_exposed_copper_door',
                 'p4': 'waxed_weathered_copper_door', 'p5': 'waxed_oxidized_copper_door'}
DOOR_Y = {'east': 0, 'south': 90, 'west': 180, 'north': 270}
# Klapy bazowe P2–P5 (AxonPlot TRAPDOOR_CARRIERS): właz w podłodze i okiennice.
TRAPDOOR_CARRIERS = {'p2': 'waxed_copper_trapdoor', 'p3': 'waxed_exposed_copper_trapdoor',
                     'p4': 'waxed_weathered_copper_trapdoor', 'p5': 'waxed_oxidized_copper_trapdoor'}
TRAPDOOR_Y = {'north': 0, 'east': 90, 'south': 180, 'west': 270}

# Ściana 3×3 jako całość (AxonPlot WallLook): 9 kawałków dużej płyty na poziom, każdy na innym układzie trzonu
# spoza poziomów (1–5) i naturalnych trzonów (0, 15, 60, 63). Kolejność musi być taka jak w WallLook.java.
PANEL_MASKS = [m for m in range(64) if not (m <= 5 or m in (15, 60, 63))][:45]


def panel_mask(level, col, row):
    return PANEL_MASKS[(level - 1) * 9 + row * 3 + col]


def trapdoor_blockstate(name):
    """Jak vanilla (klapa z kierunkiem): zamknięta dół/góra, otwarta; otwarta górna obrócona x=180."""
    variants = {}
    for facing, y in TRAPDOOR_Y.items():
        for half in ('bottom', 'top'):
            for is_open in (False, True):
                if is_open:
                    v = {'model': 'axon:block/klapa_%s_open' % name}
                    yy = y
                    if half == 'top':
                        v['x'] = 180
                        yy = (y + 180) % 360
                    if yy:
                        v['y'] = yy
                else:
                    v = {'model': 'axon:block/klapa_%s_%s' % (name, half)}
                    if y:
                        v['y'] = y
                variants['facing=%s,half=%s,open=%s' % (facing, half, str(is_open).lower())] = v
    return {'variants': variants}


def panel_image(name, tile):
    """Płyta 96×96 z kafla 32×32: wspólna rama dookoła całej ściany, śruby w rogach, a dla P1 ukośny zastrzał."""
    big = Image.new('RGBA', (96, 96))
    for a in range(3):
        for b in range(3):
            big.paste(tile, (a * 32, b * 32))
    px = big.load()
    # łagodna zmiana jasności po całej płycie, żeby powtórzenia kafla nie rzucały się w oczy
    rnd = random.Random(zlib.crc32(name.encode()))   # hash() zmienia się przy każdym uruchomieniu
    gx, gy = rnd.uniform(-0.06, 0.06), rnd.uniform(-0.06, 0.06)
    for y in range(96):
        for x in range(96):
            r, g, b_, a_ = px[x, y]
            k = 1.0 + gx * (x - 48) / 48 + gy * (y - 48) / 48
            px[x, y] = (min(255, int(r * k)), min(255, int(g * k)), min(255, int(b_ * k)), a_)
    # średni kolor kafla: rama ciemniejsza, krawędź jaśniejsza
    cols = [tile.getpixel((x, y)) for x in range(32) for y in range(32)]
    avg = tuple(sum(c[i] for c in cols) // len(cols) for i in range(3))
    dark = tuple(int(v * 0.45) for v in avg) + (255,)
    mid = tuple(int(v * 0.7) for v in avg) + (255,)
    light = tuple(min(255, int(v * 1.25) + 18) for v in avg) + (255,)
    d = ImageDraw.Draw(big)
    w = 5 if name == 'p1' else 4
    d.rectangle([0, 0, 95, w - 1], fill=mid)
    d.rectangle([0, 96 - w, 95, 95], fill=dark)
    d.rectangle([0, 0, w - 1, 95], fill=mid)
    d.rectangle([96 - w, 0, 95, 95], fill=dark)
    d.line([(0, 0), (95, 0)], fill=light)
    d.line([(0, 0), (0, 95)], fill=light)
    d.line([(w, w), (95 - w, w)], fill=dark)
    d.line([(w, w), (w, 95 - w)], fill=dark)
    d.line([(w, 95 - w), (95 - w, 95 - w)], fill=light)
    d.line([(95 - w, w), (95 - w, 95 - w)], fill=light)
    if name == 'p1':
        for i in range(w, 96 - w):     # zastrzał przez całą ścianę: z lewego dołu do prawej góry
            for t in range(-2, 3):
                y = 95 - i + t
                if w <= y < 96 - w:
                    d.point((i, y), fill=mid if t < 2 else dark)
    for cx, cy in ((w + 3, w + 3), (92 - w - 3, w + 3), (w + 3, 92 - w - 3), (92 - w - 3, 92 - w - 3)):
        d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=light, outline=dark)
    return big


def panel_model(name, col, row):
    """Blok z kawałkiem płyty na bokach (północ i wschód lustrzanie), góra i dół jak zwykły blok poziomu."""
    t = lambda c, r: 'axon:block/blok_bazowy/sciana/%s_%d_%d' % (name, c, r)
    faces = {
        'south': {'uv': [0, 0, 16, 16], 'texture': '#s', 'cullface': 'south'},
        'west': {'uv': [0, 0, 16, 16], 'texture': '#s', 'cullface': 'west'},
        'north': {'uv': [0, 0, 16, 16], 'texture': '#n', 'cullface': 'north'},
        'east': {'uv': [0, 0, 16, 16], 'texture': '#n', 'cullface': 'east'},
        'up': {'uv': [0, 0, 16, 16], 'texture': '#all', 'cullface': 'up'},
        'down': {'uv': [0, 0, 16, 16], 'texture': '#all', 'cullface': 'down'},
    }
    return {'parent': 'minecraft:block/block',
            'textures': {'particle': 'axon:block/blok_bazowy/' + name, 'all': 'axon:block/blok_bazowy/' + name,
                         's': t(col, row), 'n': t(2 - col, row)},
            'elements': [{'from': [0, 0, 0], 'to': [16, 16, 16], 'faces': faces}]}


def slab_blockstate(name):
    return {'variants': {
        'type=bottom': {'model': 'axon:block/polblok_' + name},
        'type=top': {'model': 'axon:block/polblok_%s_top' % name},
        'type=double': {'model': 'axon:block/blok_' + name},
    }}


def stairs_blockstate(name):
    """Jak vanilla: obrót według kierunku, narożniki (inner/outer) z osobnych modeli."""
    variants = {}
    for facing, y0 in DOOR_Y.items():
        for half in ('bottom', 'top'):
            for shape in ('straight', 'inner_left', 'inner_right', 'outer_left', 'outer_right'):
                y = y0
                if half == 'bottom' and shape.endswith('_left'):
                    y += 270
                elif half == 'top' and shape.endswith('_right'):
                    y += 90
                part = '' if shape == 'straight' else '_' + shape.split('_')[0]
                v = {'model': 'axon:block/schody_%s%s' % (name, part)}
                if half == 'top':
                    v['x'] = 180
                if y % 360:
                    v['y'] = y % 360
                if len(v) > 1:
                    v['uvlock'] = True
                variants['facing=%s,half=%s,shape=%s' % (facing, half, shape)] = v
    return {'variants': variants}


def door_blockstate(name):
    """Jak vanilla: obrót według kierunku, otwarte drzwi z zawiasem z lewej +90°, z prawej +270°."""
    variants = {}
    for facing, y0 in DOOR_Y.items():
        for half, part in (('lower', 'bottom'), ('upper', 'top')):
            for hinge in ('left', 'right'):
                for is_open in (False, True):
                    model = 'axon:block/drzwi_%s_%s_%s%s' % (name, part, hinge, '_open' if is_open else '')
                    y = (y0 + ((90 if hinge == 'left' else 270) if is_open else 0)) % 360
                    v = {'model': model}
                    if y:
                        v['y'] = y
                    variants['facing=%s,half=%s,hinge=%s,open=%s' % (facing, half, hinge, str(is_open).lower())] = v
    return {'variants': variants}


# ------------------------------------------------------------------ modele

def png(img):
    b = io.BytesIO()
    img.save(b, 'PNG')
    return b.getvalue()


def j(obj):
    return (json.dumps(obj, indent=1, ensure_ascii=False) + '\n').encode()


def stem_model(mask):
    """Trzon grzyba z danym układem: strona z bitem = kora trzonu, bez bitu = wnętrze grzyba."""
    faces = {}
    for i, f in enumerate(FACES):
        tex = '#stem' if mask & (1 << i) else '#inside'
        faces[f] = {'uv': [0, 0, 16, 16], 'texture': tex, 'cullface': f}
    return {
        'parent': 'minecraft:block/block',
        'textures': {'particle': 'minecraft:block/mushroom_stem', 'stem': 'minecraft:block/mushroom_stem',
                     'inside': 'minecraft:block/mushroom_block_inside'},
        'elements': [{'from': [0, 0, 0], 'to': [16, 16, 16], 'faces': faces}],
    }


def variant_key(mask):
    return ','.join('%s=%s' % (f, 'true' if mask & (1 << i) else 'false') for i, f in enumerate(FACES))


def blockstate():
    variants = {}
    panels = {}
    for level, name in TIERS.items():
        for row in range(3):
            for col in range(3):
                panels[panel_mask(level, col, row)] = 'axon:block/sciana/%s_%d_%d' % (name, col, row)
    for mask in range(64):
        if mask in panels:
            variants[variant_key(mask)] = {'model': panels[mask]}
        elif mask in TIERS:
            variants[variant_key(mask)] = {'model': 'axon:block/blok_' + TIERS[mask]}
        elif mask == 63:
            variants[variant_key(mask)] = {'model': 'minecraft:block/mushroom_stem'}
        else:
            variants[variant_key(mask)] = {'model': 'axon:block/trzon/%d' % mask}
    return {'variants': variants}


def hammer_model():
    t = '#t'
    def box(fr, to, v0, v1):
        uv = [0, v0, 16, v1]
        return {'from': fr, 'to': to,
                'faces': {f: {'uv': uv, 'texture': t} for f in FACES}}
    return {
        'textures': {'t': 'axon:item/mlotek_budowlany', 'particle': 'axon:item/mlotek_budowlany'},
        'elements': [
            box([7, 0, 7], [9, 12, 9], 0, 8),          # trzonek
            box([3.5, 11, 6], [12.5, 15, 10], 8, 16),  # obuch
            box([12.5, 11.5, 6.5], [14, 14.5, 9.5], 8, 12),  # ściana obucha
            box([2, 12, 7], [3.5, 14, 9], 8, 12),      # pazur
        ],
        'display': {
            'thirdperson_righthand': {'rotation': [0, 90, 0], 'translation': [0, 3, 1], 'scale': [0.85, 0.85, 0.85]},
            'thirdperson_lefthand': {'rotation': [0, 90, 0], 'translation': [0, 3, 1], 'scale': [0.85, 0.85, 0.85]},
            'firstperson_righthand': {'rotation': [0, 90, 15], 'translation': [1.5, 3, 1], 'scale': [0.7, 0.7, 0.7]},
            'firstperson_lefthand': {'rotation': [0, 90, 15], 'translation': [1.5, 3, 1], 'scale': [0.7, 0.7, 0.7]},
            'gui': {'rotation': [0, 0, -45], 'translation': [0, 0, 0], 'scale': [0.9, 0.9, 0.9]},
            'ground': {'translation': [0, 2, 0], 'scale': [0.5, 0.5, 0.5]},
            'fixed': {'rotation': [0, 0, -45], 'scale': [0.9, 0.9, 0.9]},
        },
    }


# ------------------------------------------------------------------ ikony kształtów planu (AxonPlot PlanMenu)
# Model 3D każdego elementu z prawdziwych tekstur poziomu: axon:ksztalt_<kształt>_<poziom>.
# Numery kształtów jak w BuildPlan.SHAPE_*.
SHAPE_ICONS = {3: 'sciana', 4: 'okno', 5: 'framuga', 6: 'fundament', 7: 'podloga', 8: 'dach', 9: 'schody',
               10: 'niska_sciana', 11: 'podwojne_drzwi', 12: 'brama', 13: 'wlaz', 14: 'okiennice',
               15: 'szerokie_okno', 16: 'schody_krecone', 17: 'naroznik_dachu', 18: 'szczyt_dachu',
               19: 'trojkatny_fundament', 20: 'trojkatna_podloga', 21: 'sciana_skosna', 22: 'trojkatny_dach',
               23: 'sciana_trojkatna', 24: 'schodki', 25: 'balkon', 26: 'wysoki_mur', 27: 'filar',
               99: 'szerokie_okiennice'}   # 99: tylko przedmiot z warsztatu, nie kształt planu


def shape_cells(shape):
    """(x, y, z, rodzaj): full, slab, slab_top, door, trap (klapa leżąca), trap_up (okiennica)."""
    out = []
    if shape in (3, 4, 5, 10, 12, 15):
        h = 1 if shape == 10 else 3
        for x in range(3):
            for y in range(h):
                if shape == 4 and (x, y) == (1, 1):
                    continue
                if shape == 5 and x == 1 and y <= 1:
                    continue
                if shape == 15 and y == 1 and x >= 1:
                    continue
                kind = 'gate' if shape == 12 and y <= 1 else 'full'
                out.append((x, y, 0, kind))
    elif shape == 11:
        # dwa skrzydła bez boków, nad nimi dwa bloki do wysokości ściany
        out = [(0, 0, 0, 'door'), (1, 0, 0, 'door'), (0, 2, 0, 'full'), (1, 2, 0, 'full')]
    elif shape == 6:
        out = [(x, 0, z, 'full') for x in range(3) for z in range(3)]
    elif shape == 7:
        out = [(x, 0, z, 'full') for x in range(3) for z in range(3)]
    elif shape == 13:
        out = [(x, 0, z, 'trap' if (x, z) == (1, 1) else 'full') for x in range(3) for z in range(3)]
    elif shape in (8, 17, 18):
        # stopnie po pół bloku na pełnych blokach (PieceShapes.roof): niski brzeg to pełny blok
        for x in range(3):
            for z in range(3):
                halves = 2 + (z if shape == 8 else min(x, z) if shape == 17 else 2 * int(z == 1))
                out += [(x, y, z, 'full') for y in range(halves // 2)]
                if halves % 2:
                    out.append((x, halves // 2, z, 'slab'))
    elif shape == 16:
        ring = [(0, 0), (0, 1), (0, 2), (1, 2), (2, 2), (2, 1), (2, 0), (1, 0)]
        out = [(x, k // 2, z, 'slab_top' if k % 2 else 'slab') for k, (x, z) in enumerate(ring)]
        out += [(1, y, 1, 'full') for y in range(4)]
    elif shape == 9:
        for x in range(3):
            for d in range(3):
                out.append((x, d, d, 'stair'))   # bloki schodów: 3 w głąb, 3 w górę
    elif shape == 24:
        out = [(x, 0, 0, 'stair') for x in range(3)]
    elif shape == 25:
        out = [(x, 0, z, 'full') for x in range(3) for z in range(2) if (x, z) != (1, 1)]  # otwór przy ścianie
    elif shape == 26:
        out = [(x, y, 0, 'full') for x in range(3) for y in range(5)]
    elif shape == 27:
        out = [(0, y, 0, 'full') for y in range(3)]
    elif shape in (19, 20):
        # połowa kratki po przekątnej, skos do patrzącego
        out = [(x, 0, 2 - z, 'full') for x in range(3) for z in range(3) if x + z <= 2]
    elif shape == 21:
        out = [(k, y, k, 'full') for k in range(3) for y in range(3)]
    elif shape == 22:
        for x in range(3):
            for z in range(3):
                if x + z < 2:
                    continue
                halves = x + z
                out += [(2 - x, y, z, 'full') for y in range(halves // 2)]
                if halves % 2:
                    out.append((2 - x, halves // 2, z, 'slab'))
    elif shape == 23:
        out = [(2 - x, y, 0, 'full') for x in range(3) for y in range(x + 1)]
    elif shape == 14:
        out = [(0, 0, 0, 'trap_up')]
    elif shape == 99:
        out = [(0, 0, 0, 'trap_up'), (1, 0, 0, 'trap_up')]
    return out


def shape_icon_model(shape, tier):
    cells = shape_cells(shape)
    door_tier = tier if tier != 'p1' else 'p2'
    tex = {'b': 'axon:block/blok_bazowy/' + tier, 'particle': 'axon:block/blok_bazowy/' + tier,
           'd': 'axon:block/drzwi_bazowe/%s_bottom' % door_tier, 'dt': 'axon:block/drzwi_bazowe/%s_top' % door_tier,
           'k': 'axon:block/klapy_bazowe/' + door_tier, 'g': 'axon:block/krata_bramy/' + door_tier}
    panel = shape in (3, 4, 5, 10, 12, 15)   # ściana 3×3 wygląda jak jedna płyta (WallLook)
    if panel:
        for c in range(3):
            for r in range(3):
                tex['s%d%d' % (c, r)] = 'axon:block/blok_bazowy/sciana/%s_%d_%d' % (tier, c, r)
    sx = max(c[0] for c in cells) + 1
    sy = max(c[1] + (2 if c[3] == 'door' else 1) for c in cells)
    sz = max(c[2] for c in cells) + 1
    u = 16.0 / max(sx, sy, sz, 2 if shape == 14 else 1)
    ox, oy, oz = (16 - sx * u) / 2, (16 - sy * u) / 2, (16 - sz * u) / 2

    def box(x0, y0, z0, x1, y1, z1, texture, front=None):
        fr = [round(ox + x0 * u, 3), round(oy + y0 * u, 3), round(oz + z0 * u, 3)]
        to = [round(ox + x1 * u, 3), round(oy + y1 * u, 3), round(oz + z1 * u, 3)]
        faces = {f: {'uv': [0, 0, 16, 16], 'texture': '#' + texture} for f in FACES}
        if front:
            for f in ('north', 'south'):
                faces[f] = {'uv': [0, 0, 16, 16], 'texture': '#' + front}
        return {'from': fr, 'to': to, 'faces': faces}

    el = []
    t = 3 / 16
    for x, y, z, kind in cells:
        if kind == 'full':
            el.append(box(x, y, z, x + 1, y + 1, z + 1, 'b', 's%d%d' % (x, y) if panel else None))
        elif kind == 'slab':
            el.append(box(x, y, z, x + 1, y + 0.5, z + 1, 'b'))
        elif kind == 'stair':
            el.append(box(x, y, z, x + 1, y + 0.5, z + 1, 'b'))
            el.append(box(x, y + 0.5, z + 0.5, x + 1, y + 1, z + 1, 'b'))
        elif kind == 'slab_top':
            el.append(box(x, y + 0.5, z, x + 1, y + 1, z + 1, 'b'))
        elif kind == 'door':
            el.append(box(x, y, z + 0.5 - t / 2, x + 1, y + 1, z + 0.5 + t / 2, 'd'))
            el.append(box(x, y + 1, z + 0.5 - t / 2, x + 1, y + 2, z + 0.5 + t / 2, 'dt'))
        elif kind == 'trap':
            el.append(box(x, y + 1 - t, z, x + 1, y + 1, z + 1, 'k'))
        elif kind == 'gate':
            el.append(box(x, y, z + 0.5 - t / 2, x + 1, y + 1, z + 0.5 + t / 2, 'g'))
        elif kind == 'trap_up':
            el.append(box(x, y, z + 0.5 - t / 2, x + 1, y + 1, z + 0.5 + t / 2, 'k'))
    return {'textures': tex, 'elements': el, 'gui_light': 'side',
            'display': {'gui': {'rotation': [25, 225, 0], 'translation': [0, 0, 0], 'scale': [0.66, 0.66, 0.66]},
                        'fixed': {'scale': [0.5, 0.5, 0.5]}, 'ground': {'scale': [0.3, 0.3, 0.3]}}}


def shape_icon_files():
    files = {}
    for shape, name in SHAPE_ICONS.items():
        for tier in TIERS.values():
            key = 'ksztalt_%s_%s' % (name, tier)
            files['assets/axon/models/item/%s.json' % key] = j(shape_icon_model(shape, tier))
            files['assets/axon/items/%s.json' % key] = j({'model': {'type': 'minecraft:model', 'model': 'axon:item/' + key}})
    return files


# ------------------------------------------------------------------ podnoszona brama (AxonPlot GATE_CARRIERS)
# Furtka: zamknięta to krata z blachą, otwarta znika, a górny rząd (powered=true) pokazuje dół podniesionej kraty.
GATE_CARRIERS = {'p2': 'warped_fence_gate', 'p3': 'crimson_fence_gate', 'p4': 'bamboo_fence_gate', 'p5': 'cherry_fence_gate'}
GATE_COLORS = {'p2': (128, 131, 138), 'p3': (108, 128, 150), 'p4': (82, 98, 122), 'p5': (72, 66, 80)}


def tex_krata(name):
    """16×16: ciemna blacha, na niej pręty co 4 piksele i dwie poprzeczki z nitami. Kafelkuje się w obie strony."""
    base = GATE_COLORS[name]

    def tone(k):
        return tuple(max(0, min(255, int(c * k))) for c in base) + (255,)
    img = Image.new('RGBA', (16, 16), tone(0.42))
    d = ImageDraw.Draw(img)
    for x in (1, 5, 9, 13):
        d.line([(x, 0), (x, 15)], fill=tone(1.25))
        d.line([(x + 1, 0), (x + 1, 15)], fill=tone(0.8))
    for y in (3, 11):
        d.line([(0, y), (15, y)], fill=tone(1.1))
        d.line([(0, y + 1), (15, y + 1)], fill=tone(0.65))
        for x in (1, 5, 9, 13):
            d.point((x, y), fill=tone(1.6))
    return img


def gate_model(name, lifted):
    """Krata wzdłuż osi X. lifted=False: cały blok; True: tylko 4 piksele pod sufitem (dół podniesionej kraty)."""
    y0 = 12 if lifted else 0
    face = {'uv': [0, 16 - (16 - y0), 16, 16] if lifted else [0, 0, 16, 16], 'texture': '#t'}
    side = {'uv': [1, 0, 3, 16 - y0], 'texture': '#t'}
    cap = {'uv': [0, 0, 16, 2], 'texture': '#t'}
    return {'textures': {'t': 'axon:block/krata_bramy/' + name, 'particle': 'axon:block/krata_bramy/' + name},
            'elements': [{'from': [0, y0, 6.5], 'to': [16, 16, 9.5],
                          'faces': {'north': face, 'south': face, 'east': side, 'west': side, 'up': cap, 'down': cap}}]}


def gate_files():
    files = {}
    for name, carrier in GATE_CARRIERS.items():
        files['assets/axon/textures/block/krata_bramy/%s.png' % name] = png(tex_krata(name))
        files['assets/axon/models/block/krata_%s.json' % name] = j(gate_model(name, False))
        files['assets/axon/models/block/krata_%s_gora.json' % name] = j(gate_model(name, True))
        files['assets/axon/models/block/krata_%s_pusta.json' % name] = j(
            {'textures': {'particle': 'axon:block/krata_bramy/' + name}, 'elements': []})
        variants = {}
        for facing, y in (('south', 0), ('north', 0), ('east', 90), ('west', 90)):
            for is_open in (False, True):
                for top in (False, True):
                    v = {'model': 'axon:block/krata_%s%s' % (name, ('_gora' if top else '_pusta') if is_open else '')}
                    if y:
                        v['y'] = y
                    variants['facing=%s,open=%s,powered=%s' % (facing, str(is_open).lower(), str(top).lower())] = v
        files['assets/minecraft/blockstates/%s.json' % carrier] = j({'variants': variants})
    return files


# ------------------------------------------------------------------ zamek na kod (AxonPlot CodeLocks)
def tex_zamek():
    """Klawiatura 16×16: ciemna obudowa, wyświetlacz z diodą i 3×4 przyciski."""
    img = Image.new('RGBA', (16, 16), (52, 56, 64, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 15, 15], outline=(30, 32, 38, 255))
    d.rectangle([2, 1, 13, 3], fill=(24, 40, 34, 255))           # wyświetlacz
    d.point((12, 2), fill=(90, 230, 120, 255))                     # dioda
    d.line([(3, 2), (9, 2)], fill=(60, 120, 90, 255))
    for row in range(4):
        for col in range(3):
            x, y = 3 + col * 4, 5 + row * 3
            d.rectangle([x, y, x + 2, y + 1], fill=(196, 200, 208, 255))
            d.point((x + 2, y + 1), fill=(120, 124, 132, 255))
    return img


def zamek_model():
    body = {'uv': [0, 0, 1, 1], 'texture': '#t'}
    front = {'uv': [0, 0, 16, 16], 'texture': '#t'}
    return {
        'textures': {'t': 'axon:item/zamek_kod', 'particle': 'axon:item/zamek_kod'},
        'elements': [{'from': [3, 1, 7], 'to': [13, 15, 9],
                      'faces': {'north': front, 'south': front, 'east': body, 'west': body, 'up': body, 'down': body}}],
        'display': {
            'gui': {'rotation': [15, 200, 0], 'scale': [1.0, 1.0, 1.0]},
            'ground': {'translation': [0, 2, 0], 'scale': [0.5, 0.5, 0.5]},
            'fixed': {'scale': [1.0, 1.0, 1.0]},
            'thirdperson_righthand': {'rotation': [0, 0, 0], 'translation': [0, 2, 1], 'scale': [0.5, 0.5, 0.5]},
            'firstperson_righthand': {'rotation': [0, 20, 0], 'translation': [1, 3, 1], 'scale': [0.6, 0.6, 0.6]},
        },
    }


def zamek_files():
    return {'assets/axon/textures/item/zamek_kod.png': png(tex_zamek()),
            'assets/axon/models/item/zamek_kod.json': j(zamek_model()),
            'assets/axon/items/zamek_kod.json': j({'model': {'type': 'minecraft:model', 'model': 'axon:item/zamek_kod'}})}


# ------------------------------------------------------------------ okienko handlowe (AxonPlot ShopManager)
# Lada z markizą na jeden blok; przód (północ modelu) patrzy na klienta.
def tex_okienko_drewno():
    rnd = random.Random(7)
    img = Image.new('RGBA', (16, 16), (156, 112, 64, 255))
    d = ImageDraw.Draw(img)
    for y in (3, 7, 11, 15):
        d.line([(0, y), (15, y)], fill=(108, 74, 40, 255))
    for x, y in ((4, 0), (12, 4), (7, 8), (2, 12)):
        d.line([(x, y), (x, y + 2)], fill=(124, 86, 48, 255))
    _noise(img, rnd, 7)
    return img


def tex_okienko_markiza():
    img = Image.new('RGBA', (16, 16), (232, 228, 216, 255))
    d = ImageDraw.Draw(img)
    for x in range(0, 16, 4):
        d.rectangle([x, 0, x + 1, 15], fill=(190, 56, 48, 255))
    _noise(img, random.Random(8), 5)
    return img


def tex_okienko_szyld():
    """Szyld 16×16: ciemna deska ze złotą monetą."""
    img = Image.new('RGBA', (16, 16), (58, 42, 30, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 15, 15], outline=(202, 160, 72, 255))
    d.ellipse([3, 3, 12, 12], fill=(244, 196, 52, 255), outline=(150, 108, 24, 255))
    d.rectangle([7, 5, 8, 10], fill=(150, 108, 24, 255))
    d.point((5, 5), fill=(255, 236, 150, 255))
    return img


def okienko_model():
    def box(fr, to, tex, front=None):
        dx, dy, dz = (to[i] - fr[i] for i in range(3))
        size = {'north': (dx, dy), 'south': (dx, dy), 'east': (dz, dy), 'west': (dz, dy), 'up': (dx, dz), 'down': (dx, dz)}
        faces = {f: {'uv': [0, 0, min(16, w), min(16, h)], 'texture': '#' + tex} for f, (w, h) in size.items()}
        if front:
            faces['north'] = {'uv': [0, 0, 16, 16], 'texture': '#' + front}
        return {'from': fr, 'to': to, 'faces': faces}

    el = [box([1, 0, 2], [15, 8, 14], 'd'),                 # skrzynia lady
          box([0, 8, 1], [16, 10, 15], 'd'),                # blat
          box([5, 1.5, 1.5], [11, 7.5, 2], 'd', 's'),       # szyld z monetą
          box([0.5, 10, 13], [2, 15, 14.5], 'd'),           # słupki z tyłu i z przodu
          box([14, 10, 13], [15.5, 15, 14.5], 'd'),
          box([0.5, 10, 1.5], [2, 14, 3], 'd'),
          box([14, 10, 1.5], [15.5, 14, 3], 'd'),
          box([-0.5, 14, -0.5], [16.5, 15.5, 8], 'm'),      # markiza: niższy przód, wyższy tył
          box([-0.5, 15, 8], [16.5, 16, 16], 'm'),
          box([-0.5, 12.75, -0.75], [16.5, 14, -0.25], 'm'),
          box([3, 10, 6], [7, 13, 10], 'd'),                # towar na blacie
          box([9, 10, 7], [13, 11.5, 11], 's')]
    return {
        'textures': {'d': 'axon:item/okienko_drewno', 'm': 'axon:item/okienko_markiza',
                     's': 'axon:item/okienko_szyld', 'particle': 'axon:item/okienko_drewno'},
        'elements': el,
        'gui_light': 'side',
        'display': {
            'gui': {'rotation': [30, 225, 0], 'scale': [0.6, 0.6, 0.6]},
            'ground': {'translation': [0, 2, 0], 'scale': [0.3, 0.3, 0.3]},
            'fixed': {'scale': [0.5, 0.5, 0.5]},
            'thirdperson_righthand': {'rotation': [75, 45, 0], 'translation': [0, 2.5, 0], 'scale': [0.35, 0.35, 0.35]},
            'firstperson_righthand': {'rotation': [0, 45, 0], 'translation': [0, 2, 0], 'scale': [0.35, 0.35, 0.35]},
        },
    }


def okienko_files():
    files = {'assets/axon/textures/item/okienko_%s.png' % n: png(fn()) for n, fn in
             (('drewno', tex_okienko_drewno), ('markiza', tex_okienko_markiza), ('szyld', tex_okienko_szyld))}
    files['assets/axon/models/item/okienko.json'] = j(okienko_model())
    files['assets/axon/items/okienko.json'] = j({'model': {'type': 'minecraft:model', 'model': 'axon:item/okienko'}})
    return files


# ------------------------------------------------------------------ wieżyczka (AxonPlot TurretManager)
# Stojak stoi, głowica to osobny ItemDisplay obracany w stronę celu; przód (północ modelu) = lufa.
def _metal(seed, base):
    img = Image.new('RGBA', (16, 16), base + (255,))
    _noise(img, random.Random(seed), 6)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 15, 15], outline=tuple(int(c * 0.72) for c in base) + (255,))
    for x, y in ((2, 2), (13, 2), (2, 13), (13, 13)):
        d.point((x, y), fill=tuple(min(255, int(c * 1.45)) for c in base) + (255,))
    return img


def tex_wiezyczka():
    soczewka = Image.new('RGBA', (16, 16), (200, 30, 30, 255))
    d = ImageDraw.Draw(soczewka)
    d.rectangle([0, 0, 15, 15], outline=(70, 10, 10, 255))
    d.rectangle([3, 3, 7, 7], fill=(255, 150, 140, 255))
    naboje = _metal(13, (96, 104, 62))
    d = ImageDraw.Draw(naboje)
    for x in (3, 7, 11):
        d.rectangle([x, 4, x + 1, 11], fill=(222, 178, 70, 255))
        d.point((x, 4), fill=(250, 220, 130, 255))
    return {'stal': _metal(11, (86, 92, 102)), 'ciemna': _metal(12, (46, 50, 58)), 'naboje': naboje, 'soczewka': soczewka}


def _turret_box(fr, to, tex):
    dx, dy, dz = (to[i] - fr[i] for i in range(3))
    size = {'north': (dx, dy), 'south': (dx, dy), 'east': (dz, dy), 'west': (dz, dy), 'up': (dx, dz), 'down': (dx, dz)}
    return {'from': fr, 'to': to,
            'faces': {f: {'uv': [0, 0, min(16, w), min(16, h)], 'texture': '#' + tex} for f, (w, h) in size.items()}}


def _turned(box, axis, angle, origin):
    box['rotation'] = {'angle': angle, 'axis': axis, 'origin': origin}
    return box


def _turret_stojak():
    """Czworonóg: cztery skośne nogi ze stopami i słupek, na którym siedzą widełki (wierzch na y = 12)."""
    out = [_turret_box([6.5, 6, 6.5], [9.5, 11, 9.5], 'stal'), _turret_box([5, 11, 5], [11, 12, 11], 'ciemna')]
    for axis, angle, fr, to in (('z', 45, [7, -1.9, 7], [9, 8, 9]), ('z', -45, [7, -1.9, 7], [9, 8, 9]),
                                ('x', 45, [7, -1.9, 7], [9, 8, 9]), ('x', -45, [7, -1.9, 7], [9, 8, 9])):
        out.append(_turned(_turret_box(fr, to, 'stal'), axis, angle, [8, 8, 8]))
    for x, z in ((0, 6.5), (13, 6.5), (6.5, 0), (6.5, 13)):
        out.append(_turret_box([x, 0, z], [x + 3, 1, z + 3], 'ciemna'))
    return out


# Widełki (obracają się w poziomie). Oś pochylania broni leży na y = 12, czyli 1/4 bloku nad bytem głowicy;
# ramiona stoją na x = ±3 od środka, pod bronią jest 6/16 bloku miejsca na magazynek i chwyt.


def _turret_glowica(dy=0, z_bronia=False):
    parts = [([3, 4, 5], [13, 6, 11], 'ciemna'),             # obrotnica (z dwóch płyt, prawie okrągła)
             ([5, 4, 3], [11, 6, 13], 'ciemna'),
             ([4, 6, 6], [12, 7, 10], 'stal'),               # mostek widełek
             ([4, 7, 6.5], [5, 13, 9.5], 'stal'),            # ramię lewe
             ([11, 7, 6.5], [12, 13, 9.5], 'stal'),          # ramię prawe
             ([3.2, 11, 7], [4, 13, 9], 'ciemna'),           # śruba osi
             ([6, 6, 10], [10, 8, 13], 'stal'),              # silnik obrotu
             ([12, 6, 6], [15, 10, 10.5], 'naboje'),         # skrzynka z amunicją (nisko, broni nie zasłania)
             ([3.5, 6, 3.5], [6, 8.5, 6], 'ciemna'),         # czujnik
             ([4.1, 6.6, 2.9], [5.4, 7.9, 3.5], 'soczewka')]
    if not z_bronia:                                         # puste uchwyty czekają na broń
        parts += [([5, 11, 7], [6.5, 13, 9], 'ciemna'), ([9.5, 11, 7], [11, 13, 9], 'ciemna')]
    return [_turret_box([f[0], f[1] + dy, f[2]], [t[0], t[1] + dy, t[2]], tex) for f, t, tex in parts]


def _turret_uchwyt(hw):
    """Szczęki ściskające broń o połówce szerokości hw, czop do lewego ramienia i taśma ze skrzynki.
    Środek modelu (8, 8, 8) to oś pochylania, więc te części pochylają się razem z bronią."""
    out = [_turret_box([8 - hw - 0.8, 6.5, 6.5], [8 - hw, 9.5, 9.5], 'ciemna'),
           _turret_box([8 + hw, 6.5, 6.5], [8 + hw + 0.8, 9.5, 9.5], 'ciemna')]
    if hw + 0.8 < 3:
        out.append(_turret_box([5, 7.25, 7.25], [8 - hw - 0.8, 8.75, 8.75], 'stal'))
    # taśma: od broni nad prawym ramieniem i w dół do skrzynki
    out.append(_turret_box([min(8 + hw + 0.8, 12.3), 7.3, 7.2], [13.8, 8.5, 8.8], 'naboje'))
    out.append(_turret_box([12.4, 6, 7.2], [13.8, 7.3, 8.8], 'naboje'))
    return out


def wiezyczka_model(elements, gui_scale, gui_shift):
    return {
        'textures': {n: 'axon:item/wiezyczka_' + n for n in ('stal', 'ciemna', 'naboje', 'soczewka')}
        | {'particle': 'axon:item/wiezyczka_stal'},
        'elements': elements,
        'gui_light': 'side',
        'display': {
            'gui': {'rotation': [30, 45, 0], 'translation': [0, gui_shift, 0], 'scale': [gui_scale] * 3},
            'ground': {'translation': [0, 2, 0], 'scale': [0.3, 0.3, 0.3]},
            'fixed': {'scale': [0.5, 0.5, 0.5]},
            'thirdperson_righthand': {'rotation': [75, 45, 0], 'translation': [0, 2.5, 0], 'scale': [0.35, 0.35, 0.35]},
            'firstperson_righthand': {'rotation': [0, 45, 0], 'translation': [0, 1, 0], 'scale': [0.35, 0.35, 0.35]},
        },
    }


def tex_schemat_wiezyczki():
    """Plan budowy z pieczątką wieżyczki."""
    img = tex_plan().convert('RGBA')
    w, h = img.size
    k = w / 16.0
    d = ImageDraw.Draw(img)

    def r(x0, y0, x1, y1, fill):
        d.rectangle([int(x0 * k), int(y0 * k), int(x1 * k) - 1, int(y1 * k) - 1], fill=fill)

    r(7, 8, 16, 16, (196, 60, 52, 255))
    ink = (250, 250, 250, 255)
    r(11, 10, 14, 13, ink)          # głowica
    r(8, 11, 11, 12, ink)           # lufa
    r(12, 13, 13, 14, ink)          # stojak
    r(11, 14, 14, 15, ink)
    return img


def wiezyczka_files():
    files = {'assets/axon/textures/item/wiezyczka_%s.png' % n: png(img) for n, img in tex_wiezyczka().items()}
    for name, model in (('wiezyczka_stojak', wiezyczka_model(_turret_stojak(), 0.6, 0)),
                        ('wiezyczka_glowica', wiezyczka_model(_turret_glowica(), 0.6, 0)),
                        ('wiezyczka_glowica_bez_lufy', wiezyczka_model(_turret_glowica(z_bronia=True), 0.6, 0)),
                        ('wiezyczka', wiezyczka_model(_turret_stojak() + _turret_glowica(8), 0.5, -1.5))):
        files['assets/axon/models/item/%s.json' % name] = j(model)
        files['assets/axon/items/%s.json' % name] = j({'model': {'type': 'minecraft:model', 'model': 'axon:item/' + name}})
    files['assets/axon/textures/item/schemat_wiezyczka.png'] = png(tex_schemat_wiezyczki())
    files['assets/axon/models/item/schemat_wiezyczka.json'] = j(
        {'parent': 'minecraft:item/generated', 'textures': {'layer0': 'axon:item/schemat_wiezyczka'}})
    files['assets/axon/items/schemat_wiezyczka.json'] = j(
        {'model': {'type': 'minecraft:model', 'model': 'axon:item/schemat_wiezyczka'}})
    return files


# ------------------------------------------------------------------ broń na wieżyczce
# AxonPlot wkłada w widełki kopię włożonej broni z item_model axon:wiezyczka_bron (ItemDisplay, HEAD).
# Definicję buduje się z axon:bron, który już jest w paczce: te same skiny i dodatki, ale bez celowania
# i klawiszy gracza. Każdy model dostaje owijkę z display „head”, a do broni dochodzi uchwyt i podajnik.
TURRET_GUN_MIN, TURRET_GUN_MAX = 9.0, 19.0      # długość broni na wieżyczce w 1/16 bloku


def _pack_model(zin, names, ref):
    ns, path = ref.split(':', 1) if ':' in ref else ('minecraft', ref)
    name = 'assets/%s/models/%s.json' % (ns, path)
    return json.loads(zin.read(name)) if name in names else None


def _resolve_model(zin, names, ref):
    """Elementy i display po przejściu łańcucha „parent” (dziecko wygrywa)."""
    elements, display = None, {}
    while ref:
        m = _pack_model(zin, names, ref)
        if m is None:
            break
        if elements is None and 'elements' in m:
            elements = m['elements']
        for k, v in m.get('display', {}).items():
            display.setdefault(k, v)
        ref = m.get('parent')
    return elements, display


def _first_model(node):
    """Model bez dodatków i bez celowania (wszystkie warunki „fałsz”)."""
    t = node['type'].split(':')[-1]
    if t == 'condition':
        return _first_model(node['on_false'])
    if t == 'composite':
        return _first_model(node['models'][0])
    return node.get('model') if t == 'model' else None


def _element_corners(e):
    """Rogi elementu razem z jego obrotem (skośne chwyty i kolby)."""
    rot = e.get('rotation') or {}
    angle = math.radians(rot.get('angle', 0))
    axis = 'xyz'.index(rot.get('axis', 'y'))
    origin = rot.get('origin', [8, 8, 8])
    a, b = (axis + 1) % 3, (axis + 2) % 3
    out = []
    for n in range(8):
        p = [e['from' if n >> i & 1 == 0 else 'to'][i] for i in range(3)]
        if angle:
            u, v = p[a] - origin[a], p[b] - origin[b]
            p[a] = origin[a] + u * math.cos(angle) - v * math.sin(angle)
            p[b] = origin[b] + u * math.sin(angle) + v * math.cos(angle)
        out.append(p)
    return out


def turret_gun_transform(elements, display):
    """Display „head” tak, żeby broń siedziała w widełkach: lufa w przód (-Z), oś lufy na osi pochylania,
    środek ciężkości nad słupkiem. Zwraca też połówkę szerokości broni w miejscu uchwytu.
    Kierunek lufy w modelu mówi obrót w trzeciej osobie: ±90° = lufa wzdłuż ±X, inaczej wzdłuż -Z."""
    boxes = [_element_corners(e) for e in elements]
    lo = [min(p[i] for c in boxes for p in c) for i in range(3)]
    hi = [max(p[i] for c in boxes for p in c) for i in range(3)]
    ext = [hi[i] - lo[i] for i in range(3)]
    yaw = (display.get('thirdperson_righthand') or {}).get('rotation', [0, 0, 0])[1]
    if abs(abs(yaw) - 90) < 30:
        axis, turn = 0, 90 if yaw > 0 else -90
    elif ext[0] > ext[2] and ext[0] >= ext[1]:
        axis, turn = 0, -90
    else:
        axis, turn = 2, 0
    length = max(ext[axis], 0.9 * ext[1])
    target = min(TURRET_GUN_MAX, max(TURRET_GUN_MIN, length * 1.1))
    scale = round(min(4.0, target / length), 3)
    s, co = {90: (1, 0), -90: (-1, 0), 0: (0, 1)}[turn]

    def place(p):
        x, y, z = (p[0] - 8) * scale, (p[1] - 8) * scale, (p[2] - 8) * scale
        return (co * x + s * z, y, -s * x + co * z)

    parts = []
    for element, corners in zip(elements, boxes):
        placed = [place(p) for p in corners]
        size = [abs(element['to'][i] - element['from'][i]) for i in range(3)]
        volume = max(0.05, size[0]) * max(0.05, size[1]) * max(0.05, size[2])
        parts.append((volume, [min(p[i] for p in placed) for i in range(3)],
                      [max(p[i] for p in placed) for i in range(3)]))

    def mean(chosen, i):
        return sum(v * (a[i] + b[i]) / 2 for v, a, b in chosen) / sum(v for v, _, _ in chosen)

    front = min(a[2] for _, a, _ in parts)
    bore = mean([p for p in parts if p[1][2] <= front + 1.5], 1)      # oś lufy przy wylocie
    weight = mean(parts, 2)
    side = (min(a[0] for _, a, _ in parts) + max(b[0] for _, _, b in parts)) / 2
    held = [p for p in parts if p[1][2] < weight + 1.5 and p[2][2] > weight - 1.5
            and p[1][1] < bore + 1.5 and p[2][1] > bore - 1.5] or parts
    half = max(max(abs(a[0] - side), abs(b[0] - side)) for _, a, b in held)
    half = max(0.5, min(4.0, round(half * 2) / 2))
    shift = [round(max(-80, min(80, -v)), 2) for v in (side, bore, weight)]
    return {'rotation': [0, turn, 0], 'translation': shift, 'scale': [scale] * 3}, half


def turret_gun_files(zin):
    names = set(zin.namelist())
    if 'assets/axon/items/bron.json' not in names:
        return {}
    files, transforms = {}, {}

    def wrapper(ref, xf):
        key = hashlib.md5((ref + json.dumps(xf, sort_keys=True)).encode()).hexdigest()[:12]
        files['assets/axon/models/wiezyczka_bron/%s.json' % key] = j({'parent': ref, 'display': {'head': xf}})
        return 'axon:wiezyczka_bron/' + key

    def holder(half):
        name = 'wiezyczka_uchwyt_%d' % round(half * 2)
        model = wiezyczka_model(_turret_uchwyt(half), 0.6, 0)
        del model['display']                        # bez „head”: stoi dokładnie na osi pochylania
        files['assets/axon/models/item/%s.json' % name] = j(model)
        return {'type': 'minecraft:model', 'model': 'axon:item/' + name}

    def walk(node, xf):
        t = node['type'].split(':')[-1]
        if t == 'condition':
            prop = node['property'].split(':')[-1]
            # bez klawiszy patrzącego i bez flag trybu sterowania (0, 1): zostają same dodatki
            if prop == 'keybind_down' or (prop == 'custom_model_data' and node.get('index', 0) < 2):
                return walk(node['on_false'], xf)
            a, b = walk(node['on_true'], xf), walk(node['on_false'], xf)
            return a if a == b else dict(node, on_true=a, on_false=b)
        if t == 'range_dispatch':
            entries = []
            for e in node['entries']:
                threshold = e['threshold']
                if threshold not in transforms:
                    elements, display = _resolve_model(zin, names, _first_model(e['model']))
                    transforms[threshold] = turret_gun_transform(elements, display) if elements else (None, None)
                xf_gun, half = transforms[threshold]
                model = walk(e['model'], xf_gun)
                if xf_gun is not None:
                    model = {'type': 'minecraft:composite', 'models': [model, holder(half)]}
                entries.append(dict(e, model=model))
            out = dict(node, entries=entries)
            if 'fallback' in node:
                out['fallback'] = walk(node['fallback'], None)
            return out
        if t == 'composite':
            return dict(node, models=[walk(m, xf) for m in node['models']])
        if t == 'model' and xf is not None:
            return dict(node, model=wrapper(node['model'], xf))
        return node

    root = json.loads(zin.read('assets/axon/items/bron.json'))
    files['assets/axon/items/wiezyczka_bron.json'] = json.dumps(
        dict(root, model=walk(root['model'], None)), separators=(',', ':')).encode()
    return files


def pliki():
    files = {'assets/minecraft/blockstates/mushroom_stem.json': j(blockstate())}
    for mask in range(64):
        if mask in TIERS or mask == 63 or mask in PANEL_MASKS:
            continue
        files['assets/axon/models/block/trzon/%d.json' % mask] = j(stem_model(mask))
    for name, fn in TEXTURES.items():
        tile = fn()
        files['assets/axon/textures/block/blok_bazowy/%s.png' % name] = png(tile)
        big = panel_image(name, tile)
        for row in range(3):
            for col in range(3):
                piece = big.crop((col * 32, (2 - row) * 32, col * 32 + 32, (2 - row) * 32 + 32))
                files['assets/axon/textures/block/blok_bazowy/sciana/%s_%d_%d.png' % (name, col, row)] = png(piece)
                files['assets/axon/models/block/sciana/%s_%d_%d.json' % (name, col, row)] = j(panel_model(name, col, row))
        files['assets/axon/models/block/blok_%s.json' % name] = j(
            {'parent': 'minecraft:block/cube_all', 'textures': {'all': 'axon:block/blok_bazowy/' + name}})
        files['assets/axon/items/blok_%s.json' % name] = j(
            {'model': {'type': 'minecraft:model', 'model': 'axon:block/blok_' + name}})
    for name, carrier in SLAB_CARRIERS.items():
        tex = 'axon:block/blok_bazowy/' + name
        t = {'bottom': tex, 'top': tex, 'side': tex}
        files['assets/minecraft/blockstates/%s.json' % carrier] = j(slab_blockstate(name))
        files['assets/axon/models/block/polblok_%s.json' % name] = j({'parent': 'minecraft:block/slab', 'textures': t})
        files['assets/axon/models/block/polblok_%s_top.json' % name] = j({'parent': 'minecraft:block/slab_top', 'textures': t})
        files['assets/axon/items/polblok_%s.json' % name] = j(
            {'model': {'type': 'minecraft:model', 'model': 'axon:block/polblok_' + name}})
    for name, carrier in STAIRS_CARRIERS.items():
        tex = 'axon:block/blok_bazowy/' + name
        t = {'bottom': tex, 'top': tex, 'side': tex}
        files['assets/minecraft/blockstates/%s.json' % carrier] = j(stairs_blockstate(name))
        for part, parent in (('', 'stairs'), ('_inner', 'inner_stairs'), ('_outer', 'outer_stairs')):
            files['assets/axon/models/block/schody_%s%s.json' % (name, part)] = j(
                {'parent': 'minecraft:block/' + parent, 'textures': t})
    for name, carrier in DOOR_CARRIERS.items():
        top, bottom = DOORS[name]()
        files['assets/axon/textures/block/drzwi_bazowe/%s_top.png' % name] = png(top)
        files['assets/axon/textures/block/drzwi_bazowe/%s_bottom.png' % name] = png(bottom)
        files['assets/axon/textures/item/drzwi_%s.png' % name] = png(door_icon(top, bottom))
        files['assets/minecraft/blockstates/%s.json' % carrier] = j(door_blockstate(name))
        t = {'top': 'axon:block/drzwi_bazowe/%s_top' % name, 'bottom': 'axon:block/drzwi_bazowe/%s_bottom' % name}
        for part in ('bottom', 'top'):
            for hinge in ('left', 'right'):
                for suffix in ('', '_open'):
                    files['assets/axon/models/block/drzwi_%s_%s_%s%s.json' % (name, part, hinge, suffix)] = j(
                        {'parent': 'minecraft:block/door_%s_%s%s' % (part, hinge, suffix), 'textures': t})
        files['assets/axon/models/item/drzwi_%s.json' % name] = j(
            {'parent': 'minecraft:item/generated', 'textures': {'layer0': 'axon:item/drzwi_' + name}})
        files['assets/axon/items/drzwi_%s.json' % name] = j(
            {'model': {'type': 'minecraft:model', 'model': 'axon:item/drzwi_' + name}})
    for name, carrier in TRAPDOOR_CARRIERS.items():
        top, bottom = DOORS[name]()
        tex = bottom.resize((32, 32), Image.LANCZOS) if bottom.size != (32, 32) else bottom
        files['assets/axon/textures/block/klapy_bazowe/%s.png' % name] = png(tex)
        files['assets/minecraft/blockstates/%s.json' % carrier] = j(trapdoor_blockstate(name))
        t = {'texture': 'axon:block/klapy_bazowe/' + name}
        for part in ('bottom', 'top', 'open'):
            files['assets/axon/models/block/klapa_%s_%s.json' % (name, part)] = j(
                {'parent': 'minecraft:block/template_orientable_trapdoor_' + part, 'textures': t})
    for lvl, col in ((4, (120, 150, 190, 255)), (5, (232, 150, 60, 255))):
        img = tex_plan().convert('RGBA')
        d = ImageDraw.Draw(img)
        w, h = img.size
        r = max(3, w // 5)
        d.ellipse([w - r * 2 - 1, h - r * 2 - 1, w - 2, h - 2], fill=col, outline=(40, 40, 46, 255))   # pieczątka poziomu
        k = max(1, w // 16)
        n = lvl - 3                                                                                       # 1 albo 2 kreski: P4, P5
        cx = w - r - 2
        for i in range(n):
            x = cx - (n * k + (n - 1) * k) // 2 + i * 2 * k
            d.rectangle([x, h - r - r // 2 - 1, x + k, h - r // 2 - 2], fill=(250, 250, 250, 255))
        name = 'schemat_p%d' % lvl
        files['assets/axon/textures/item/%s.png' % name] = png(img)
        files['assets/axon/models/item/%s.json' % name] = j(
            {'parent': 'minecraft:item/generated', 'textures': {'layer0': 'axon:item/' + name}})
        files['assets/axon/items/%s.json' % name] = j(
            {'model': {'type': 'minecraft:model', 'model': 'axon:item/' + name}})
    files['assets/axon/textures/item/plan_budowy.png'] = png(tex_plan())
    files['assets/axon/models/item/plan_budowy.json'] = j(
        {'parent': 'minecraft:item/generated', 'textures': {'layer0': 'axon:item/plan_budowy'}})
    files['assets/axon/items/plan_budowy.json'] = j(
        {'model': {'type': 'minecraft:model', 'model': 'axon:item/plan_budowy'}})
    files['assets/axon/textures/item/mlotek_budowlany.png'] = png(tex_mlotek())
    files['assets/axon/models/item/mlotek_budowlany.json'] = j(hammer_model())
    files['assets/axon/items/mlotek_budowlany.json'] = j(
        {'model': {'type': 'minecraft:model', 'model': 'axon:item/mlotek_budowlany'}})
    files.update(hud_files())
    files.update(shape_icon_files())
    files.update(zamek_files())
    files.update(okienko_files())
    files.update(wiezyczka_files())
    files.update(gate_files())
    return files


# ------------------------------------------------------------------ pasek narzędzi (plan, młotek)
# Czcionka axon:narzedzia_hud dla ToolHud w AxonPlot: panel jak okienko amunicji przy broni.
HUD_SPACE_ZERO = 0xE200
HUD_SPACE_RANGE = 512
HUD_H = 24
HUD_ASCENT = 15


def _hud_mark(img, x, row_top):
    """Piksel z alfą 1 w ostatniej kolumnie: stały advance glifu (gra liczy go z najdalszej kolumny)."""
    img.putpixel((x, row_top + HUD_H // 2), (0, 0, 0, 1))


def _hud_layers(width):
    """Trzy warstwy (ciało, nagłówek, akcent) dla kawałka panelu o danej szerokości.
    kind: 'L' lewa krawędź, 'M' kafel, 'R' prawa krawędź."""
    out = {}
    for kind in ('L', 'M', 'R'):
        full = Image.new('RGBA', (width * 2 if kind != 'M' else width, HUD_H), (0, 0, 0, 0))
        rows = []
        for layer in ('body', 'head', 'acc'):
            img = Image.new('RGBA', full.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(img)
            w = img.width
            if layer in ('body', 'head'):
                mask = Image.new('L', img.size, 0)
                md = ImageDraw.Draw(mask)
                if kind == 'M':
                    md.rectangle((0, 0, w - 1, HUD_H - 1), fill=230)
                else:
                    md.rounded_rectangle((0, 0, w - 1, HUD_H - 1), radius=4, fill=230)
                clip = Image.new('L', img.size, 0)
                ImageDraw.Draw(clip).rectangle((0, 6, w - 1, HUD_H - 1) if layer == 'body' else (0, 0, w - 1, 5), fill=255)
                from PIL import ImageChops
                mask = ImageChops.multiply(mask, clip)
                img.paste((255, 255, 255, 255), (0, 0), mask)
            else:
                if kind == 'M':
                    d.line((0, 5, w - 1, 5), fill=(255, 255, 255, 204))
                else:
                    d.line((3, 5, w - 5, 5), fill=(255, 255, 255, 204))
                    d.rectangle((1, 6, 2, 17), fill=(255, 255, 255, 255))
            if kind == 'L':
                img = img.crop((0, 0, width, HUD_H))
            elif kind == 'R':
                img = img.crop((width, 0, 2 * width, HUD_H))
            rows.append(img)
        out[kind] = rows
    return out


def _hud_icons():
    img = Image.new('RGBA', (9, 9 * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    W = (255, 255, 255, 255)
    # młotek: obuch i trzonek
    d.rectangle((1, 0, 7, 2), fill=W)
    d.rectangle((3, 3, 5, 3), fill=W)
    d.rectangle((4, 3, 4, 8), fill=W)
    # plan: kartka z narożnikiem i kreskami
    o = 9
    d.rectangle((1, o, 7, o + 8), outline=W)
    d.line((3, o + 3, 5, o + 3), fill=W)
    d.line((3, o + 5, 5, o + 5), fill=W)
    d.rectangle((2, o + 2, 2, o + 6), fill=W)
    # ptaszek
    o = 18
    d.line((0, o + 4, 3, o + 7), fill=W)
    d.line((3, o + 7, 8, o + 1), fill=W)
    d.line((0, o + 5, 3, o + 8), fill=W)
    # krzyżyk
    o = 27
    d.line((1, o + 1, 7, o + 7), fill=W, width=2)
    d.line((7, o + 1, 1, o + 7), fill=W, width=2)
    for r in range(4):
        img.putpixel((8, r * 9 + 4), (0, 0, 0, 1)) if img.getpixel((8, r * 9 + 4))[3] == 0 else None
    return img


def hud_files():
    files = {}
    providers = [{'type': 'space', 'advances': {
        chr(HUD_SPACE_ZERO + i): i for i in range(-HUD_SPACE_RANGE, HUD_SPACE_RANGE + 1)}}]
    caps = _hud_layers(6)
    tiles = _hud_layers(16)
    cap_img = Image.new('RGBA', (6, HUD_H * 6), (0, 0, 0, 0))
    order = [('L', 0), ('R', 0), ('L', 1), ('R', 1), ('L', 2), ('R', 2)]
    for i, (k, layer) in enumerate(order):
        cap_img.alpha_composite(caps[k][layer], (0, i * HUD_H))
        _hud_mark(cap_img, 5, i * HUD_H) if cap_img.getpixel((5, i * HUD_H + HUD_H // 2))[3] == 0 else None
    tile_img = Image.new('RGBA', (16, HUD_H * 3), (0, 0, 0, 0))
    for layer in range(3):
        tile_img.alpha_composite(tiles['M'][layer], (0, layer * HUD_H))
        _hud_mark(tile_img, 15, layer * HUD_H) if tile_img.getpixel((15, layer * HUD_H + HUD_H // 2))[3] == 0 else None
    # znaki: ciało L M R = E500..E502, nagłówek E503..E505, akcent E506..E508
    files['assets/axon/textures/font/narzedzia_hud_krawedzie.png'] = png(cap_img)
    files['assets/axon/textures/font/narzedzia_hud_kafle.png'] = png(tile_img)
    providers.append({'type': 'bitmap', 'file': 'axon:font/narzedzia_hud_krawedzie.png', 'height': HUD_H,
                      'ascent': HUD_ASCENT, 'chars': [chr(0xE500), chr(0xE502), chr(0xE503), chr(0xE505),
                                                       chr(0xE506), chr(0xE508)]})
    providers.append({'type': 'bitmap', 'file': 'axon:font/narzedzia_hud_kafle.png', 'height': HUD_H,
                      'ascent': HUD_ASCENT, 'chars': [chr(0xE501), chr(0xE504), chr(0xE507)]})
    div = Image.new('RGBA', (1, 10), (255, 255, 255, 255))
    files['assets/axon/textures/font/narzedzia_hud_kreska.png'] = png(div)
    providers.append({'type': 'bitmap', 'file': 'axon:font/narzedzia_hud_kreska.png', 'height': 10,
                      'ascent': 8, 'chars': [chr(0xE509)]})
    files['assets/axon/textures/font/narzedzia_hud_ikony.png'] = png(_hud_icons())
    providers.append({'type': 'bitmap', 'file': 'axon:font/narzedzia_hud_ikony.png', 'height': 9,
                      'ascent': 8, 'chars': [chr(0xE510), chr(0xE511), chr(0xE512), chr(0xE513)]})
    files['assets/axon/font/narzedzia_hud.json'] = j({'providers': providers})
    return files


def patch(path):
    files = pliki()
    tmp = path + '.tmp'
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        files.update(turret_gun_files(zin))
        for i in zin.infolist():
            if i.filename not in files and not i.filename.startswith(('assets/axon/models/block/trzon/',
                                                                      'assets/axon/models/wiezyczka_bron/')):
                zout.writestr(i, zin.read(i.filename))
        for fn, data in sorted(files.items()):
            zi = zipfile.ZipInfo(fn, date_time=(2026, 12, 18, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            zout.writestr(zi, data)
    os.replace(tmp, path)
    print('gen_bloki_bazowe: %s, %d plików' % (os.path.basename(path), len(files)))


def _iso_cube(tex, size):
    """Kostka w rzucie izometrycznym (góra, lewa i prawa ściana z cieniowaniem jak w grze)."""
    t = tex.resize((size, size), Image.NEAREST)
    h = size // 2
    out = Image.new('RGBA', (2 * size, 2 * size), (0, 0, 0, 0))

    def shade(img, k):
        px = img.copy()
        r, g, b, a = px.split()
        r, g, b = (c.point(lambda v: int(v * k)) for c in (r, g, b))
        return Image.merge('RGBA', (r, g, b, a))

    # lewa ściana: x' = x, y' = y + x/2
    left = shade(t, 0.8).transform((size, size + h), Image.AFFINE, (1, 0, 0, -0.5, 1, 0), Image.NEAREST)
    out.alpha_composite(left, (0, h))
    # prawa ściana: x' = x, y' = y - x/2 + h
    right = shade(t, 0.62).transform((size, size + h), Image.AFFINE, (1, 0, 0, 0.5, 1, -h), Image.NEAREST)
    out.alpha_composite(right, (size, h))
    # góra: romb
    top = t.rotate(45, expand=True, resample=Image.NEAREST).resize((2 * size, size), Image.NEAREST)
    out.alpha_composite(top, (0, 0))
    return out


def podglad(path):
    """Podgląd: każdy poziom jako kostka (rzut izometryczny) i ściana 3×3, żeby było widać kafelkowanie."""
    names = ('p1', 'p2', 'p3', 'p4', 'p5')
    size = 96
    wall = 3 * 64
    cell = max(2 * size, wall) + 24
    img = Image.new('RGBA', (len(names) * cell + 24, 2 * size + wall + 56), (36, 38, 44, 255))
    for i, n in enumerate(names):
        t = TEXTURES[n]()
        x = 24 + i * cell
        img.alpha_composite(_iso_cube(t, size), (x + (cell - 24 - 2 * size) // 2, 16))
        tile = t.resize((64, 64), Image.NEAREST)
        for gy in range(3):
            for gx in range(3):
                img.alpha_composite(tile, (x + (cell - 24 - wall) // 2 + gx * 64, 2 * size + 40 + gy * 64))
    img.convert('RGB').save(path)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--podglad':
        podglad(os.path.join(ROOT, 'podglady', 'bloki-bazowe.png'))
    else:
        for p in sys.argv[1:]:
            patch(p)
