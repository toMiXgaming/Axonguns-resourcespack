#!/usr/bin/env python3
"""Buduje AXON Shaders (Iris): przenosi shader napisów z paczki serwera i pakuje zip.

Iris z wczytanym shaderpackiem ignoruje shadery core paczki zasobów w świecie, a napisy (minimapa, kompas,
pełna mapa, okna AxonOverlay/AxonItems, menu AxonGuns) rysuje programem gbuffers_entities_translucent.
Ten skrypt bierze rendertype_text.vsh/.fsh z paczki (zrodla/shadery), zamienia je na funkcje
i dokleja do programu gbuffers_entities_translucent: wierzchołki rozpoznane przez logikę paczki idą na
warstwę colortex7 (kolory jak w vanilli, nakładana w final), reszta przez zwykłe cieniowanie shadera.

Użycie: python3 buduj_axon_shaders.py <katalog AXON-Shaders> <paczka/zrodla/shadery> <wyjście.zip>
"""
import os
import re
import sys
import zipfile

SRC, VAN, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
SKIP_IMPORTS = {'fog.glsl', 'light.glsl'}


def inline(name, seen):
    text = open(os.path.join(VAN, name), encoding='utf-8').read()
    out = []
    for line in text.split('\n'):
        m = re.match(r'\s*#moj_import\s*<(?:minecraft:)?([\w./]+)>', line)
        if m:
            inc = m.group(1)
            if inc in SKIP_IMPORTS or inc in seen:
                continue
            seen.add(inc)
            out.append(inline(inc, seen))
            continue
        out.append(line)
    return '\n'.join(out)


def port(name, stage):
    src = inline(name, set())
    lines = []
    for line in src.split('\n'):
        s = line.strip()
        if s.startswith('#version') or s.startswith('invariant gl_Position'):
            continue
        if re.match(r'uniform\s', s):
            continue
        if stage == 'v':
            if re.match(r'in\s+(\w+)\s+(\w+)\s*;', s):
                continue   # atrybuty wierzchołka: zmienne globalne z nagłówka
        elif s == 'out vec4 fragColor;':
            lines.append('vec4 fragColor;')
            continue
        line = line.replace('flat out vec3 axonCC;', 'flat out vec4 axonCC;')
        line = line.replace('flat in vec3 axonCC;', 'flat in vec4 axonCC;')
        lines.append(line)
    text = '\n'.join(lines)
    text = re.sub(r'\bvoid\s+main\s*\(\s*\)', 'void axon_vanilla_main()', text)
    if stage == 'v':
        std = 'gl_Position = ProjMat * ModelViewMat * vec4(Position, 1.0);'
        i = text.index('void axon_vanilla_main()')
        j = text.index(std, i)
        text = text[:j] + 'gl_Position = axon_std_pos;' + text[j + len(std):]
    else:
        old = 'vec4 color = texture(Sampler0, texCoord0) * vertexColor * ColorModulator;'
        new = ('vec4 axon_t = texture(Sampler0, texCoord0);\n'
               '    if (axon_t.g == 0.0 && axon_t.b == 0.0) axon_t = axon_t.rrrr;   // czcionka TTF (TEXT_INTENSITY)\n'
               '    vec4 color = axon_t * vertexColor * ColorModulator;')
        assert old in text, 'linia koloru w rendertype_text.fsh'
        text = text.replace(old, new)
    return text


def lib(names, globs):
    """Biblioteki GLSL paczki (bez uniformów) jako jeden plik; globs: zmienne, które w vanilli są varyingami."""
    seen = set(names)
    body = '\n'.join(inline(n, seen) for n in names)
    body = '\n'.join(l for l in body.split('\n') if not re.match(r'\s*uniform\s', l))
    return ('// Wygenerowane przez buduj_axon_shaders.py z ' + ', '.join(names) + ' paczki AXON. Nie edytuj ręcznie.\n'
            + globs + body + '\n')


GS_GLOBS = 'vec4 axonGsA;\nvec4 axonGsB;\nvec2 axonGsP;\n'


HEAD_V = '''// Wygenerowane przez buduj_axon_shaders.py z rendertype_text.vsh paczki AXON. Nie edytuj ręcznie.
uniform sampler2D gtexture;
uniform sampler2D lightmap;
#define Sampler0 gtexture
#define Sampler2 lightmap
#define ModelViewMat gl_ModelViewMatrix
#define ProjMat gl_ProjectionMatrix
vec3 Position;
vec4 Color;
vec2 UV0;
ivec2 UV2;
vec3 Normal;
float GameTime;
vec2 ScreenSize;
vec4 axon_std_pos;
const int FogShape = 0;
float fog_distance(vec3 pos, int shape) { return 0.0; }
'''

MAIN_V = '''
void main() {
    vec4 ax_vp = gl_ModelViewMatrix * gl_Vertex;
    vec4 ax_pos = gl_ProjectionMatrix * ax_vp;
    Position = gl_Vertex.xyz;
    Color = gl_Color;
    UV0 = gl_MultiTexCoord0.xy;
    UV2 = ivec2(gl_MultiTexCoord1.xy + 0.5);
    Normal = gl_Normal;
    GameTime = float(worldTime) / 24000.0;
    ScreenSize = vec2(viewWidth, viewHeight);
    axon_std_pos = ProjMat * ModelViewMat * vec4(Position, 1.0);
    if (axonGsItem(gl_ProjectionMatrix)) {
        // ikonka przedmiotu (warsztat, panel, akcesoria), broń albo linia okna AXON (ItemDisplay w oku gracza)
        axonCC.w = axonGsA.x > 0.5 ? 3.0 : 2.0;
        texCoord0 = (gl_TextureMatrix[0] * gl_MultiTexCoord0).xy;
        axonSpriteA[0] = axonGsA;
        axonSpriteB[0] = axonGsB;
        axonHudLocal = axonGsP;
        return;
    }
    axon_vanilla_main();
    bool owned = axonMap == 1 || axonHud != 0 || axonMiniA.z > 0.5 || gl_Position != axon_std_pos;
    if (owned) {
        axonCC.w = 1.0;
        return;
    }
    // Zwykła przezroczysta encja: dane cieniowania jadą w nieużywanych tu zmiennych AXON (limit varyingów).
    gl_Position = (axonOpen && length(ax_vp.xyz) > AX_UI_RANGE) ? vec4(2.0, 2.0, 2.0, 1.0) : ax_pos;   // ikonki okna zostają
    axonCC.w = 0.0;
    texCoord0 = (gl_TextureMatrix[0] * gl_MultiTexCoord0).xy;
    axonSm = ax_vp.xyz;
    vertexColor = gl_Color;
    axonHudLocal = ax_lm((gl_TextureMatrix[1] * gl_MultiTexCoord1).xy);
    axonSpriteA[0] = vec4(normalize(gl_NormalMatrix * gl_Normal), 0.0);
}
'''

HEAD_F = '''// Wygenerowane przez buduj_axon_shaders.py z rendertype_text.fsh paczki AXON. Nie edytuj ręcznie.
uniform sampler2D gtexture;
uniform vec4 entityColor;
#define Sampler0 gtexture
float GameTime;
vec2 ScreenSize;
const vec4 ColorModulator = vec4(1.0);
const float FogStart = 0.0;
const float FogEnd = 1.0;
const vec4 FogColor = vec4(0.0);
vec4 linear_fog(vec4 c, float d, float s, float e, vec4 fc) { return c; }
'''

MAIN_F = '''
layout(location = 0) out vec4 outColor;
layout(location = 1) out vec4 outAxon;
/* RENDERTARGETS: 0,7 */

void main() {
    GameTime = float(worldTime) / 24000.0;
    ScreenSize = vec2(viewWidth, viewHeight);
    outColor = vec4(0.0);
    outAxon = vec4(0.0);
    if (axonCC.w > 2.5) {
        // linia menu akcesoriów AxonGuns
        axonGsA = axonSpriteA[0];
        axonGsB = axonSpriteB[0];
        axonGsP = axonHudLocal;
        outAxon = axonGsLink();
        if (outAxon.a < 0.004) discard;
        return;
    }
    if (axonCC.w > 1.5) {
        // ikonka przedmiotu okna AXON: kolor i światło jak w paczce
        vec4 ic = texture(gtexture, texCoord0) * vertexColor;
        if (ic.a < 0.1) discard;
        outAxon = ic;
        return;
    }
    if (axonCC.w > 0.5) {
        axon_vanilla_main();
        outAxon = fragColor;
        return;
    }
    // Test alfy Irisa jest wyłączony dla tego programu (zabijałby warstwę AXON), więc robimy go tu.
    vec4 albedo = texture(gtexture, texCoord0) * vertexColor;
    if (!(albedo.a > 0.1)) discard;
    vec3 lin = pow(albedo.rgb, vec3(2.2));
    lin = mix(lin, pow(entityColor.rgb, vec3(2.2)), entityColor.a);
    if (axonOpen) {
        // pełne okno AXON: przezroczysta ikonka przedmiotu na warstwie okna
        outAxon = vec4(ax_uiItemShade(albedo.rgb, normalize(axonSpriteA[0].xyz)), albedo.a);
        return;
    }
    vec3 n = normalize(axonSpriteA[0].xyz);
    if (!gl_FrontFacing) n = -n;
    float sunVis;
    vec3 c = ax_shade(lin, n, axonHudLocal, axonSm, MAT_ENTITY, 0.0, sunVis);
    outColor = vec4(c, albedo.a);
}
'''


def main():
    sh = os.path.join(SRC, 'shaders')
    os.makedirs(os.path.join(sh, 'lib', 'axon'), exist_ok=True)
    with open(os.path.join(sh, 'lib', 'axon', 'text_v.glsl'), 'w', encoding='utf-8') as f:
        f.write(HEAD_V + port('rendertype_text.vsh', 'v') + '\n#include "/lib/axon/gs_v.glsl"\n' + MAIN_V)
    with open(os.path.join(sh, 'lib', 'axon', 'text_f.glsl'), 'w', encoding='utf-8') as f:
        f.write(HEAD_F + port('rendertype_text.fsh', 'f') + '\n#include "/lib/axon/gs_f.glsl"\n' + MAIN_F)
    with open(os.path.join(sh, 'lib', 'axon', 'gs_v.glsl'), 'w', encoding='utf-8') as f:
        f.write(lib(['axon_gs.glsl', 'axon_gs_item.glsl'], GS_GLOBS))
    with open(os.path.join(sh, 'lib', 'axon', 'gs_f.glsl'), 'w', encoding='utf-8') as f:
        f.write(lib(['axon_gs.glsl', 'axon_gs_link.glsl'], GS_GLOBS))
    with open(os.path.join(sh, 'gbuffers_entities_translucent.vsh'), 'w', encoding='utf-8') as f:
        f.write('#version 330 compatibility\n// AXON Shaders: przezroczyste encje + napisy, mapy i okna paczki AXON\n'
                '#include "/lib/settings.glsl"\n#include "/lib/common.glsl"\n#include "/lib/axon/text_v.glsl"\n')
    with open(os.path.join(sh, 'gbuffers_entities_translucent.fsh'), 'w', encoding='utf-8') as f:
        f.write('#version 330 compatibility\n// AXON Shaders: przezroczyste encje + napisy, mapy i okna paczki AXON\n'
                '#define AX_USE_SHADOWS\n#include "/lib/settings.glsl"\n#include "/lib/common.glsl"\n'
                '#include "/lib/forward.glsl"\n#include "/lib/axon/text_f.glsl"\n')
    if OUT != '-':
        if os.path.exists(OUT):
            os.remove(OUT)
        with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
            for root, _, files in os.walk(SRC):
                for fn in sorted(files):
                    p = os.path.join(root, fn)
                    z.write(p, os.path.relpath(p, SRC))
        print('zapisano', OUT)


if __name__ == '__main__':
    main()
