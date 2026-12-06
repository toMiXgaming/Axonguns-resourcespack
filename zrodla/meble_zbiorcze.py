"""Zbiorcze modele mebli AXON-Structure: jeden model zamiast 2-6 sąsiednich.

Galeria ma ponad tysiąc regałów sklepowych stojących w rzędach i piętrami; każdy był osobną encją
item_display, co dławiło klienta. Struktury stawiają teraz w środku rzędu jeden nośnik (config
AXON-Structure, meble.bloki), a resztę kratek wypełniają barierą. Model jest kopią mebla z wyposażenia
v4 przesuniętą o -16/0/+16 w osi x (rząd jest zawsze prostopadły do kierunku bloku, więc obrót
modelu go nie psuje) i/lub o +16 w osi y.
"""
import copy
import json

ZBIORCZE = {   # nazwa: (mebel bazowy, szerokość w kratkach, wysokość w kratkach)
    'regal_sklepowy_3x2': ('regal_sklepowy', 3, 2),
    'regal_sklepowy_3x1': ('regal_sklepowy', 3, 1),
    'regal_sklepowy_1x2': ('regal_sklepowy', 1, 2),
    'lada_3': ('lada', 3, 1),
    'regal_3x1': ('regal', 3, 1),
    'regal_1x2': ('regal', 1, 2),
    'lawka_3': ('lawka', 3, 1),
}


def _scal(model, szer, wys):
    elementy = []
    for dx in {3: (-16, 0, 16), 1: (0,)}[szer]:
        for dy in range(0, 16 * wys, 16):
            for e in model['elements']:
                e = copy.deepcopy(e)
                for k in ('from', 'to'):
                    e[k][0] = max(-16, min(32, e[k][0] + dx))
                    e[k][1] += dy
                if 'rotation' in e:
                    e['rotation']['origin'][0] += dx
                    e['rotation']['origin'][1] += dy
                elementy.append(e)
    wynik = {k: v for k, v in model.items() if k != 'elements'}
    wynik['elements'] = elementy
    return wynik


def pliki(zasoby):
    """Modele i definicje przedmiotów zbiorczych z modeli mebli w `zasoby` (ścieżka -> bajty)."""
    out = {}
    for nazwa, (baza, szer, wys) in ZBIORCZE.items():
        model = json.loads(zasoby['assets/axon/models/block/%s.json' % baza])
        out['assets/axon/models/block/%s.json' % nazwa] = json.dumps(_scal(model, szer, wys)).encode()
        out['assets/axon/items/%s.json' % nazwa] = json.dumps(
            {'model': {'type': 'minecraft:model', 'model': 'axon:block/' + nazwa}}).encode()
    return out
