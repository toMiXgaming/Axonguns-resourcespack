#!/usr/bin/env python3
"""Dopisuje do gotowych zipów tekstury stopni zużycia broni (gen.py: build/<broń>_z1..z3.png)
i przebudowuje definicję axon:bron (gen_axonguns.patch), która wybiera je drugim floatem
custom_model_data (AxonGuns: 0 jak nowa ... 3 zajechana). Pełna przebudowa build_pack.py robi to samo.
Użycie: python3 zrodla/dodaj_zuzycie.py [zip ...]   (bez argumentów: trzy zipy w katalogu głównym repo)."""
import os, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
ZIPY = ['QualityArmory-21-axon.zip', 'QualityArmory-21-axon-1.21.11.zip', 'QualityArmory-21-axon-1.21.11-shadery.zip']
TEX = 'assets/qualityarmory/textures/axon/%s_z%d.png'


def pliki():
    from gen import BUILDERS
    out = {}
    for g in BUILDERS:
        for L in (1, 2, 3):
            p = os.path.join(HERE, 'build', '%s_z%d.png' % (g, L))
            if os.path.exists(p):
                out[TEX % (g, L)] = open(p, 'rb').read()
    return out


def patch(path, new):
    tmp = path + '.tmp'
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            if info.filename not in new:
                zout.writestr(info, zin.read(info.filename))
        for k in sorted(new):
            zi = zipfile.ZipInfo(k, date_time=(2026, 12, 23, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            zout.writestr(zi, new[k])
    os.replace(tmp, path)


def main():
    from gen_axonguns import patch as axonguns
    from sprawdz_paczke import main as sprawdz
    new = pliki()
    paths = sys.argv[1:] or [os.path.join(ROOT, n) for n in ZIPY]
    for p in paths:
        patch(p, new)
        print('dodaj_zuzycie: %s, %d tekstur' % (os.path.basename(p), len(new)))
        axonguns(p)
    return sprawdz(paths)


if __name__ == '__main__':
    sys.exit(main())
