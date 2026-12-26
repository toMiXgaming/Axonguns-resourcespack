#!/usr/bin/env python3
"""Dopisuje do gotowych zipów rzeczy do padnięcia i ciał graczy (Axon-items):
- adrenalinę axon:adrenaline (model 3D z build/, najpierw python3 gen_medyczne.py adrenaline),
- kręcące się kółko axon:rozpoznawanie (najpierw python3 gen_rozpoznawanie.py).
Pełna przebudowa (gen_axoncore.pliki()) bierze to samo z build/."""
import json, os, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_medyczne, gen_rozpoznawanie

ZIPY = ['QualityArmory-21-axon.zip', 'QualityArmory-21-axon-1.21.11.zip', 'QualityArmory-21-axon-1.21.11-shadery.zip']


def pliki(nakladka_1_21_0=True):
    src = gen_medyczne.OUT
    n = 'adrenaline'
    files = {
        'assets/axon/models/block/%s.json' % n: open(os.path.join(src, 'med_%s.json' % n), 'rb').read(),
        'assets/axon/textures/item/med_%s.png' % n: open(os.path.join(src, 'med_%s.png' % n), 'rb').read(),
        'assets/axon/items/%s.json' % n: json.dumps({'model': {'type': 'minecraft:model', 'model': 'axon:block/' + n}}, indent=2).encode(),
    }
    if nakladka_1_21_0:
        files['axon_1_21_0/assets/axon/models/item/%s.json' % n] = json.dumps({'parent': 'axon:block/' + n}, indent=2).encode()
    files.update(gen_rozpoznawanie.pliki())
    return files


def patch(path):
    with zipfile.ZipFile(path) as z:
        overlay = any(x.startswith('axon_1_21_0/') for x in z.namelist())
    files = pliki(overlay)
    tmp = path + '.tmp'
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            if info.filename not in files:
                zout.writestr(info, zin.read(info.filename))
        for fn, data in sorted(files.items()):
            zi = zipfile.ZipInfo(fn, date_time=(2026, 12, 26, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            zout.writestr(zi, data)
    os.replace(tmp, path)
    print('padniecie: %s, %d plików' % (os.path.basename(path), len(files)))


if __name__ == '__main__':
    zips = sys.argv[1:] or [os.path.join(HERE, '..', n) for n in ZIPY]
    for z in zips:
        patch(z)
    import subprocess
    subprocess.run([sys.executable, os.path.join(HERE, 'sprawdz_paczke.py')] + zips, check=True)
