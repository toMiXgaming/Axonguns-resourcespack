#!/usr/bin/env python3
"""Przedmioty medyczne AxonCore (system zdrowia w Axon-items): bandaż, opaska uciskowa, apteczka mała,
apteczka wojskowa, szyna, środki przeciwbólowe i zestaw chirurgiczny.

Modele 3D z prostopadłościanów z własną teksturą 256x256 (silnik z gen_narzedzia.py, jak granaty i apteczka
QualityArmory w gen_przedmioty.py). Przedmiot w grze to `axon:<nazwa>` (komponent item_model), model
`axon:block/<nazwa>`, tekstura `axon:item/med_<nazwa>`.

python3 gen_medyczne.py [nazwa ...]  ->  build/med_<nazwa>.json|png
Do zipów: python3 dodaj_medyczne.py (pełna przebudowa: gen_axoncore.pliki() bierze je z build/)."""
import json, math, os, sys
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_narzedzia as N
import gen_przedmioty  # noqa: F401  (materiały: plastic, canvas, rag, redcross, label)
from gen_narzedzia import Tool, MATS
from gen_przedmioty import octo

OUT = N.OUT
NAMES = ['bandage', 'tourniquet', 'small_medkit', 'first_aid_kit', 'military_medkit', 'splint', 'painkillers', 'surgical_kit',
         'ogniwo_paliwowe', 'adrenaline']

MATS.update({
    'gauze': dict(kind='t_cloth', base=(226, 222, 206), wear=(244, 242, 232), edge=0.25, stain=(196, 186, 160)),
    'gauze_d': dict(kind='t_cloth', base=(196, 190, 170), wear=(222, 218, 200), edge=0.25, stain=(160, 150, 120)),
    'blood': dict(kind='t_cloth', base=(120, 22, 20), wear=(150, 40, 34), edge=0.2, stain=(80, 12, 12)),
    'strap': dict(kind='t_cloth', base=(36, 38, 36), wear=(70, 72, 70), edge=0.3, stain=(24, 26, 24)),
    'strap_o': dict(kind='t_cloth', base=(64, 70, 46), wear=(100, 106, 76), edge=0.3, stain=(44, 48, 32)),
    'tab_red': dict(kind='t_rubber', base=(178, 36, 30), wear=(214, 72, 60), edge=0.3),
    'pouch_red': dict(kind='t_cloth', base=(150, 44, 36), wear=(186, 76, 62), edge=0.3, stain=(104, 30, 24)),
    'pouch_red_d': dict(kind='t_cloth', base=(116, 32, 28), wear=(150, 56, 46), edge=0.3, stain=(80, 22, 18)),
    'white_patch': dict(kind='t_rubber', base=(232, 230, 222), wear=(250, 250, 244), edge=0.2),
    'pill': dict(kind='t_rubber', base=(196, 112, 36), wear=(232, 158, 72), edge=0.25),
    'cap_white': dict(kind='t_rubber', base=(222, 222, 214), wear=(244, 244, 238), edge=0.3),
    'fuel': dict(kind='t_rubber', base=(250, 176, 34), wear=(255, 228, 120), edge=0.5),
    'fuel_d': dict(kind='t_rubber', base=(196, 112, 18), wear=(240, 170, 60), edge=0.4),
    'glass_rim': dict(kind='t_rubber', base=(150, 170, 160), wear=(210, 226, 220), edge=0.4),
    'hazard_y': dict(kind='t_metal', base=(112, 112, 116), wear=(180, 180, 184), edge=0.5, rust=0.2, paint=(214, 172, 40), chip=0.5),
    'enamel': dict(kind='t_rubber', base=(206, 208, 198), wear=(236, 238, 230), edge=0.35),
    'adr_body': dict(kind='t_rubber', base=(214, 178, 40), wear=(240, 214, 96), edge=0.35),
    'adr_tip': dict(kind='t_rubber', base=(222, 104, 28), wear=(248, 150, 70), edge=0.35),
    'adr_cap': dict(kind='t_rubber', base=(40, 92, 176), wear=(86, 138, 214), edge=0.35),
    'adr_window': dict(kind='t_rubber', base=(176, 210, 220), wear=(226, 244, 250), edge=0.3),
})

# wspólny układ w ręce, na ziemi i w ekwipunku (model leży w kratce 0..16, spodem na y = 0)
DISPLAY = {
    'gui': {'rotation': [30, 45, 0], 'translation': [0, 0, 0], 'scale': [0.9, 0.9, 0.9]},
    'ground': {'translation': [0, 2, 0], 'scale': [0.5, 0.5, 0.5]},
    'fixed': {'translation': [0, 0, 0], 'scale': [0.9, 0.9, 0.9]},
    'firstperson_righthand': {'rotation': [0, -25, 0], 'translation': [1.5, 3.5, 0], 'scale': [0.55, 0.55, 0.55]},
    'firstperson_lefthand': {'rotation': [0, 25, 0], 'translation': [1.5, 3.5, 0], 'scale': [0.55, 0.55, 0.55]},
    'thirdperson_righthand': {'rotation': [75, 45, 0], 'translation': [0, 2.5, 0], 'scale': [0.45, 0.45, 0.45]},
    'thirdperson_lefthand': {'rotation': [75, 45, 0], 'translation': [0, 2.5, 0], 'scale': [0.45, 0.45, 0.45]},
    'head': {'translation': [0, 14, 0], 'scale': [0.8, 0.8, 0.8]},
}


def rund(t, x, z, y0, y1, r, mat, tag='rund'):
    """Okrągły walec (przekrój ~16-kąt z czterech prostopadłościanów): rolki i słoiki nie wyglądają na kanciaste."""
    for a, b in ((1.0, 0.42), (0.42, 1.0), (0.92, 0.72), (0.72, 0.92)):
        t.box((x - r * a, y0, z - r * b), (x + r * a, y1, z + r * b), mat, tag)


def tape(t, f, to, tag='tape'):
    """Pasek srebrnej taśmy naprawczej (ręczna łata)."""
    t.box(f, to, 'tape_g', tag)


def cross(t, x0, x1, y0, y1, z, sg, mat='redcross', bg=None):
    """Krzyż na ściance z = z (sg = -1 przód, +1 tył), opcjonalnie na białej łacie."""
    a, b = (z - 0.1, z) if sg < 0 else (z, z + 0.1)
    if bg:
        a2, b2 = (z - 0.06, z) if sg < 0 else (z, z + 0.06)
        t.box((x0 - 0.5, y0 - 0.5, a2), (x1 + 0.5, y1 + 0.5, b2), bg, 'patch')
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w = (x1 - x0) / 3
    t.box((cx - w / 2, y0, a), (cx + w / 2, y1, b), mat, 'cross')
    t.box((x0, cy - w / 2, a), (x1, cy + w / 2, b), mat, 'cross')


def cross_top(t, x0, x1, z0, z1, y, mat='redcross', bg=None):
    """Krzyż na wierzchu (płaszczyzna y)."""
    if bg:
        t.box((x0 - 0.5, y, z0 - 0.5), (x1 + 0.5, y + 0.06, z1 + 0.5), bg, 'patch')
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    w = (x1 - x0) / 3
    t.box((cx - w / 2, y, z0), (cx + w / 2, y + 0.1, z1), mat, 'cross')
    t.box((x0, y, cz - w / 2), (x1, y + 0.1, cz + w / 2), mat, 'cross')


def bandage():
    """Rolka gazy: okrągła, z warstwami na brzegu, odwiniętym, pofałdowanym końcem, agrafką i śladem krwi."""
    t = Tool('med_bandage')
    x, z = 7.0, 7.6
    rund(t, x, z, 0.0, 5.0, 3.5, 'gauze', 'roll')
    for yy in (0.6, 1.8, 3.0, 4.2):                                     # widoczne zwoje na boku
        rund(t, x, z, yy, yy + 0.18, 3.58, 'gauze_d', 'layer')
    rund(t, x, z, 4.98, 5.06, 1.2, 'black', 'hole')                    # gilza
    rund(t, x, z, 5.0, 5.04, 2.3, 'gauze_d', 'top')
    # odwinięty koniec: schodzi z rolki, fałduje się na ziemi
    t.box((x + 3.1, 0.3, z - 1.9), (x + 3.5, 4.4, z + 1.7), 'gauze', 'tailup')
    t.box((x + 3.5, 0.0, z - 1.9), (x + 5.6, 0.3, z + 1.7), 'gauze', 'tail')
    t.box((x + 5.6, 0.0, z - 1.8), (x + 6.4, 0.6, z + 1.6), 'gauze_d', 'fold')
    t.box((x + 6.4, 0.0, z - 1.7), (x + 8.6, 0.25, z + 1.5), 'gauze', 'tail')
    t.box((x + 7.0, 0.25, z - 1.0), (x + 8.0, 0.3, z + 0.3), 'blood', 'stain')
    t.box((x + 4.2, 0.3, z + 0.6), (x + 4.9, 0.34, z + 1.3), 'blood', 'stain')
    # agrafka wpięta w koniec
    t.box((x + 4.0, 0.3, z - 1.3), (x + 5.6, 0.45, z - 1.15), 'steel_l', 'pin')
    t.box((x + 4.0, 0.3, z - 0.8), (x + 5.4, 0.45, z - 0.65), 'steel_l', 'pin')
    t.box((x + 5.4, 0.3, z - 1.35), (x + 5.8, 0.55, z - 0.6), 'steel', 'pinhead')
    return t


def tourniquet():
    """Opaska uciskowa: zaokrąglona pętla z taśmy (ośmiokąt), klamra z drążkiem skręcającym i zaczepem,
    czerwona zakładka i biała naszywka na godzinę, wypisana markerem."""
    t = Tool('med_tourniquet')
    h = 1.5
    cx, cz = 8.0, 8.2
    segs = [((3.6, 2.6), (12.4, 3.6)), ((12.4, 3.6), (13.6, 4.8)), ((2.4, 3.6), (3.6, 4.8)),
            ((12.6, 4.8), (13.6, 11.6)), ((2.4, 4.8), (3.4, 11.6)), ((12.4, 11.6), (13.6, 12.8)),
            ((2.4, 11.6), (3.6, 12.8)), ((3.6, 12.8), (12.4, 13.8))]
    for (x0, z0), (x1, z1) in segs:
        t.box((x0, 0.0, z0), (x1, h, z1), 'strap', 'strap')
    for xs in (4.6, 6.4, 9.6, 11.4):
        t.box((xs, h, 13.0), (xs + 0.25, h + 0.04, 13.6), 'strap_o', 'stitch')
    # klamra + drążek + zaczep (trójkątny hak z boku)
    t.box((5.8, h, 2.3), (10.2, h + 0.9, 3.9), 'black', 'clip')
    t.box((7.6, h + 0.9, -0.6), (8.4, h + 1.7, 6.8), 'black_e', 'rod')
    for zz in (-0.8, 6.6):
        t.box((7.4, h + 0.8, zz), (8.6, h + 1.9, zz + 0.6), 'black', 'rodend')
    t.box((10.2, h, 4.4), (11.6, h + 1.6, 5.4), 'black', 'hook')
    t.box((11.0, h + 1.2, 4.4), (11.6, h + 2.2, 5.4), 'black', 'hook')
    # zakładka i naszywka „T: 14:20” (kreski markera)
    t.box((12.4, 0.0, 13.4), (15.4, 0.9, 15.2), 'tab_red', 'tab')
    t.box((3.0, h, 12.9), (6.2, h + 0.06, 13.7), 'white_patch', 'label')
    for xs in (3.4, 4.2, 5.0, 5.6):
        t.box((xs, h + 0.06, 13.1), (xs + 0.4, h + 0.08, 13.5), 'black', 'ink')
    return t


def first_aid_kit():
    """Mała apteczka: czerwona saszetka na zamek z białym krzyżem."""
    t = Tool('med_first_aid_kit')
    x0, x1, y0, y1, z0, z1 = 3.0, 13.0, 0.0, 3.6, 4.5, 11.5
    t.box((x0, y0, z0), (x1, y1, z1), 'pouch_red', 'body')
    t.box((x0 - 0.2, 0.3, z0 + 0.3), (x1 + 0.2, y1 - 0.3, z1 - 0.3), 'pouch_red', 'side')
    t.box((x0 + 0.3, y1, z0 + 0.3), (x1 - 0.3, y1 + 0.3, z1 - 0.3), 'pouch_red', 'top')
    t.box((x0 - 0.25, 1.65, z0 - 0.05), (x1 + 0.25, 1.95, z1 + 0.05), 'black', 'zip')     # zamek dookoła
    t.box((x1 + 0.2, 1.4, z0 + 1.0), (x1 + 0.9, 2.2, z0 + 1.6), 'steel', 'puller')
    t.box((x1 + 0.9, 1.5, z0 + 1.1), (x1 + 1.9, 2.1, z0 + 1.5), 'strap', 'pullcord')
    cross_top(t, 6.0, 10.0, 6.0, 10.0, y1 + 0.3, mat='white_patch')
    t.box((x0 + 0.6, y1 + 0.3, z1 - 1.4), (x0 + 3.0, y1 + 0.36, z1 - 0.7), 'label', 'label')
    t.box((5.5, y1 + 0.3, z0 - 0.4), (10.5, y1 + 0.7, z0 + 0.4), 'strap', 'loop')          # uchwyt
    tape(t, (x1 - 3.2, 0.4, z1), (x1 - 1.6, 3.4, z1 + 0.12))                                 # łata z taśmy
    tape(t, (x1 - 3.6, y1 + 0.3, z1 - 1.0), (x1 - 1.2, y1 + 0.38, z1 + 0.12))
    for xs in (x0 + 0.8, x0 + 1.6, x0 + 2.4):                                                 # ręczny szew
        t.box((xs, 0.6, z1), (xs + 0.3, 1.2, z1 + 0.1), 'white_patch', 'stitch')
    return t


def small_medkit():
    """Mała apteczka: niewielka kremowa puszka z PRL-u z czerwonym krzyżem na wieczku, zawiasem, zatrzaskiem
    i kawałkiem bandaża wystającym spod wieczka. Mniejsza i płaska, żeby nie myliła się z czerwoną apteczką."""
    t = Tool('med_small_medkit')
    x0, x1, z0, z1 = 4.0, 12.0, 5.0, 11.0
    y1 = 2.6
    t.box((x0, 0.0, z0), (x1, y1, z1), 'enamel', 'body')                                     # puszka
    t.box((x0 - 0.15, y1 - 0.1, z0 - 0.15), (x1 + 0.15, y1 + 0.7, z1 + 0.15), 'plastic', 'lid')  # wieczko
    t.box((x0 + 0.3, y1 + 0.7, z0 + 0.3), (x1 - 0.3, y1 + 0.82, z1 - 0.3), 'plastic', 'lidtop')
    cross_top(t, 6.2, 9.8, 6.2, 9.8, y1 + 0.82, mat='redcross')
    t.box((x0 + 1.0, y1 - 0.2, z1 + 0.15), (x1 - 1.0, y1 + 0.3, z1 + 0.4), 'steel', 'hinge')   # zawias z tyłu
    t.box((7.3, y1 - 0.6, z0 - 0.45), (8.7, y1 + 0.5, z0 - 0.15), 'steel_l', 'latch')         # zatrzask z przodu
    t.box((7.5, y1 - 0.9, z0 - 0.3), (8.5, y1 - 0.6, z0 - 0.05), 'steel', 'latchbase')
    t.box((x0 + 0.6, 0.8, z0 - 0.06), (x0 + 3.4, 1.8, z0), 'label', 'label')                  # naklejka
    t.box((x0 + 0.9, 1.15, z0 - 0.1), (x0 + 3.1, 1.4, z0 - 0.06), 'redcross', 'stripe')
    t.box((x1 - 0.2, y1 - 0.05, z0 + 1.2), (x1 + 1.4, y1 + 0.1, z0 + 3.0), 'gauze', 'gauze')  # bandaż spod wieczka
    t.box((x1 + 1.0, 0.0, z0 + 1.3), (x1 + 1.4, y1 - 0.05, z0 + 2.9), 'gauze_d', 'gauzedown')
    t.box((x0 + 1.2, 0.3, z1), (x0 + 2.0, 1.1, z1 + 0.08), 'rust', 'chip') if 'rust' in MATS else None
    return t


def military_medkit():
    """Apteczka wojskowa: oliwkowa ładownica z klapą, taśmami MOLLE, sprzączkami i naszywką z krzyżem."""
    t = Tool('med_military_medkit')
    x0, x1, z0, z1 = 2.0, 14.0, 4.0, 12.0
    t.box((x0, 0.0, z0), (x1, 6.0, z1), 'canvas', 'body')
    t.box((x0 - 0.2, 0.3, z0 + 0.3), (x1 + 0.2, 5.7, z1 - 0.3), 'canvas', 'side')
    t.box((x0 + 0.1, 6.0, z0 - 0.1), (x1 - 0.1, 7.0, z1 + 0.1), 'canvas_d', 'flap')        # klapa
    t.box((x0 + 0.1, 3.8, z0 - 0.2), (x1 - 0.1, 7.0, z0 + 0.1), 'canvas_d', 'flapfront')
    t.box((x0 + 0.4, 3.8, z0 - 0.26), (x1 - 0.4, 4.0, z0 - 0.2), 'black', 'flapedge')
    for xs in (3.6, 11.4):                                                                  # taśmy ze sprzączkami
        t.box((xs - 0.6, 1.2, z0 - 0.32), (xs + 0.6, 6.95, z0 - 0.2), 'strap_o', 'strap')
        t.box((xs - 0.8, 2.6, z0 - 0.5), (xs + 0.8, 3.4, z0 - 0.3), 'black', 'buckle')
    for yy in (1.0, 2.6, 4.2):                                                              # MOLLE z tyłu
        t.box((x0 + 0.5, yy, z1), (x1 - 0.5, yy + 0.8, z1 + 0.15), 'strap_o', 'molle')
    cross(t, 6.0, 10.0, 4.4, 6.6, z0 - 0.26, -1, mat='redcross', bg='white_patch')
    cross_top(t, 6.5, 9.5, 6.5, 9.5, 7.0, mat='redcross', bg='white_patch')
    t.box((7.0, 7.0, z1 - 0.8), (9.0, 7.6, z1 + 0.6), 'strap_o', 'pull')                   # uchwyt do wyrwania
    t.box((x0 - 0.3, 0.0, z0 + 0.4), (x0, 5.8, z1 - 0.4), 'canvas_d', 'edge')
    t.box((x1, 0.0, z0 + 0.4), (x1 + 0.3, 5.8, z1 - 0.4), 'canvas_d', 'edge')
    tape(t, (x1 + 0.3, 1.0, z0 + 2.0), (x1 + 0.4, 4.6, z0 + 3.4))                            # taśma na rozdarciu
    t.box((x0 + 2.0, 1.0, z1 + 0.15), (x0 + 6.0, 2.4, z1 + 0.22), 'white_patch', 'nametag')   # naszywka z nazwiskiem
    for xs in (2.4, 3.2, 3.9, 4.8):
        t.box((x0 + xs, 1.5, z1 + 0.22), (x0 + xs + 0.5, 1.9, z1 + 0.25), 'black', 'marker')
    return t


def splint():
    """Szyna z dwóch deszczułek owiniętych bandażem (PRL: z tego, co pod ręką)."""
    t = Tool('med_splint')
    for z0 in (5.2, 9.0):
        t.box((1.0, 0.0, z0), (15.0, 0.9, z0 + 1.8), 'w_light', 'slat')
        t.box((1.0, 0.9, z0 + 0.2), (15.0, 1.0, z0 + 1.6), 'w_old', 'grain')
    for xs, w in ((2.6, 1.4), (7.4, 1.6), (12.2, 1.4)):                                     # owijki z gazy
        t.box((xs, -0.0, 5.0), (xs + w, 1.3, 11.0), 'gauze', 'wrap')
        t.box((xs + 0.2, 1.3, 5.1), (xs + w - 0.2, 1.4, 10.9), 'gauze_d', 'wrapline')
    t.box((8.0, 0.0, 11.0), (9.6, 0.25, 14.4), 'gauze', 'tail')                            # luźny koniec
    t.box((1.0, 0.0, 7.0), (15.0, 0.6, 9.0), 'rag', 'padding')                             # podkładka
    for xs in (3.1, 8.0, 12.7):                                                              # supły ze sznurka
        t.box((xs, 1.3, 10.4), (xs + 0.5, 1.8, 11.2), 'cord', 'knot')
    return t


def painkillers():
    """Słoiczek tabletek: okrągły, biała karbowana nakrętka, ręcznie wypisana papierowa etykieta przyklejona taśmą,
    obok rozsypane tabletki."""
    t = Tool('med_painkillers')
    x, z = 7.0, 7.4
    rund(t, x, z, 0.0, 6.4, 2.4, 'pill', 'jar')
    rund(t, x, z, 6.4, 6.7, 2.0, 'pill', 'neck')
    rund(t, x, z, 6.7, 8.5, 2.55, 'cap_white', 'cap')
    for k in range(6):                                                   # karby nakrętki
        ang = k * math.pi / 3
        t.box((x + 2.5 * math.cos(ang) - 0.15, 6.8, z + 2.5 * math.sin(ang) - 0.15),
              (x + 2.5 * math.cos(ang) + 0.15, 8.4, z + 2.5 * math.sin(ang) + 0.15), 'plastic_g', 'ridge')
    t.box((x - 1.9, 1.6, z + 2.36), (x + 1.9, 5.0, z + 2.5), 'label', 'label')
    t.box((x - 1.5, 3.8, z + 2.5), (x + 1.2, 4.2, z + 2.56), 'redcross', 'stripe')
    for xs, ww in ((-1.4, 1.0), (-0.2, 0.6), (0.6, 0.9)):                 # „pismo”
        t.box((x + xs, 2.6, z + 2.5), (x + xs + ww, 2.9, z + 2.56), 'black', 'text')
    tape(t, (x - 0.5, 1.2, z + 2.52), (x + 0.5, 5.4, z + 2.62))
    for px, pz in ((11.4, 6.0), (12.6, 9.0), (10.8, 10.6)):
        t.box((px - 0.8, 0.0, pz - 0.8), (px + 0.8, 0.6, pz + 0.8), 'cap_white', 'pill')
        t.box((px - 0.6, 0.6, pz - 0.05), (px + 0.6, 0.64, pz + 0.05), 'plastic_g', 'score')
    return t


def surgical_kit():
    """Zestaw chirurgiczny: emaliowana kaseta z zatrzaskami, krzyżem i taśmą."""
    t = Tool('med_surgical_kit')
    x0, x1, z0, z1 = 1.5, 14.5, 4.0, 12.0
    t.box((x0, 0.0, z0), (x1, 2.2, z1), 'enamel', 'case')
    t.box((x0 - 0.1, 2.2, z0 - 0.1), (x1 + 0.1, 3.4, z1 + 0.1), 'enamel', 'lid')
    t.box((x0 - 0.15, 2.1, z0 - 0.15), (x1 + 0.15, 2.3, z1 + 0.15), 'steel_d', 'seam')
    t.box((x0 + 0.6, 3.4, z0 + 0.6), (x1 - 0.6, 3.5, z1 - 0.6), 'enamel', 'lidtop')
    for xl in (3.6, 11.4):                                                                  # zatrzaski
        t.box((xl - 0.7, 1.2, z0 - 0.3), (xl + 0.7, 3.0, z0 - 0.1), 'steel_l', 'latch')
        t.box((xl - 0.3, 1.6, z0 - 0.4), (xl + 0.3, 2.0, z0 - 0.3), 'steel_d', 'latch')
    for xh in (4.0, 12.0):                                                                  # zawiasy z tyłu
        t.box((xh - 0.8, 2.0, z1 + 0.1), (xh + 0.8, 2.6, z1 + 0.35), 'steel', 'hinge')
    cross_top(t, 6.3, 9.7, 6.3, 9.7, 3.5, mat='redcross')
    t.box((x0 + 0.8, 3.5, z0 + 1.0), (x0 + 3.4, 3.56, z0 + 2.2), 'label', 'label')
    # skalpel i nici leżące obok
    t.box((3.0, 0.0, 13.0), (9.0, 0.35, 13.6), 'steel_l', 'scalpel')
    t.box((9.0, 0.0, 13.05), (11.2, 0.3, 13.55), 'edge', 'blade')
    t.vcyl(12.6, 13.6, 0.0, 0.7, 1.0, 'cord', k=0.72, tag='thread')
    return t


def ogniwo_paliwowe():
    """Ogniwo paliwowe (bio-diesel) do rdzenia działki, zrobione ręcznie z kawałka rury: stalowy walec z wycięciem,
    przez które widać świecące, bursztynowe paliwo, zaspawane dekle na śruby, żółto-czarny pas ostrzegawczy,
    zawór i drucik-uchwyt u góry, etykieta naklejona taśmą. Rdza i zużycie jak na narzędziach AXON."""
    t = Tool('med_ogniwo_paliwowe')
    x, z = 8.0, 8.0
    rund(t, x, z, 1.0, 12.0, 3.0, 'steel', 'body')
    rund(t, x, z, 5.0, 6.4, 3.12, 'hazard_y', 'band')
    for k in range(4):                                                     # czarne skosy na pasie
        t.box((x - 2.6 + k * 1.4, 5.0, z + 3.12), (x - 2.0 + k * 1.4, 6.4, z + 3.2), 'black', 'stripe')
    # okno na paliwo (z przodu, +z) z ramką i „poziomem” paliwa
    t.box((x - 1.2, 6.9, z + 2.9), (x + 1.2, 11.2, z + 3.16), 'fuel', 'window')
    t.box((x - 1.2, 6.9, z + 2.9), (x + 1.2, 7.8, z + 3.18), 'fuel_d', 'window')
    for xx in (x - 1.45, x + 1.2):
        t.box((xx, 6.7, z + 2.9), (xx + 0.25, 11.4, z + 3.26), 'glass_rim', 'rim')
    t.box((x - 1.45, 11.2, z + 2.9), (x + 1.45, 11.4, z + 3.26), 'glass_rim', 'rim')
    t.box((x - 1.45, 6.7, z + 2.9), (x + 1.45, 6.9, z + 3.26), 'glass_rim', 'rim')
    # drugie okno z boku (+x)
    t.box((x + 2.9, 7.4, z - 1.0), (x + 3.16, 10.8, z + 1.0), 'fuel', 'window2')
    # dekle: grubsze, ciemne, z łbami śrub i krzywą spoiną
    rund(t, x, z, 0.0, 1.0, 3.35, 'steel_d', 'cap')
    rund(t, x, z, 12.0, 13.0, 3.35, 'steel_d', 'cap')
    for k in range(6):
        a = k * math.pi / 3 + 0.3
        bx, bz = x + 2.7 * math.cos(a), z + 2.7 * math.sin(a)
        t.box((bx - 0.3, 13.0, bz - 0.3), (bx + 0.3, 13.3, bz + 0.3), 'steel_l', 'bolt')
    rund(t, x, z, 11.8, 12.05, 3.2, 'steel_d', 'weld')
    rund(t, x, z, 0.95, 1.2, 3.2, 'steel_d', 'weld')
    # zawór, rurka i uchwyt z drutu
    t.vcyl(x - 1.2, z, 13.0, 14.4, 0.6, 'brass', tag='valve')
    t.box((x - 2.0, 14.4, z - 0.25), (x - 0.4, 14.8, z + 0.25), 'paint_red', 'knob')
    t.vcyl(x + 1.4, z, 13.0, 13.8, 0.45, 'steel', tag='term')            # zacisk
    t.box((x - 2.6, 13.3, z - 0.15), (x - 2.3, 15.6, z + 0.15), 'wire', 'handle')
    t.box((x + 2.3, 13.3, z - 0.15), (x + 2.6, 15.6, z + 0.15), 'wire', 'handle')
    t.box((x - 2.6, 15.6, z - 0.15), (x + 2.6, 15.9, z + 0.15), 'wire', 'handle')
    # etykieta z taśmą (od boku +x, nad pasem) i rdza
    t.box((x + 3.12, 2.0, z - 1.6), (x + 3.22, 4.4, z + 1.6), 'label', 'label')
    t.box((x + 3.22, 3.0, z - 0.4), (x + 3.26, 3.4, z + 0.9), 'black', 'ink')
    tape(t, (x + 3.2, 1.6, z - 0.3), (x + 3.32, 4.8, z + 0.3))
    t.box((x - 2.2, 2.0, z + 2.95), (x - 0.6, 3.6, z + 3.06), 'rust', 'rustp')
    t.box((x + 0.8, 9.0, z - 3.06), (x + 2.2, 10.6, z - 2.95), 'rust', 'rustp')
    return t


def hrund(t, x0, x1, y, z, r, mat, tag='hrund'):
    """Poziomy walec wzdłuż osi x (przekrój ośmiokąta z dwóch prostopadłościanów)."""
    t.box((x0, y - r, z - r * 0.42), (x1, y + r, z + r * 0.42), mat, tag)
    t.box((x0, y - r * 0.42, z - r), (x1, y + r * 0.42, z + r), mat, tag)
    t.box((x0 + 0.02, y - r * 0.8, z - r * 0.8), (x1 - 0.02, y + r * 0.8, z + r * 0.8), mat, tag)


def adrenaline():
    """Adrenalina: wojskowy autowstrzykiwacz (gruby długopis). Żółty korpus z okienkiem leku i etykietą,
    niebieska zawleczka bezpieczeństwa z tyłu, pomarańczowa końcówka igły z przodu, owinięty taśmą."""
    t = Tool('med_adrenaline')
    y, z = 1.4, 8.0
    hrund(t, 3.0, 12.0, y, z, 1.35, 'adr_body', 'body')                      # korpus
    hrund(t, 12.0, 14.2, y, z, 1.15, 'adr_tip', 'tip')                       # końcówka (pomarańczowa)
    hrund(t, 14.2, 14.5, y, z, 0.6, 'steel_d', 'nozzle')
    hrund(t, 1.2, 3.0, y, z, 1.05, 'adr_cap', 'cap')                         # zawleczka (niebieska)
    t.box((0.6, y - 0.35, z - 0.35), (1.2, y + 0.35, z + 0.35), 'adr_cap', 'capend')
    t.box((6.0, y + 0.9, z - 1.42), (9.6, y + 1.25, z - 1.36), 'adr_window', 'window')  # okienko z lekiem (bok)
    t.box((6.0, y + 1.3, z - 0.9), (9.6, y + 1.38, z + 0.9), 'label', 'label')         # etykieta na wierzchu
    t.box((6.4, y + 1.38, z - 0.25), (8.2, y + 1.42, z + 0.25), 'redcross', 'stripe')
    t.box((8.6, y + 1.38, z - 0.5), (9.2, y + 1.42, z + 0.5), 'black', 'text')
    for xs in (4.2, 10.6):                                                  # taśma owinięta dookoła
        hrund(t, xs, xs + 0.8, y, z, 1.45, 'tape_g', 'tape')
    return t


def center(model):
    """Środek bryły w (8, 8, 8): w slocie i w ręce przedmiot nie siedzi przy dolnej krawędzi."""
    els = model['elements']
    for a in range(3):
        lo = min(e['from'][a] for e in els)
        hi = max(e['to'][a] for e in els)
        d = round(8 - (lo + hi) / 2, 3)
        for e in els:
            e['from'][a] = round(e['from'][a] + d, 4)
            e['to'][a] = round(e['to'][a] + d, 4)
            if 'rotation' in e:
                e['rotation']['origin'][a] = round(e['rotation']['origin'][a] + d, 4)


BUILD = {n: globals()[n] for n in NAMES}


def render(n):
    t = BUILD[n]()
    model, img, dens, nf = t.save('axon:item/med_' + n, DISPLAY, tool_rot=False)
    center(model)
    json.dump(model, open(os.path.join(OUT, 'med_%s.json' % n), 'w'), indent=1)
    Image.fromarray(img, 'RGBA').save(os.path.join(OUT, 'med_%s.png' % n))
    print(n, 'elements', len(model['elements']), 'faces', nf, 'density', dens, flush=True)


def pliki(src=None, nakladka_1_21_0=True):
    """Ścieżka w zipie -> bajty (z build/ albo z podanego katalogu)."""
    src = src or OUT
    files = {}
    for n in NAMES:
        files['assets/axon/models/block/%s.json' % n] = open(os.path.join(src, 'med_%s.json' % n), 'rb').read()
        files['assets/axon/textures/item/med_%s.png' % n] = open(os.path.join(src, 'med_%s.png' % n), 'rb').read()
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
