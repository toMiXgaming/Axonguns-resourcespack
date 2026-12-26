#!/usr/bin/env python3
"""Kręcące się kółko „Rozpoznawanie…” (axon:rozpoznawanie): zaślepka w oknie ciała gracza w Axon-items,
dopóki przedmiot się nie rozpozna. Płaski przedmiot 16x16 z animowaną teksturą (12 klatek, pełny obrót w 0,6 s).

python3 gen_rozpoznawanie.py  ->  build/rozpoznawanie.png (+ .png.mcmeta)"""
import json, math, os, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'build')
FRAMES = 12
DOTS = 8
SS = 8   # nadpróbkowanie


def frame(k):
    big = Image.new('RGBA', (16 * SS, 16 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    c = 8 * SS
    for i in range(DOTS):
        # kropka „głowy” obraca się; pozostałe gasną za nią jak ogon
        age = (i - k * DOTS / FRAMES) % DOTS
        a = 2 * math.pi * i / DOTS - math.pi / 2
        x, y = c + math.cos(a) * 5.2 * SS, c + math.sin(a) * 5.2 * SS
        t = 1 - age / DOTS
        r = (1.0 + 0.9 * t) * SS
        col = (int(150 + 105 * t), int(160 + 95 * t), int(170 + 70 * t), int(70 + 185 * t))
        d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    return big.resize((16, 16), Image.LANCZOS)


def build():
    os.makedirs(OUT, exist_ok=True)
    strip = Image.new('RGBA', (16, 16 * FRAMES))
    for k in range(FRAMES):
        strip.paste(frame(k), (0, 16 * k))
    strip.save(os.path.join(OUT, 'rozpoznawanie.png'))
    print('rozpoznawanie: %d klatek' % FRAMES)


def pliki(src=None, nakladka_1_21_0=True):
    src = src or OUT
    model = json.dumps({'parent': 'minecraft:item/generated', 'textures': {'layer0': 'axon:item/rozpoznawanie'}}, indent=2).encode()
    files = {
        'assets/axon/textures/item/rozpoznawanie.png': open(os.path.join(src, 'rozpoznawanie.png'), 'rb').read(),
        'assets/axon/textures/item/rozpoznawanie.png.mcmeta': json.dumps(
            {'animation': {'frametime': 1, 'interpolate': False}}, indent=2).encode(),
        'assets/axon/models/item/rozpoznawanie.json': model,
        'assets/axon/items/rozpoznawanie.json': json.dumps(
            {'model': {'type': 'minecraft:model', 'model': 'axon:item/rozpoznawanie'}}, indent=2).encode(),
    }
    return files


if __name__ == '__main__':
    build()
