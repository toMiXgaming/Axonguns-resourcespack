#!/usr/bin/env python3
"""Własne jedzenie AxonCore (Axon-items): konserwa turystyczna, bigos w słoiku, pierogi, suchary wojskowe
i słoik konfitury. Styl PRL jak reszta przedmiotów: blacha, szkło, papierowe etykiety.

Modele 3D z prostopadłościanów z własną teksturą 256x256 (silnik z gen_narzedzia.py, jak przedmioty medyczne).
Przedmiot w grze to `axon:<nazwa>` (komponent item_model), model `axon:block/<nazwa>`, tekstura
`axon:item/jedz_<nazwa>`.

python3 gen_jedzenie.py [nazwa ...]  ->  build/jedz_<nazwa>.json|png
Do zipów: python3 dodaj_jedzenie.py (pełna przebudowa: gen_axoncore.pliki() bierze je z build/)."""
import json, os, sys
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_narzedzia as N
import gen_przedmioty  # noqa: F401  (materiały: glass, label, plastic)
import gen_medyczne as M
from gen_narzedzia import Tool, MATS

OUT = N.OUT
NAMES = ['konserwa', 'bigos', 'pierogi', 'suchary', 'konfitura']

MATS.update({
    'tin': dict(kind='t_metal', base=(170, 172, 176), wear=(222, 224, 228), edge=0.5, rust=0.08, var=0.05),
    'tin_d': dict(kind='t_metal', base=(120, 122, 128), wear=(180, 182, 188), edge=0.6, rust=0.12),
    'can_red': dict(kind='t_metal', base=(112, 112, 116), wear=(190, 190, 190), edge=0.5, rust=0.12, paint=(168, 42, 34), chip=0.35),
    'lid_red': dict(kind='t_metal', base=(112, 112, 116), wear=(190, 190, 190), edge=0.5, rust=0.1, paint=(186, 52, 40), chip=0.3),
    'lid_gold': dict(kind='t_metal', base=(170, 140, 70), wear=(226, 204, 136), edge=0.5, rust=0.05, var=0.08),
    'paper_c': dict(kind='t_cloth', base=(226, 214, 176), wear=(242, 234, 206), edge=0.25, stain=(184, 166, 120)),
    'paper_o': dict(kind='t_cloth', base=(98, 104, 66), wear=(130, 136, 96), edge=0.3, stain=(70, 74, 46)),
    'twine': dict(kind='t_rope', light=(196, 172, 124), dark=(120, 98, 64), wear=(214, 192, 150), edge=0.3, period=0.4),
    'jar': dict(kind='t_glass', base=(150, 180, 170), wear=(226, 240, 236), edge=0.2),
    'bigos': dict(kind='t_cloth', base=(140, 104, 50), wear=(176, 140, 80), edge=0.3, stain=(96, 62, 30)),
    'bigos_m': dict(kind='t_rubber', base=(120, 54, 40), wear=(160, 86, 66), edge=0.3),
    'jam': dict(kind='t_rubber', base=(118, 20, 44), wear=(170, 50, 76), edge=0.3),
    'jam_l': dict(kind='t_rubber', base=(160, 36, 62), wear=(206, 80, 104), edge=0.3),
    'dough': dict(kind='t_cloth', base=(232, 216, 170), wear=(246, 236, 204), edge=0.25, stain=(206, 176, 116)),
    'dough_b': dict(kind='t_cloth', base=(206, 166, 98), wear=(230, 198, 140), edge=0.3, stain=(160, 112, 56)),
    'onion': dict(kind='t_rubber', base=(196, 140, 52), wear=(232, 186, 96), edge=0.3),
    'plate': dict(kind='t_rubber', base=(232, 232, 226), wear=(250, 250, 246), edge=0.25),
    'plate_rim': dict(kind='t_rubber', base=(46, 92, 156), wear=(90, 132, 196), edge=0.3),
    'biscuit': dict(kind='t_cloth', base=(204, 168, 108), wear=(228, 200, 146), edge=0.3, stain=(162, 120, 64)),
    'meat': dict(kind='t_rubber', base=(196, 112, 104), wear=(226, 150, 140), edge=0.3),
})

DISPLAY = M.DISPLAY
rund = M.rund


def jar_shell(t, x, z, h, r):
    """Szkło słoika bez pełnej ścianki (wtedy nie byłoby widać zawartości): grube dno, zaokrąglone ramię
    pod szyjką i pionowe odblaski na bokach."""
    rund(t, x, z, 0.0, 0.5, r, 'jar', 'base')
    rund(t, x, z, h - 0.6, h, r - 0.1, 'jar', 'shoulder')
    for (dx, dz) in ((-0.55, -1.0), (0.85, -0.6)):
        t.box((x + dx * r - 0.25, 0.8, z + dz * r - 0.08), (x + dx * r + 0.25, h - 0.9, z + dz * r), 'plate', 'shine')


def konserwa():
    """Puszka konserwy turystycznej: niska, płaska blacha z czerwoną etykietą, wieko z przetłoczeniem,
    otwarta kluczykiem (zwinięty pasek blachy), z boku kawałek mielonki."""
    t = Tool('jedz_konserwa')
    x, z = 7.0, 8.0
    rund(t, x, z, 0.0, 0.5, 4.4, 'tin_d', 'rim')
    rund(t, x, z, 0.5, 3.6, 4.2, 'can_red', 'body')
    rund(t, x, z, 1.2, 2.9, 4.26, 'paper_c', 'label')
    for yy in (1.0, 3.1):
        rund(t, x, z, yy, yy + 0.12, 4.28, 'tin', 'band')
    rund(t, x, z, 3.6, 4.0, 4.4, 'tin_d', 'rim')
    rund(t, x, z, 4.0, 4.06, 3.6, 'tin', 'lid')
    rund(t, x, z, 4.06, 4.1, 2.0, 'tin_d', 'press')
    # napis na etykiecie: ciemne pasy imitujące litery i rysunek krowy
    t.box((x - 2.0, 1.6, z + 4.26), (x + 2.0, 2.0, z + 4.32), 'black', 'text')
    t.box((x - 1.4, 2.2, z + 4.26), (x + 1.4, 2.5, z + 4.32), 'can_red', 'text')
    # kluczyk z nawiniętym paskiem blachy
    t.box((x + 4.2, 3.4, z - 0.4), (x + 6.6, 3.6, z + 0.4), 'tin', 'key')
    rund(t, x + 5.0, z, 3.2, 4.0, 0.7, 'tin_d', 'coil')
    t.box((x + 6.6, 3.3, z - 0.9), (x + 7.2, 3.7, z + 0.9), 'tin', 'keyhead')
    # kawałek mielonki obok puszki
    t.box((x - 1.0, 0.0, z + 4.8), (x + 2.6, 1.6, z + 6.8), 'meat', 'meat')
    t.box((x - 0.8, 1.6, z + 5.0), (x + 2.4, 1.7, z + 6.6), 'onion', 'fat')
    return t


def bigos():
    """Bigos w słoiku: szklany słoik z kapustą i kawałkami mięsa, czerwona zakrętka, papierowa etykieta
    przewiązana sznurkiem."""
    t = Tool('jedz_bigos')
    x, z = 8.0, 8.0
    rund(t, x, z, 0.0, 6.4, 3.2, 'bigos', 'fill')
    for (dx, dy, dz) in ((-2.6, 1.2, -1.4), (1.8, 2.6, -2.2), (-1.0, 4.2, -2.6), (2.4, 5.0, 1.0), (-2.4, 3.4, 1.8)):
        t.box((x + dx - 0.7, dy, z + dz - 0.5), (x + dx + 0.7, dy + 0.9, z + dz + 0.5), 'bigos_m', 'meat')
    jar_shell(t, x, z, 7.2, 3.5)
    rund(t, x, z, 7.2, 7.8, 2.9, 'jar', 'neck')
    rund(t, x, z, 7.8, 9.0, 3.1, 'lid_red', 'lid')
    rund(t, x, z, 9.0, 9.06, 2.2, 'tin', 'lidtop')
    t.box((x - 2.4, 2.2, z + 3.42), (x + 2.4, 5.0, z + 3.52), 'paper_c', 'label')
    t.box((x - 1.6, 4.1, z + 3.52), (x + 1.6, 4.5, z + 3.56), 'black', 'text')
    t.box((x - 1.2, 3.0, z + 3.52), (x + 1.2, 3.3, z + 3.56), 'can_red', 'text')
    rund(t, x, z, 7.9, 8.2, 3.18, 'twine', 'twine')
    return t


def pierogi():
    """Talerz z niebieskim brzegiem i pięcioma pierogami, okraszonymi zrumienioną cebulką."""
    t = Tool('jedz_pierogi')
    x, z = 8.0, 8.0
    rund(t, x, z, 0.0, 0.4, 5.6, 'plate_rim', 'rim')
    rund(t, x, z, 0.4, 0.6, 5.4, 'plate', 'plate')
    rund(t, x, z, 0.6, 0.64, 3.8, 'plate', 'well')

    def pierog(cx, cz, along_x=True):
        if along_x:
            t.box((cx - 1.8, 0.6, cz - 0.9), (cx + 1.8, 1.6, cz + 0.9), 'dough', 'pierog')
            t.box((cx - 1.4, 1.6, cz - 0.5), (cx + 1.4, 2.0, cz + 0.5), 'dough', 'pierog')
            t.box((cx - 1.6, 2.0, cz - 0.15), (cx + 1.6, 2.2, cz + 0.15), 'dough_b', 'crimp')
        else:
            t.box((cx - 0.9, 0.6, cz - 1.8), (cx + 0.9, 1.6, cz + 1.8), 'dough', 'pierog')
            t.box((cx - 0.5, 1.6, cz - 1.4), (cx + 0.5, 2.0, cz + 1.4), 'dough', 'pierog')
            t.box((cx - 0.15, 2.0, cz - 1.6), (cx + 0.15, 2.2, cz + 1.6), 'dough_b', 'crimp')

    pierog(x - 2.0, z - 2.0)
    pierog(x + 2.0, z - 2.2, along_x=False)
    pierog(x - 1.6, z + 1.8, along_x=False)
    pierog(x + 2.2, z + 2.2)
    pierog(x, z)
    for (dx, dz) in ((-0.6, -0.4), (0.8, 0.3), (-2.2, -1.6), (2.0, 2.4), (1.8, -2.6), (-1.4, 2.4)):
        t.box((x + dx - 0.3, 2.2, z + dz - 0.3), (x + dx + 0.3, 2.4, z + dz + 0.3), 'onion', 'skwarki')
    return t


def suchary():
    """Paczka sucharów wojskowych: oliwkowy papier przewiązany sznurkiem, na wierzchu trzy suchary
    z dziurkami."""
    t = Tool('jedz_suchary')
    x, z = 8.0, 8.0
    t.box((x - 4.6, 0.0, z - 3.2), (x + 4.6, 3.0, z + 3.2), 'paper_o', 'pack')
    t.box((x - 4.7, 0.0, z - 0.3), (x + 4.7, 3.1, z + 0.3), 'twine', 'twine')
    t.box((x - 0.3, 0.0, z - 3.3), (x + 0.3, 3.1, z + 3.3), 'twine', 'twine')
    t.box((x + 1.0, 1.0, z + 3.2), (x + 4.0, 2.2, z + 3.26), 'paper_c', 'label')
    t.box((x + 1.4, 1.4, z + 3.26), (x + 3.6, 1.8, z + 3.3), 'black', 'text')
    for i, (dx, dz) in enumerate(((-2.4, -1.4), (1.6, -1.0), (-0.4, 1.6))):
        y0 = 3.0 + i * 0.05
        t.box((x + dx - 1.6, y0, z + dz - 1.2), (x + dx + 1.6, y0 + 0.8, z + dz + 1.2), 'biscuit', 'biscuit')
        for hx in (-0.8, 0.0, 0.8):
            for hz in (-0.5, 0.5):
                t.box((x + dx + hx - 0.12, y0 + 0.8, z + dz + hz - 0.12),
                      (x + dx + hx + 0.12, y0 + 0.84, z + dz + hz + 0.12), 'dough_b', 'hole')
    return t


def konfitura():
    """Słoik konfitury z jagód: niski, szeroki słoik z ciemnoczerwoną zawartością, złota zakrętka
    z kraciastą szmatką przewiązaną sznurkiem i ręcznie pisana etykieta."""
    t = Tool('jedz_konfitura')
    x, z = 8.0, 8.0
    rund(t, x, z, 0.0, 5.0, 3.3, 'jam', 'fill')
    for (dx, dy, dz) in ((-2.4, 1.0, -1.8), (1.6, 2.4, -2.4), (2.6, 3.6, 0.6), (-1.6, 3.8, 2.2), (0.2, 4.4, -2.8)):
        t.box((x + dx - 0.4, dy, z + dz - 0.4), (x + dx + 0.4, dy + 0.7, z + dz + 0.4), 'jam_l', 'berry')
    jar_shell(t, x, z, 5.6, 3.6)
    rund(t, x, z, 5.6, 6.0, 3.0, 'jar', 'neck')
    rund(t, x, z, 6.0, 6.8, 3.2, 'lid_gold', 'lid')
    # kraciasta szmatka na zakrętce (czerwono-biała)
    t.box((x - 3.8, 6.8, z - 3.8), (x + 3.8, 7.1, z + 3.8), 'redcross', 'cloth')
    for k in (-2.4, 0.0, 2.4):
        t.box((x + k - 0.6, 7.1, z - 3.8), (x + k + 0.6, 7.14, z + 3.8), 'plate', 'check')
        t.box((x - 3.8, 7.1, z + k - 0.6), (x + 3.8, 7.14, z + k + 0.6), 'plate', 'check')
    for (a, b) in (((x - 3.9, 5.6, z - 3.9), (x - 3.5, 6.9, z + 3.9)), ((x + 3.5, 5.6, z - 3.9), (x + 3.9, 6.9, z + 3.9)),
                   ((x - 3.9, 5.6, z - 3.9), (x + 3.9, 6.9, z - 3.5)), ((x - 3.9, 5.6, z + 3.5), (x + 3.9, 6.9, z + 3.9))):
        t.box(a, b, 'redcross', 'cloth')
    rund(t, x, z, 6.0, 6.3, 3.7, 'twine', 'twine')
    t.box((x - 2.2, 1.6, z + 3.32), (x + 2.2, 3.8, z + 3.42), 'paper_c', 'label')
    t.box((x - 1.6, 2.9, z + 3.42), (x + 1.4, 3.2, z + 3.46), 'jam', 'text')
    t.box((x - 1.2, 2.2, z + 3.42), (x + 1.0, 2.45, z + 3.46), 'jam', 'text')
    return t


BUILD = {n: globals()[n] for n in NAMES}


def render(n):
    t = BUILD[n]()
    model, img, dens, nf = t.save('axon:item/jedz_' + n, DISPLAY, tool_rot=False)
    M.center(model)
    json.dump(model, open(os.path.join(OUT, 'jedz_%s.json' % n), 'w'), indent=1)
    Image.fromarray(img, 'RGBA').save(os.path.join(OUT, 'jedz_%s.png' % n))
    print(n, 'elements', len(model['elements']), 'faces', nf, 'density', dens, flush=True)


def pliki(src=None, nakladka_1_21_0=True):
    """Ścieżka w zipie -> bajty (z build/ albo z podanego katalogu)."""
    src = src or OUT
    files = {}
    for n in NAMES:
        files['assets/axon/models/block/%s.json' % n] = open(os.path.join(src, 'jedz_%s.json' % n), 'rb').read()
        files['assets/axon/textures/item/jedz_%s.png' % n] = open(os.path.join(src, 'jedz_%s.png' % n), 'rb').read()
        files['assets/axon/items/%s.json' % n] = json.dumps(
            {'model': {'type': 'minecraft:model', 'model': 'axon:block/' + n}}, indent=2).encode()
        if nakladka_1_21_0:
            files['axon_1_21_0/assets/axon/models/item/%s.json' % n] = json.dumps(
                {'parent': 'axon:block/' + n}, indent=2).encode()
    return files


def main(want=()):
    os.makedirs(OUT, exist_ok=True)
    for n in NAMES:
        if not want or n in want:
            render(n)


if __name__ == '__main__':
    main(sys.argv[1:])
