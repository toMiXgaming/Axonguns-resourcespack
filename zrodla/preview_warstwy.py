#!/usr/bin/env python3
"""Podgląd pancerzy na postaci (przód, tył) i ikon: preview_warstwy.py <plik.png> [zestaw ...]"""
import json, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from render import load_model, box_quads, Canvas, draw, ortho_view, fit_ortho, light_preview
from gen_warstwy import build, ZESTAWY, HEAD, BODY, ARM, LEG
from gen_pancerze_ikony import ikona, CZESCI

NAZWY = {'tulacz': 'Poziom 1  Tułacz', 'zlomiarz': 'Poziom 2  Złomiarz', 'lowca': 'Poziom 2  Łowca',
         'cien': 'Poziom 3  Cień', 'lis': 'Poziom 3  Lis', 'ranger': 'Poziom 3  Ranger',
         'ghillie': 'Poziom 3  Ghillie', 'legion': 'Poziom 4  Legion', 'bastion': 'Poziom 5  Bastion'}


def element(f, t, rects, mirror=False, tex='#a'):
    """Pudełko postaci z mapowaniem ścian jak w skórce (front = north, prawa ręka = +x)."""
    faces = {'north': 'front', 'south': 'back', 'east': 'right', 'west': 'left', 'up': 'top', 'down': 'bottom'}
    if mirror:
        faces['east'], faces['west'] = 'left', 'right'
    out = {}
    for face, name in faces.items():
        x0, y0, x1, y1 = rects[name]
        u0, v0, u1, v1 = x0 / 4, y0 / 2, x1 / 4, y1 / 2       # 64x32 -> 0..16
        if mirror:
            u0, u1 = u1, u0
        if face == 'up':
            u0, v0, u1, v1 = u1, v1, u0, v0
        out[face] = {'uv': [u0, v0, u1, v1], 'texture': tex}
    return {'from': f, 'to': t, 'faces': out}


def inflate(f, t, d):
    return [v - d for v in f], [v + d for v in t]


HEADB = ([4, 24, 4], [12, 32, 12])
BODYB = ([4, 12, 6], [12, 24, 10])
ARMS = (([12, 12, 6], [16, 24, 10], False), ([0, 12, 6], [4, 24, 10], True))
LEGS = (([8, 0, 6], [12, 12, 10], False), ([4, 0, 6], [8, 12, 10], True))


def man():
    quads = []
    skin, shirt, pants = (176, 138, 108), (96, 98, 100), (70, 74, 84)
    quads += box_quads(*HEADB, skin) + box_quads(*BODYB, shirt)
    for f, t, _ in ARMS:
        quads += box_quads(f, t, skin)
    for f, t, _ in LEGS:
        quads += box_quads(f, t, pants)
    # oczy
    quads += box_quads([5.5, 27, 3.9], [7, 28, 4], (60, 70, 90)) + box_quads([9, 27, 3.9], [10.5, 28, 4], (60, 70, 90))
    return quads


def armor_quads(name, tmp):
    l1, l2 = build(name)
    p1, p2 = os.path.join(tmp, name + '.png'), os.path.join(tmp, name + '_n.png')
    l1.save(p1)
    l2.save(p2)
    els = [element(*inflate(*HEADB, 1.0), HEAD, tex='#a'), element(*inflate(*BODYB, 0.9), BODY, tex='#a')]
    els += [element(*inflate(f, t, 0.8), ARM, m, '#a') for f, t, m in ARMS]
    els += [element(*inflate(f, t, 0.9), LEG, m, '#a') for f, t, m in LEGS]
    els += [element(*inflate(*BODYB, 0.45), BODY, tex='#b')]
    els += [element(*inflate(f, t, 0.4), LEG, m, '#b') for f, t, m in LEGS]
    path = os.path.join(tmp, name + '.json')
    json.dump({'textures': {'a': 'a', 'b': 'b'}, 'elements': els}, open(path, 'w'))
    return load_model(path, lambda ref: p1 if ref == 'a' else p2)[1]


def widok(quads, yaw, W, H):
    cv = Canvas(W, H, grad=((92, 96, 104), (52, 54, 62)))
    R = ortho_view(yaw, 9)
    fit = [dict(P=np.array([[-2, -2, 2], [18, 34, 14]], float))]
    xf, pr, s = fit_ortho(fit, R, W, H, margin=0.06)
    draw(cv, quads, xf, pr, light_preview)
    return cv.image()


def main():
    out = sys.argv[1]
    sets = sys.argv[2:] or list(ZESTAWY)
    W, H, IK = 260, 400, 128
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
    except OSError:
        font = ImageFont.load_default()
    cell_w = W * 2 + IK * 2 + 24
    cols = 3 if len(sets) > 3 else len(sets)
    rows = (len(sets) + cols - 1) // cols
    sheet = Image.new('RGB', (cell_w * cols + 12 * (cols - 1), (H + 34) * rows), (30, 32, 38))
    tmp = tempfile.mkdtemp()
    for i, z in enumerate(sets):
        ox, oy = (cell_w + 12) * (i % cols), (H + 34) * (i // cols)
        ImageDraw.Draw(sheet).text((ox + 10, oy + 7), NAZWY[z], fill=(240, 232, 210), font=font)
        quads = man() + armor_quads(z, tmp)
        sheet.paste(widok(quads, 205, W, H), (ox, oy + 34))
        sheet.paste(widok(quads, 25, W, H), (ox + W, oy + 34))
        for j, czesc in enumerate(CZESCI):
            elem = 'spodnie' if (z == 'ghillie' and czesc == 'ochraniacze') else czesc
            tile = Image.new('RGBA', (IK, IK), (139, 139, 139, 255))
            tile.alpha_composite(ikona(z, czesc).resize((IK, IK), Image.NEAREST))
            sheet.paste(tile.convert('RGB'), (ox + 2 * W + 8 + (j % 2) * (IK + 6), oy + 90 + (j // 2) * (IK + 6)))
    sheet.save(out)


if __name__ == '__main__':
    main()
