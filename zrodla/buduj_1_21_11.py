#!/usr/bin/env python3
"""Buduje QualityArmory-21-axon-1.21.11-shadery.zip z domyślnej paczki QualityArmory-21-axon.zip.

Domyślna paczka ma shadery AxonMap w formacie 1.21.4 (zrodla/shadery), których 1.21.11 nie kompiluje.
Ten skrypt kopiuje całą paczkę, usuwa z niej assets/minecraft/shaders/ i wstawia shadery
z zrodla/shadery_1_21_11 (ta sama logika: mapa, kursor, sprity, zegar klienta, chowanie HUD,
tylko nagłówki w formacie 1.21.11: bloki UBO zamiast pojedynczych uniformów i nowa mgła).
pack.mcmeta dostaje min_format = max_format = 75 (tylko 1.21.11).
"""
import json
import os
import sys
import zipfile


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, 'QualityArmory-21-axon.zip')
OUT = os.path.join(ROOT, 'QualityArmory-21-axon-1.21.11-shadery.zip')
SHADERS = os.path.join(HERE, 'shadery_1_21_11')
TARGET = 'assets/minecraft/shaders/core/'
INCLUDE = 'assets/minecraft/shaders/include/'
DESCRIPTION = 'AXON 1.21.11: nowe modele broni na bazie QualityGuns 2.1.9 (shadery w formacie 1.21.11)'


def main():
    with zipfile.ZipFile(SRC) as src, zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as dst:
        for info in src.infolist():
            if info.filename.startswith('assets/minecraft/shaders/') or info.filename == 'pack.mcmeta':
                continue
            dst.writestr(info, src.read(info.filename))
        mcmeta = {'pack': {'min_format': 75, 'max_format': 75, 'description': DESCRIPTION},
                  # Sodium rysuje bloki sam; terrain.vsh (zamrożony świat) działa tylko w czystym kliencie,
                  # a AxonItems nie zamraża świata klientom z modami. Bez tego Sodium pokazuje czerwony komunikat.
                  'sodium': {'ignored_shaders': ['terrain.vsh']}}
        dst.writestr('pack.mcmeta', json.dumps(mcmeta, indent=2, ensure_ascii=False) + '\n')
        for name in sorted(os.listdir(SHADERS)):
            # *.glsl to wspólne kawałki (#moj_import <minecraft:...>), reszta to shadery core
            target = INCLUDE if name.endswith('.glsl') else TARGET
            with open(os.path.join(SHADERS, name), 'rb') as f:
                dst.writestr(target + name, f.read())
    print('zapisano', os.path.basename(OUT))
    from usun_qa import patch as usun_qa
    usun_qa(OUT)
    from atlas_bloku import patch as atlas_bloku
    from dodaj_barrier import patch as dodaj_barrier
    atlas_bloku(OUT)
    from wnetrze_bloku import patch as wnetrze_bloku
    wnetrze_bloku(OUT)
    dodaj_barrier(OUT)
    from gen_axonguns import patch as axonguns
    axonguns(OUT)
    from gen_luski import patch as luski   # łuski AxonGuns axon:luska_* (gen_luski.py)
    luski(OUT)
    from gen_bloki_bazowe import patch as bloki_bazowe   # bloki bazowe P1–P5 i młotek AxonPlot (gen_bloki_bazowe.py)
    bloki_bazowe(OUT)
    from gen_spiwor import patch as spiwor   # śpiwór AxonPlot: polówka ze śpiworem zamiast red_bed (gen_spiwor.py)
    spiwor(OUT)
    sys.path.insert(0, HERE)
    from sprawdz_paczke import main as sprawdz
    return sprawdz([SRC, OUT])


if __name__ == '__main__':
    sys.exit(main())
