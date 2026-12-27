#!/usr/bin/env python3
"""Dopisuje do gotowych zipów jedno nowe stanowisko z axoncore/stations.py, bez przebudowy całej paczki.

Model jest obracany przodem na południe (jak w gen_axoncore.modele_3d), dostaje też wpis dla 1.21.2-1.21.3
(nakładka axon_1_21_0) i numer w items/barrier.json (dodaj_barrier.py). Na końcu buduje od nowa paczkę
1.21.11 z shaderami (buduj_1_21_11.py), która sprawdza wszystko przez sprawdz_paczke.py.

Użycie: python3 zrodla/dodaj_stanowisko.py stol_naprawczy
"""
import io
import json
import os
import shutil
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ZIPS = ['QualityArmory-21-axon.zip', 'QualityArmory-21-axon-1.21.11.zip']
sys.path.insert(0, HERE)

from axoncore.model import rotate_y      # noqa: E402
from axoncore.stations import S          # noqa: E402


def _json(data):
    return (json.dumps(data, indent=2, ensure_ascii=False) + '\n').encode()


def pliki(name):
    model = S[name]
    model.name = name
    model = rotate_y(model, 2)
    png = io.BytesIO()
    model.texture.save(png, 'PNG', optimize=True)
    return {
        'assets/axon/models/block/%s.json' % name: _json(model.json()),
        'assets/axon/textures/item/%s.png' % name: png.getvalue(),
        'assets/axon/items/%s.json' % name: _json({'model': {'type': 'minecraft:model', 'model': 'axon:block/' + name}}),
        'axon_1_21_0/assets/axon/models/item/%s.json' % name: json.dumps({'parent': 'axon:block/' + name}, indent=2).encode(),
    }


def dopisz(path, files):
    tmp = path + '.tmp'
    with zipfile.ZipFile(path) as src, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as dst:
        for info in src.infolist():
            if info.filename not in files:
                dst.writestr(info, src.read(info.filename))
        for fn, data in sorted(files.items()):
            zi = zipfile.ZipInfo(fn, date_time=(2026, 12, 27, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            dst.writestr(zi, data)
    shutil.move(tmp, path)


def main(names):
    from dodaj_barrier import patch as dodaj_barrier
    files = {}
    for name in names:
        files.update(pliki(name))
    for fn, data in files.items():       # kopia w modele/axoncore, jak po gen_axoncore.py
        if not fn.startswith('axon_1_21_0/'):
            path = os.path.join(ROOT, 'modele', 'axoncore', fn)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, 'wb').write(data)
    for zip_name in ZIPS:
        path = os.path.join(ROOT, zip_name)
        dopisz(path, files)
        dodaj_barrier(path)
        print('dopisano', ', '.join(names), 'do', zip_name)
    import buduj_1_21_11
    return buduj_1_21_11.main()


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
