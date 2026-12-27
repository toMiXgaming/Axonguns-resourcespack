#!/usr/bin/env python3
"""Buduje zrodla/shadery_1_21_6 (1.21.6-1.21.8) i zrodla/shadery_1_21_9 (1.21.9-1.21.10) z shadery_1_21_11.

Te wersje różnią się od 1.21.11 tylko w kilku miejscach vanilli (#version 150 przed 1.21.9, układ bloków
Globals i DynamicTransforms, teren bez chunksection, brak block.vsh), więc nakładamy na nasze shadery
różnicę vanilli (git merge-file) i poprawiamy dwa miejsca, których sama różnica nie obejmie.

Użycie (po każdej zmianie w shadery_1_21_11):
  python3 zrodla/shadery_starsze.py <katalog z jarami klienta 1.21.8.jar, 1.21.10.jar i 1.21.11.jar>
Jary klienta: https://piston-meta.mojang.com/mc/game/version_manifest_v2.json
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, 'shadery_1_21_11')
TARGETS = {'shadery_1_21_6': '1.21.8', 'shadery_1_21_9': '1.21.10'}
CORE = 'assets/minecraft/shaders/core/'
OLD_GLOBALS = """layout(std140) uniform Globals {
    vec2 ScreenSize;
    float GlintAlpha;
    float GameTime;
    int MenuBlurRadius;
};"""


def vanilla(jar, name):
    try:
        return jar.read(CORE + name).decode('utf-8')
    except KeyError:
        return None


def merge(ours, base, theirs):
    with tempfile.TemporaryDirectory() as tmp:
        paths = []
        for i, text in enumerate((ours, base, theirs)):
            paths.append(os.path.join(tmp, str(i)))
            with open(paths[-1], 'w', encoding='utf-8') as f:
                f.write(text)
        return subprocess.run(['git', 'merge-file', '-p', *paths], capture_output=True, text=True).stdout


def fix(name, text):
    """Dwa miejsca, których różnica vanilli nie obejmuje."""
    if name == 'position_tex_color.vsh':
        # Ten shader deklaruje bloki sam (bez moj_import), więc podmieniamy układ Globals.
        text, n = re.subn(r'layout\(std140\) uniform Globals \{\n.*?\n\};', OLD_GLOBALS, text, flags=re.S)
        assert n == 1, name
    if name == 'terrain.vsh':
        text, n = re.subn(r'<<<<<<<.*?>>>>>>>[^\n]*\n', (
            '    vec3 pos = Position + ModelOffset;\n'
            '    gl_Position = axonWorldProj(ProjMat) * axonWorldView(ModelViewMat, ProjMat) * vec4(pos, 1.0);\n'
            '    if (axonHideWorld(ProjMat)) gl_Position = AXON_HIDDEN;   // pod oknem świata nie widać\n'),
            text, flags=re.S)
        assert n == 1, name
        # vanilla bez globals.glsl, a zamrożenie świata potrzebuje GameTime
        text = text.replace('#moj_import <minecraft:axon_freeze.glsl>',
                            '#moj_import <minecraft:globals.glsl>\n#moj_import <minecraft:axon_freeze.glsl>')
    assert '<<<<<<<' not in text, name
    return text


def main(jars):
    with zipfile.ZipFile(os.path.join(jars, '1.21.11.jar')) as base_jar:
        for folder, version in TARGETS.items():
            out = os.path.join(HERE, folder)
            shutil.rmtree(out, ignore_errors=True)
            os.makedirs(out)
            with zipfile.ZipFile(os.path.join(jars, version + '.jar')) as jar:
                for name in sorted(os.listdir(BASE)):
                    with open(os.path.join(BASE, name), encoding='utf-8') as f:
                        ours = f.read()
                    if not name.endswith('.glsl'):
                        theirs = vanilla(jar, name)
                        if theirs is None:
                            continue        # block.vsh nie ma przed 1.21.11
                        ours = fix(name, merge(ours, vanilla(base_jar, name), theirs))
                    with open(os.path.join(out, name), 'w', encoding='utf-8') as f:
                        f.write(ours)
            print('zapisano', folder)


if __name__ == '__main__':
    main(sys.argv[1])
