#!/usr/bin/env python3
"""Czcionka axon:ui2 dla okien UI v2 (AxonItems, pl.axonitems.gui.ui.Ui2; shader: axon_ui2.glsl).

Każdy znak to glif 1 × 1 px, a kolor jego jedynego teksela mówi shaderowi, jak duże pudełko narysować:
R = szerokość / 4 - 1 (0..159), G = wysokość / 4 - 1 (0..95), B = 90, A = 245 (znacznik).
Znak dla (i, j) to U+100000 + j * 160 + i (prywatna płaszczyzna 16), czyli 15 360 znaków.
Ikony (rodzaj 11) używają tej samej czcionki: R = numer ikony, G = 0.

Dokładane do paczek przez dodaj_shadery.py (CI), więc nie trzeba ręcznie łatać zipów.
"""
import io
import json

from PIL import Image

COLS = 160
ROWS = 96
FIRST = 0x100000
MARK_B = 90
MARK_A = 245


def _png():
    img = Image.new('RGBA', (COLS, ROWS))
    px = img.load()
    for j in range(ROWS):
        for i in range(COLS):
            px[i, j] = (i, j, MARK_B, MARK_A)
    out = io.BytesIO()
    img.save(out, 'PNG', optimize=True)
    return out.getvalue()


def _font():
    rows = [''.join(chr(FIRST + j * COLS + i) for i in range(COLS)) for j in range(ROWS)]
    return json.dumps({'providers': [
        {'type': 'bitmap', 'file': 'axon:font/ui2/rozmiary.png', 'height': 1, 'ascent': 0, 'chars': rows},
    ]}, ensure_ascii=True).encode()


def files():
    return {
        'assets/axon/font/ui2.json': _font(),
        'assets/axon/textures/font/ui2/rozmiary.png': _png(),
    }


if __name__ == '__main__':
    for name, data in files().items():
        print(name, len(data))
