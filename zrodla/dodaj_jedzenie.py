#!/usr/bin/env python3
"""Dopisuje do gotowych zipów własne jedzenie AxonCore axon:<nazwa> (konserwa, bigos, pierogi, suchary,
konfitura): modele 3D z build/, najpierw python3 gen_jedzenie.py. Kopiuje je też do ../modele/axoncore/.
Pełna przebudowa (build_pack.py -> gen_axoncore.pliki()) robi to samo."""
import os, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_jedzenie

ZIPY = ['QualityArmory-21-axon.zip', 'QualityArmory-21-axon-1.21.11.zip', 'QualityArmory-21-axon-1.21.11-shadery.zip']


def patch(path):
    with zipfile.ZipFile(path) as z:
        overlay = any(n.startswith('axon_1_21_0/') for n in z.namelist())
    files = gen_jedzenie.pliki(nakladka_1_21_0=overlay)
    tmp = path + '.tmp'
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            if info.filename not in files:
                zout.writestr(info, zin.read(info.filename))
        for fn, data in sorted(files.items()):
            zi = zipfile.ZipInfo(fn, date_time=(2026, 12, 25, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            zout.writestr(zi, data)
    os.replace(tmp, path)
    print('jedzenie: %s, %d plików' % (os.path.basename(path), len(files)))


def do_modeli():
    root = os.path.join(HERE, '..', 'modele', 'axoncore')
    for fn, data in gen_jedzenie.pliki(nakladka_1_21_0=False).items():
        p = os.path.join(root, fn)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'wb').write(data)


if __name__ == '__main__':
    zips = sys.argv[1:] or [os.path.join(HERE, '..', n) for n in ZIPY]
    for z in zips:
        patch(z)
    do_modeli()
    import subprocess
    subprocess.run([sys.executable, os.path.join(HERE, 'sprawdz_paczke.py')] + zips, check=True)
