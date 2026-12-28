#!/usr/bin/env python3
"""Śpiwór AxonPlot: czerwone łóżko z Minecrafta jako polówka ze śpiworem.

Śpiwór na serwerze to zwykły blok `red_bed` (AxonPlot ustawia na nim punkt odrodzenia, więc to musi zostać
prawdziwe łóżko). Gra rysuje łóżko na stałe jako materac 16×32 na czterech nóżkach i paczka nie może tego
kształtu schować ani zmienić, tylko przemalować. Dlatego:

- `textures/entity/bed/red.png`: kształt łóżka z gry przemalowany na polówkę (stalowa rama z rdzą,
  oliwkowe płótno, ciemne nóżki),
- `blockstates/red_bed.json` + `axon:block/spiwor_glowa` / `spiwor_nogi`: na płótno polówki dochodzi model
  śpiwora (zrolowana poduszka, wywinięty kołnierz, pikowany oliwkowy śpiwór z suwakiem, zaokrąglony koniec).
  Od 1.21.4 gra rysuje model bloku łóżka razem z łóżkiem (wcześniej tylko łóżko, wtedy widać samą polówkę),
- `items/red_bed.json` + `axon:block/spiwor_rolka`: w ekwipunku i w ręku śpiwór zwinięty w rulon z paskami
  (1.21.4+; starsze wersje pokazują przemalowaną polówkę).

Zmienia się każde czerwone łóżko; łóżka w strukturach AXON-Structure i tak zamienia na `axon:lozko`.
Tekstury modelu są w `axon:block/`, bo model zwykłego bloku może brać tekstury tylko z atlasu bloków.

Użycie: python3 zrodla/gen_spiwor.py plik.zip [...] (build_pack.py i buduj_1_21_11.py wołają patch()).
"""
import io
import json
import os
import random
import sys
import zipfile

from PIL import Image, ImageDraw

BED = 'assets/minecraft/textures/entity/bed/red.png'
TEX = 'assets/axon/textures/block/spiwor.png'
TEX_POD = 'assets/axon/textures/block/spiwor_poduszka.png'
REF = 'axon:block/spiwor'
REF_POD = 'axon:block/spiwor_poduszka'

OLIWKA = (92, 100, 62)
OLIWKA_JASNA = (118, 126, 80)
PODSZEWKA = (58, 44, 34)
RAMA = (88, 94, 90)
RDZA = (124, 70, 38)
PLOTNO = (104, 98, 70)
SUWAK = (40, 40, 38)


def _szum(im, box, kolor, rozrzut, rnd):
    px = im.load()
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        for x in range(x0, x1):
            d = rnd.randint(-rozrzut, rozrzut)
            px[x, y] = tuple(max(0, min(255, c + d)) for c in kolor) + (255,)


def _plamy(im, box, kolor, ile, rnd, r):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = box
    for _ in range(ile):
        x, y = rnd.randint(x0, x1 - 1), rnd.randint(y0, y1 - 1)
        d.ellipse([x - r, y - r, x + r, y + r], fill=kolor)
    # plamy nie mogą wyjść poza swój obszar
    return im


def _plamy_w(im, box, kolor, ile, rnd, r):
    warstwa = Image.new('RGBA', im.size, (0, 0, 0, 0))
    _plamy(warstwa, box, kolor, ile, rnd, r)
    maska = Image.new('L', im.size, 0)
    ImageDraw.Draw(maska).rectangle([box[0], box[1], box[2] - 1, box[3] - 1], fill=255)
    im.paste(warstwa, (0, 0), Image.composite(warstwa.getchannel('A'), Image.new('L', im.size, 0), maska))


def tekstura_polowki():
    """Tekstura łóżka z gry (64×64, układ BedRenderer): materac to płótno w stalowej ramie, nóżki stalowe."""
    rnd = random.Random(11)
    im = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for v in (0, 22):                         # głowa (v=0) i nogi (v=22): pudełko 16×16×6
        _szum(im, (6, v + 6, 22, v + 22), PLOTNO, 6, rnd)              # wierzch: napięte płótno
        for x in (6, 21):                                              # brzegi płótna przy rurach
            d.line([(x, v + 6), (x, v + 21)], fill=(76, 72, 52, 255))
        for y in range(v + 9, v + 22, 5):                              # szwy płótna
            d.line([(7, y), (20, y)], fill=(92, 86, 62, 255))
        _szum(im, (28, v + 6, 44, v + 22), (70, 66, 48), 5, rnd)       # spód płótna
        # boki i końce (grubość 6): stalowa rura ramy z rdzą, bez pasów, bo gra może je obracać
        for box in ((0, v + 6, 6, v + 22), (22, v + 6, 28, v + 22), (6, v, 22, v + 6), (22, v, 38, v + 6)):
            _szum(im, box, RAMA, 6, rnd)
            _plamy_w(im, box, RDZA + (255,), 3, rnd, 0)
    for y0 in (0, 6, 12, 18):                  # nóżki 3×3×3 (cztery pudełka od u=50)
        _szum(im, (50, y0, 62, y0 + 6), (62, 66, 64), 6, rnd)
        _plamy_w(im, (50, y0, 62, y0 + 6), RDZA + (255,), 2, rnd, 0)
    return im


def tekstura_spiwora():
    """64×64 (4 piksele na jednostkę modelu): wierzch pikowany, kołnierz, bok z suwakiem, podszewka."""
    rnd = random.Random(7)
    im = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _szum(im, (0, 0, 64, 40), OLIWKA, 5, rnd)                          # wierzch (v 0–10)
    for y in range(5, 40, 7):                                          # komory pikowania w poprzek
        d.line([(0, y), (63, y)], fill=(66, 72, 44, 255))
        d.line([(0, y + 1), (63, y + 1)], fill=(108, 116, 74, 255))
    for x in (1, 62):
        d.line([(x, 0), (x, 39)], fill=(72, 78, 48, 255))
    _plamy_w(im, (0, 0, 64, 40), (80, 74, 52, 255), 5, rnd, 1)         # brud
    _szum(im, (0, 40, 64, 48), OLIWKA_JASNA, 5, rnd)                   # kołnierz (v 10–12)
    d.line([(0, 41), (63, 41)], fill=(96, 104, 66, 255))
    d.line([(0, 46), (63, 46)], fill=(96, 104, 66, 255))
    _szum(im, (0, 48, 64, 58), (80, 88, 54), 5, rnd)                   # bok (v 12–14.5)
    d.line([(0, 50), (63, 50)], fill=SUWAK + (255,))                   # suwak
    for x in range(0, 64, 2):
        d.point((x, 49), fill=(150, 150, 140, 255))
    _szum(im, (0, 58, 64, 64), PODSZEWKA, 5, rnd)                      # podszewka (v 14.5–16)
    return im


def tekstura_poduszki():
    """32×32: zrolowana poduszka z płótna i ciemny pasek do rulonu."""
    rnd = random.Random(3)
    im = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _szum(im, (0, 0, 32, 24), (182, 174, 146), 6, rnd)
    for y in (2, 21):
        d.line([(0, y), (31, y)], fill=(150, 142, 116, 255))
    _plamy_w(im, (0, 0, 32, 24), (160, 148, 112, 255), 4, rnd, 1)
    _szum(im, (0, 24, 32, 28), (46, 42, 36), 4, rnd)                   # pasek (v 12–14)
    _szum(im, (0, 28, 32, 32), (150, 132, 70), 4, rnd)                 # klamra (v 14–16)
    return im


def _box(od, do, sciany):
    return {'from': od, 'to': do, 'faces': sciany}


def _f(uv, tex='#s', **kw):
    f = {'uv': uv, 'texture': tex}
    f.update(kw)
    return f


def _cialo(od, do):
    """Pikowany korpus śpiwora: wierzch z kwadratu pikowania, boki z suwakiem."""
    (x0, y0, z0), (x1, y1, z1) = od, do
    h = y1 - y0
    return _box(od, do, {
        'up': _f([0, 0, x1 - x0, min(10, z1 - z0)]),
        'east': _f([0, 12, z1 - z0, 12 + h]),
        'west': _f([16 - (z1 - z0), 12, 16, 12 + h]),
        'north': _f([0, 12, x1 - x0, 12 + h]),
        'south': _f([0, 12, x1 - x0, 12 + h]),
    })


def model_glowa():
    """Część przy wezgłowiu, przód (wezgłowie) na północ, jak łóżko z facing=north."""
    return {
        'parent': 'minecraft:block/block',
        'textures': {'s': REF, 'p': REF_POD, 'particle': REF},
        'elements': [
            # zrolowana poduszka
            _box([2, 9, 1], [14, 12, 5], {
                'up': _f([0, 0, 16, 5], '#p'), 'north': _f([0, 6, 16, 10], '#p'),
                'south': _f([0, 6, 16, 10], '#p'), 'east': _f([0, 1, 4, 4], '#p'), 'west': _f([0, 1, 4, 4], '#p')}),
            # wywinięty kołnierz z podszewką od strony poduszki
            _box([1.5, 9, 5], [14.5, 12, 7], {
                'up': _f([0, 10, 13, 12]), 'north': _f([0, 14.5, 13, 16]),
                'south': _f([0, 10, 13, 12]), 'east': _f([0, 10, 2, 12]), 'west': _f([0, 10, 2, 12])}),
            _cialo([1.5, 9, 7], [14.5, 11.5, 16]),
        ],
    }


def model_nogi():
    """Część przy nogach: dalszy ciąg śpiwora i zaokrąglony koniec od strony południa."""
    return {
        'parent': 'minecraft:block/block',
        'textures': {'s': REF, 'particle': REF},
        'elements': [
            _cialo([1.5, 9, 0], [14.5, 11.5, 12]),
            _cialo([2.5, 9, 12], [13.5, 11, 14.5]),
            _cialo([4, 9, 14.5], [12, 10.5, 15.5]),
        ],
    }


def model_rolka():
    """Przedmiot: śpiwór zwinięty w rulon z dwoma paskami."""
    return {
        'parent': 'minecraft:block/block',
        'textures': {'s': REF, 'p': REF_POD, 'particle': REF},
        'elements': [
            _box([1, 5, 3], [15, 11, 13], {
                'up': _f([0, 0, 14, 10]), 'down': _f([0, 0, 14, 10]),
                'north': _f([0, 0, 14, 6]), 'south': _f([0, 0, 14, 6]),
                'east': _f([0, 12, 10, 14.5]), 'west': _f([0, 12, 10, 14.5])}),
            _box([1, 3, 5], [15, 13, 11], {
                'up': _f([0, 0, 14, 6]), 'down': _f([0, 0, 14, 6]),
                'north': _f([0, 0, 14, 10]), 'south': _f([0, 0, 14, 10]),
                'east': _f([0, 12, 6, 14.5]), 'west': _f([0, 12, 6, 14.5])}),
            # końce rulonu: podszewka widoczna w środku zwoju
            _box([0.5, 5, 5], [1, 11, 11], {'west': _f([0, 14.5, 6, 16]), 'up': _f([0, 14.5, 1, 16]), 'south': _f([0, 14.5, 1, 16])}),
            _box([15, 5, 5], [15.5, 11, 11], {'east': _f([0, 14.5, 6, 16]), 'up': _f([0, 14.5, 1, 16]), 'south': _f([0, 14.5, 1, 16])}),
        ] + [
            _box([x, 2.7, 2.7], [x + 1.2, 13.3, 13.3], {
                'up': _f([0, 12, 1, 14], '#p'), 'down': _f([0, 12, 1, 14], '#p'),
                'north': _f([0, 12, 1, 14], '#p'), 'south': _f([0, 12, 1, 14], '#p')})
            for x in (3.5, 11.3)
        ] + [
            _box([x - 0.2, 7, 13.3], [x + 1.4, 9, 13.6], {'south': _f([0, 14, 2, 16], '#p')})
            for x in (3.5, 11.3)
        ],
    }


def blockstate():
    obrot = {'north': 0, 'east': 90, 'south': 180, 'west': 270}
    warianty = {}
    for kierunek, y in obrot.items():
        for czesc, model in (('head', 'axon:block/spiwor_glowa'), ('foot', 'axon:block/spiwor_nogi')):
            w = {'model': model}
            if y:
                w['y'] = y
            warianty['facing=%s,part=%s' % (kierunek, czesc)] = w
    return {'variants': warianty}


def _png(im):
    b = io.BytesIO()
    im.save(b, 'PNG')
    return b.getvalue()


def _json(o):
    return (json.dumps(o, indent=2) + '\n').encode()


def pliki():
    return {
        BED: _png(tekstura_polowki()),
        TEX: _png(tekstura_spiwora()),
        TEX_POD: _png(tekstura_poduszki()),
        'assets/minecraft/blockstates/red_bed.json': _json(blockstate()),
        'assets/axon/models/block/spiwor_glowa.json': _json(model_glowa()),
        'assets/axon/models/block/spiwor_nogi.json': _json(model_nogi()),
        'assets/axon/models/block/spiwor_rolka.json': _json(model_rolka()),
        'assets/minecraft/items/red_bed.json': _json(
            {'model': {'type': 'minecraft:model', 'model': 'axon:block/spiwor_rolka'}}),
    }


def patch(path):
    files = pliki()
    tmp = path + '.tmp'
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for i in zin.infolist():
            if i.filename not in files:
                zout.writestr(i, zin.read(i.filename))
        for fn, data in sorted(files.items()):
            zi = zipfile.ZipInfo(fn, date_time=(2026, 12, 28, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            zout.writestr(zi, data)
    os.replace(tmp, path)
    print('gen_spiwor: %s, %d plików' % (os.path.basename(path), len(files)))


if __name__ == '__main__':
    for p in sys.argv[1:]:
        patch(p)
