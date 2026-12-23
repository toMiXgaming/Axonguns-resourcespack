#!/usr/bin/env python3
"""Autorskie modele 3D dla kilku przedmiotów vanilla z warsztatu AxonCore: łuk (4 stany naciągu),
wędka (z żyłką i po zarzuceniu) i nożyce. Ten sam silnik i ten sam styl co narzędzia (gen_narzedzia.py):
ręczna robota ze złomu, rdza, taśma, sznurek. Modele zastępują vanilla models/item/<nazwa>.json, więc
działają u wszystkich bez zmian w pluginach. Każdy model ma własne `display` jak vanilla
(łuk: item/bow, wędka: item/handheld_rod, nożyce: item/generated), więc w ręce leżą tak jak oryginał.

python3 gen_warsztat_vanilla.py [nazwa ...]  ->  build/vw_<nazwa>.json|png
"""
import json, math, os, sys
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_narzedzia as N
from gen_narzedzia import Tool, lash, rust_patch, _jit, OUT, MATS

MATS.update({
    'string': dict(kind='t_rope', light=(214, 206, 184), dark=(150, 140, 118), wear=(232, 226, 208), edge=0.2, period=1.0),
    'line': dict(kind='t_rope', light=(206, 210, 204), dark=(150, 156, 150), wear=(230, 232, 228), edge=0.2, period=1.0),
    'cork': dict(kind='t_leather', light=(188, 146, 98), dark=(150, 110, 70), wear=(206, 170, 124), edge=0.35),
    'feather': dict(kind='t_cloth', base=(222, 218, 206), wear=(240, 238, 230), edge=0.25),
    'feather_r': dict(kind='t_cloth', base=(150, 48, 40), wear=(186, 80, 70), edge=0.25),
    'float_w': dict(kind='t_metal', base=(222, 220, 212), wear=(240, 240, 236), edge=0.4, rust=0.0, var=0.04),
    'bamboo': dict(kind='t_wood', light=(206, 184, 120), dark=(168, 142, 84), wear=(226, 208, 152), edge=0.35),
})
for _k, _m in list(MATS.items()):
    if _m.get('kind', '').startswith('t_') and _k in ('string', 'line', 'cork', 'feather', 'feather_r', 'float_w', 'bamboo'):
        pass   # rodzaje t_* rejestruje gen_narzedzia (EXTRA_KINDS)

C = 8.0


class RTool(Tool):
    """Tool z obrotem elementów wokół osi z (kąt Minecrafta: -45, -22.5, 0, 22.5, 45)."""

    def __init__(self, name):
        super().__init__(name)
        self.rot = None

    def box(self, f, t, mat, tag=None):
        lo = [min(a, c) for a, c in zip(f, t)]
        hi = [max(a, c) for a, c in zip(f, t)]
        for a in range(3):
            if hi[a] - lo[a] < 0.02:
                hi[a] = lo[a] + 0.02
        nm = '%s%d' % (tag or mat, self.n)
        self.n += 1
        rot = None
        if self.rot:
            ang, px, py = self.rot
            rot = (ang, (px - self.dx, py))
        self.g.b(nm, (lo[0] - self.dx, hi[0] - self.dx), (lo[1], hi[1]), (self.dz - hi[2], self.dz - lo[2]), mat, rot)

    def save(self, texname, display, density=10.0):
        model, img, dens, nf = super().save(texname, display, tool_rot=False, density=density)
        model['gui_light'] = 'front'
        return model, img, dens, nf


def seg_line(t, p0, p1, w, d, mat, step=0.32, z=C, tag='seg'):
    """Linia z drobnych kostek w płaszczyźnie xy (sznurek, cięciwa, żyłka)."""
    (x0, y0), (x1, y1) = p0, p1
    n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step + 0.5))
    for i in range(n):
        a, b = i / n, (i + 1) / n
        xa, ya = x0 + (x1 - x0) * a, y0 + (y1 - y0) * a
        xb, yb = x0 + (x1 - x0) * b, y0 + (y1 - y0) * b
        t.box((min(xa, xb) - w / 2, min(ya, yb) - 0.01, z - d / 2), (max(xa, xb) + w / 2, max(ya, yb) + 0.01, z + d / 2), mat, tag)


# ------------------------------------------------------------------ łuk
# Budowany pionowo (cięciwa wzdłuż y, łęczysko wygięte w +x), cały obrócony o +45°: jak w ikonie vanilla
# cięciwa idzie z lewej góry w prawy dół, łęczysko wypycha się w prawo w górę, strzała celuje w prawo w górę.
BOW_DISPLAY = {
    'thirdperson_righthand': {'rotation': [-80, 260, -40], 'translation': [-1, -2, 2.5], 'scale': [0.9, 0.9, 0.9]},
    'thirdperson_lefthand': {'rotation': [-80, -280, 40], 'translation': [-1, -2, 2.5], 'scale': [0.9, 0.9, 0.9]},
    'firstperson_righthand': {'rotation': [0, -90, 25], 'translation': [1.13, 3.2, 1.13], 'scale': [0.68, 0.68, 0.68]},
    'firstperson_lefthand': {'rotation': [0, 90, -25], 'translation': [1.13, 3.2, 1.13], 'scale': [0.68, 0.68, 0.68]},
    'ground': {'rotation': [0, 0, 0], 'translation': [0, 2, 0], 'scale': [0.5, 0.5, 0.5]},
    'head': {'rotation': [0, 180, 0], 'translation': [0, 13, 7], 'scale': [1, 1, 1]},
    'fixed': {'rotation': [0, 180, 0], 'translation': [0, 0, 0], 'scale': [1, 1, 1]},
    'gui': {'rotation': [0, 0, 0], 'translation': [0, 0, 0], 'scale': [1, 1, 1]}}


def bow(stan):
    """Łuk z gałęzi jesionu: majdan owinięty szmatą i skórą, pęknięcie spięte taśmą, końce ze sznurkowymi
    nockami i blaszkami z puszki, cięciwa ze skręconego sznurka. stan 0 = luz, 1-3 = coraz mocniej naciągnięty."""
    t = RTool('vw_bow' if stan == 0 else 'vw_bow_pulling_%d' % (stan - 1))
    t.rot = (-45, C, C)          # kąt elementu w Gun: -45 = obrót przeciwnie do zegara w ikonie
    J = _jit(71)
    flex = (0.0, 0.35, 0.7, 1.05)[stan]
    xg = 9.5                                    # grzbiet majdanu
    c = 3.0 + flex                              # ugięcie łęczyska
    L = 6.9 - 0.18 * stan                       # połowa długości (końce schodzą się przy naciągu)
    tip_x = xg - c

    def arc_x(y):
        return xg - c * ((y - C) / L) ** 2

    step = 0.45
    y = C - L
    while y < C + L - 1e-6:
        yy = min(y + step, C + L)
        ym = (y + yy) / 2
        k = abs(ym - C) / L
        w = 1.05 - 0.5 * k
        d = 0.95 - 0.3 * k
        x = arc_x(ym) + J(0.05)
        mat = 'w_old' if int((ym - C + 20) / 2.6) % 3 else 'w_dark'
        t.box((x - w / 2, y, C - d / 2), (x + w / 2, yy + 0.02, C + d / 2), mat, 'limb')
        y = yy
    # majdan: szmata i skóra na przemian
    t.wrap(xg - 0.05, C, C - 1.6, C + 1.4, 0.5, 'cloth', step=0.45, alt='leather_d', pad=0.12)
    t.box((xg - 0.75, C + 1.4, C - 0.35), (xg - 0.45, C + 1.75, C + 0.35), 'leather_d', 'rest')     # półka strzały
    # pęknięcie spięte taśmą i drutem
    for yc in (C + 3.6,):
        xc = arc_x(yc)
        t.box((xc - 0.68, yc - 0.6, C - 0.6), (xc + 0.68, yc + 0.6, C + 0.6), 'tape_g', 'tape')
        t.box((xc - 0.72, yc - 0.15, C - 0.64), (xc + 0.72, yc + 0.1, C + 0.64), 'tape', 'tape')
    xc = arc_x(C - 3.9)
    lash(t, xc, C, C - 4.3, C - 3.5, 0.56, 'wire', 3)
    # końce: blaszka z puszki i sznurkowe nocki
    for s in (-1, 1):
        ye = C + s * (L - 0.5)
        xe = arc_x(ye)
        t.box((xe - 0.5, ye - 0.55, C - 0.5), (xe + 0.55, ye + 0.55, C + 0.5), 'steel', 'cap')
        t.box((xe - 0.62, ye - 0.15 - 0.4 * s, C - 0.56), (xe + 0.62, ye + 0.15 - 0.4 * s, C + 0.56), 'cord_d', 'nock')
        rust_patch(t, xe - 0.3, xe + 0.3, ye - 0.4, ye + 0.2, C + 0.5, 1)
    # cięciwa
    top, bot = (tip_x + 0.25, C + L - 0.55), (tip_x + 0.25, C - L + 0.55)
    if stan == 0:
        seg_line(t, top, bot, 0.24, 0.24, 'string', step=0.6, tag='str')
        return t
    pull = (0, 1.7, 2.7, 3.6)[stan]
    nock = (top[0] - pull, C)
    seg_line(t, top, nock, 0.24, 0.24, 'string', tag='str')
    seg_line(t, nock, bot, 0.24, 0.24, 'string', tag='str')
    # strzała: brzechwa z pręta, grot z blachy, lotki z piór (jedna czerwona)
    x0 = nock[0] - 0.4
    x1 = xg + 3.4
    t.box((x0, C - 0.17, C - 0.17), (x1, C + 0.17, C + 0.17), 'w_light', 'shaft')
    t.box((x0 + 0.4, C - 0.22, C - 0.22), (x0 + 0.8, C + 0.22, C + 0.22), 'cord', 'whip')
    hx = x1
    for i, (dx, h) in enumerate(((0.0, 0.62), (0.45, 0.48), (0.9, 0.32), (1.3, 0.16))):
        t.box((hx + dx, C - h, C - 0.1), (hx + dx + 0.45, C + h, C + 0.1), 'steel' if i else 'steel_d', 'head')
    t.box((hx - 0.3, C - 0.24, C - 0.24), (hx + 0.05, C + 0.24, C + 0.24), 'wire', 'ferrule')
    for k, (mat, z0, z1, ys) in enumerate((('feather', C - 0.06, C + 0.06, 1), ('feather', C - 0.06, C + 0.06, -1),
                                           ('feather_r', C + 0.17, C + 0.62, 0))):
        fx0 = x0 + 0.9
        for j, h in enumerate((0.55, 0.45, 0.32)):
            xa = fx0 + j * 0.55
            if ys:
                y0, y1 = (C + 0.17, C + 0.17 + h) if ys > 0 else (C - 0.17 - h, C - 0.17)
                t.box((xa, y0, z0), (xa + 0.55, y1, z1), mat, 'fl')
            else:
                t.box((xa, C - 0.06, C + 0.17), (xa + 0.55, C + 0.06, C + 0.17 + h), mat, 'fl')
    return t


# ------------------------------------------------------------------ wędka
ROD_DISPLAY = {
    'thirdperson_righthand': {'rotation': [0, 90, 55], 'translation': [0, 4, 2.5], 'scale': [0.85, 0.85, 0.85]},
    'thirdperson_lefthand': {'rotation': [0, -90, -55], 'translation': [0, 4, 2.5], 'scale': [0.85, 0.85, 0.85]},
    'firstperson_righthand': {'rotation': [0, -90, 25], 'translation': [1.13, 3.2, 1.13], 'scale': [0.68, 0.68, 0.68]},
    'firstperson_lefthand': {'rotation': [0, 90, -25], 'translation': [1.13, 3.2, 1.13], 'scale': [0.68, 0.68, 0.68]},
    'ground': {'rotation': [0, 0, 0], 'translation': [0, 2, 0], 'scale': [0.5, 0.5, 0.5]},
    'head': {'rotation': [0, 180, 0], 'translation': [0, 13, 7], 'scale': [1, 1, 1]},
    'fixed': {'rotation': [0, 180, 0], 'translation': [0, 0, 0], 'scale': [1, 1, 1]},
    'gui': {'rotation': [0, 0, 0], 'translation': [0, 0, 0], 'scale': [1, 1, 1]}}


def _rot45(x, y, ang=-45):
    a = math.radians(ang)
    dx, dy = x - C, y - C
    return C + dx * math.cos(a) - dy * math.sin(a), C + dx * math.sin(a) + dy * math.cos(a)


def fishing_rod(cast):
    """Wędka z bambusa: rękojeść z korka i taśmy, kołowrotek z puszki po konserwie z korbką z drutu,
    przelotki z drutu, szczytówka sklejona taśmą. Bez zarzucenia z czubka zwisa żyłka ze spławikiem
    i haczykiem z zagiętego gwoździa."""
    t = RTool('vw_fishing_rod_cast' if cast else 'vw_fishing_rod')
    t.rot = (45, C, C)
    J = _jit(83)
    top = 15.9
    t.box((C - 0.62, 0.0, C - 0.62), (C + 0.62, 0.6, C + 0.62), 'rubber', 'butt')
    t.wrap(C, C, 0.6, 3.0, 0.48, 'cork', step=0.6, alt='cork', pad=0.08)
    t.wrap(C, C, 3.0, 4.0, 0.48, 'tape', step=0.5, alt='tape_g', pad=0.1)
    t.wrap(C, C, 4.0, 5.6, 0.48, 'cork', step=0.8, alt='cork', pad=0.06)
    # bambus: zwężające się odcinki z kolankami
    y, i = 5.6, 0
    while y < top - 1e-6:
        yy = min(y + 2.05, top)
        r = 0.42 - 0.24 * (y - 5.6) / (top - 5.6)
        t.vcyl(C + J(0.04), C, y, yy, r, 'bamboo', tag='rod')
        if yy < top - 0.3:
            t.vcyl(C, C, yy - 0.18, yy + 0.06, r + 0.08, 'w_old', tag='node')
        y = yy
        i += 1
    t.box((C - 0.34, 11.4, C - 0.34), (C + 0.34, 12.3, C + 0.34), 'tape_g', 'splice')
    # kołowrotek z puszki pod rękojeścią (strona -x, czyli spód wędki w ręce)
    t.box((C - 2.1, 3.0, C - 0.9), (C - 0.55, 5.0, C + 0.9), 'paint_red', 'reel')
    t.box((C - 2.2, 3.1, C - 0.98), (C - 0.45, 3.35, C + 0.98), 'steel', 'rim')
    t.box((C - 2.2, 4.65, C - 0.98), (C - 0.45, 4.9, C + 0.98), 'steel', 'rim')
    t.box((C - 1.95, 3.35, C - 0.92), (C - 0.7, 4.65, C - 0.88), 'line', 'spool')
    t.box((C - 0.55, 3.6, C - 0.25), (C - 0.45, 4.4, C + 0.25), 'wire', 'arm')
    t.box((C - 1.5, 3.85, C + 0.98), (C - 1.1, 4.15, C + 1.5), 'wire', 'crank')
    t.box((C - 1.5, 3.85, C + 1.3), (C - 0.5, 4.15, C + 1.5), 'wire', 'crank')
    t.box((C - 0.6, 3.7, C + 1.25), (C - 0.3, 4.3, C + 1.6), 'w_dark', 'knob')
    rust_patch(t, C - 1.9, C - 1.1, 3.4, 4.3, C + 0.9, 1)
    lash(t, C, C, 3.05, 3.4, 0.56, 'wire', 2)
    lash(t, C, C, 4.6, 4.95, 0.56, 'wire', 2)
    # przelotki z drutu i żyłka wzdłuż wędki
    for yg in (7.2, 10.0, 12.8, 15.2):
        t.box((C - 0.72, yg, C - 0.08), (C - 0.3, yg + 0.2, C + 0.08), 'wire', 'guide')
        t.box((C - 0.78, yg - 0.2, C - 0.08), (C - 0.6, yg + 0.2, C + 0.08), 'wire', 'guide')
    seg_line(t, (C - 0.75, 5.0), (C - 0.7, top - 0.4), 0.1, 0.1, 'line', step=1.5, tag='ln')
    t.box((C - 0.75, top - 0.5, C - 0.05), (C, top - 0.3, C + 0.05), 'line', 'ln')
    if cast:
        return t
    # zwisająca żyłka w układzie ikony (bez obrotu): z czubka pionowo w dół
    t.rot = None
    tx, ty = _rot45(C - 0.5, top - 0.3)
    yb = 3.2
    seg_line(t, (tx, ty), (tx, yb + 1.0), 0.14, 0.14, 'line', step=1.2, tag='hang')
    yf = 8.2                                     # spławik z korka, pół na pół biały i czerwony
    t.box((tx - 0.5, yf, C - 0.5), (tx + 0.5, yf + 0.8, C + 0.5), 'float_w', 'float')
    t.box((tx - 0.5, yf - 0.8, C - 0.5), (tx + 0.5, yf, C + 0.5), 'paint_red', 'float')
    t.box((tx - 0.12, yf + 0.8, C - 0.12), (tx + 0.12, yf + 1.3, C + 0.12), 'w_dark', 'float')
    # haczyk z gwoździa
    t.box((tx - 0.12, yb + 0.2, C - 0.12), (tx + 0.12, yb + 1.1, C + 0.12), 'steel', 'hook')
    t.box((tx - 0.12, yb, C - 0.12), (tx + 1.0, yb + 0.24, C + 0.12), 'steel', 'hook')
    t.box((tx + 0.8, yb + 0.2, C - 0.12), (tx + 1.04, yb + 0.75, C + 0.12), 'steel', 'hook')
    t.box((tx + 0.55, yb + 0.55, C - 0.1), (tx + 0.82, yb + 0.75, C + 0.1), 'steel_l', 'barb')
    t.box((tx - 0.3, yb + 1.0, C - 0.3), (tx + 0.3, yb + 1.3, C + 0.3), 'steel_d', 'sinker')
    return t


# ------------------------------------------------------------------ nożyce
GENERATED = {
    'thirdperson_righthand': {'rotation': [0, 0, 0], 'translation': [0, 3, 1], 'scale': [0.55, 0.55, 0.55]},
    'thirdperson_lefthand': {'rotation': [0, 0, 0], 'translation': [0, 3, 1], 'scale': [0.55, 0.55, 0.55]},
    'firstperson_righthand': {'rotation': [0, -90, 25], 'translation': [1.13, 3.2, 1.13], 'scale': [0.68, 0.68, 0.68]},
    'firstperson_lefthand': {'rotation': [0, 90, -25], 'translation': [1.13, 3.2, 1.13], 'scale': [0.68, 0.68, 0.68]},
    'ground': {'rotation': [0, 0, 0], 'translation': [0, 2, 0], 'scale': [0.5, 0.5, 0.5]},
    'head': {'rotation': [0, 180, 0], 'translation': [0, 13, 7], 'scale': [1, 1, 1]},
    'fixed': {'rotation': [0, 180, 0], 'translation': [0, 0, 0], 'scale': [1, 1, 1]},
    'gui': {'rotation': [0, 0, 0], 'translation': [0, 0, 0], 'scale': [1, 1, 1]}}


def shears():
    """Nożyce z dwóch płaskowników naostrzonych na kamieniu, skręcone śrubą z nakrętką. Uchwyty to pręty
    zagięte w pętle, jeden owinięty szmatą, drugi taśmą izolacyjną."""
    t = RTool('vw_shears')
    J = _jit(97)
    pv = 9.0                                         # oś (śruba)
    for side, ang, z0, z1, grip, grip2 in ((1, 22.5, C, C + 0.42, 'cloth', 'cord_d'),
                                           (-1, -22.5, C - 0.42, C, 'tape', 'tape_g')):
        t.rot = (ang, C, pv)
        # ostrze: grzbiet ciemny, krawędź tnąca jasna od strony drugiego ostrza, zwęża się do szpica
        y = pv - 0.4
        k = 0
        while y < 15.2:
            yy = min(y + 0.8, 15.2)
            f = max(0.0, (y - pv) / (15.2 - pv))
            w = max(0.35, 1.25 - 0.95 * f ** 1.4)
            xs = C - side * 0.05 + J(0.04)
            if side > 0:
                t.box((xs - w * 0.35, y, z0), (xs + w * 0.65, yy, z1), 'steel', 'blade')
                t.box((xs - w * 0.35 - 0.22, y, z0 + 0.06), (xs - w * 0.35, yy, z1 - 0.06), 'edge', 'cut')
            else:
                t.box((xs - w * 0.65, y, z0), (xs + w * 0.35, yy, z1), 'steel', 'blade')
                t.box((xs + w * 0.35, y, z0 + 0.06), (xs + w * 0.35 + 0.22, yy, z1 - 0.06), 'edge', 'cut')
            y = yy
            k += 1
        zf = z1 if side > 0 else z0
        rust_patch(t, C - 0.3, C + 0.4, pv + 1.6, pv + 2.6, zf, side)
        rust_patch(t, C - 0.2, C + 0.3, pv + 3.6, pv + 4.1, zf, side)
        # szyjka do uchwytu
        t.box((C - 0.45, pv - 2.4, z0), (C + 0.45, pv - 0.4, z1), 'steel_d', 'neck')
        # pętla uchwytu z pręta
        lx0, lx1, ly0, ly1 = C - 1.35, C + 1.35, pv - 6.3, pv - 2.4
        r = 0.3
        ch = 0.55                                    # ścięte rogi: pręt gięty, nie spawany z czterech kawałków
        zc0, zc1 = (z0 - 0.05, z1 + 0.1) if side > 0 else (z0 - 0.1, z1 + 0.05)
        t.box((lx0, ly0 + ch, zc0), (lx0 + 2 * r, ly1 - ch, zc1), 'steel_d', 'loop')
        t.box((lx1 - 2 * r, ly0 + ch, zc0), (lx1, ly1 - ch, zc1), 'steel_d', 'loop')
        t.box((lx0 + ch, ly0, zc0), (lx1 - ch, ly0 + 2 * r, zc1), 'steel_d', 'loop')
        t.box((lx0 + ch, ly1 - 2 * r, zc0), (lx1 - ch, ly1, zc1), 'steel_d', 'loop')
        for cx, cy in ((lx0 + 0.3, ly0 + 0.3), (lx1 - 0.3 - 0.55, ly0 + 0.3), (lx0 + 0.3, ly1 - 0.85), (lx1 - 0.85, ly1 - 0.85)):
            t.box((cx, cy, zc0), (cx + 0.55, cy + 0.55, zc1), 'steel_d', 'loop')
        # owijka na zewnętrznym boku pętli
        gx0, gx1 = (lx1 - 2 * r - 0.08, lx1 + 0.1) if side > 0 else (lx0 - 0.1, lx0 + 2 * r + 0.08)
        yy, i = ly0 + 0.4, 0
        while yy < ly1 - 0.5:
            t.box((gx0, yy, zc0 - 0.08), (gx1, yy + 0.45, zc1 + 0.08), grip if i % 2 == 0 else grip2, 'grip')
            yy += 0.45
            i += 1
        t.box((lx0 + 0.6, ly0 - 0.06, zc0 - 0.06), (lx0 + 1.2, ly0 + 0.7, zc1 + 0.06), 'steel_l', 'weld')
    # śruba z nakrętką
    t.rot = None
    t.box((C - 0.5, pv - 0.5, C - 0.75), (C + 0.5, pv + 0.5, C + 0.75), 'steel_d', 'bolt')
    t.box((C - 0.62, pv - 0.36, C + 0.42), (C + 0.62, pv + 0.36, C + 0.86), 'brass', 'nut')
    t.box((C - 0.36, pv - 0.62, C + 0.42), (C + 0.36, pv + 0.62, C + 0.86), 'brass', 'nut')
    t.box((C - 0.45, pv - 0.45, C - 0.9), (C + 0.45, pv + 0.45, C - 0.42), 'steel', 'head')
    return t


MODELE = {
    'bow': (lambda: bow(0), BOW_DISPLAY),
    'bow_pulling_0': (lambda: bow(1), BOW_DISPLAY),
    'bow_pulling_1': (lambda: bow(2), BOW_DISPLAY),
    'bow_pulling_2': (lambda: bow(3), BOW_DISPLAY),
    'fishing_rod': (lambda: fishing_rod(False), ROD_DISPLAY),
    'fishing_rod_cast': (lambda: fishing_rod(True), ROD_DISPLAY),
    'shears': (shears, GENERATED),
}


def render(k):
    fn, disp = MODELE[k]
    t = fn()
    model, img, dens, nf = t.save('axon:item/vw_' + k, disp)
    model['credit'] = 'AXON warsztat - generated by gen_warsztat_vanilla.py (procedural, original)'
    json.dump(model, open(os.path.join(OUT, 'vw_%s.json' % k), 'w'), indent=1)
    Image.fromarray(img, 'RGBA').save(os.path.join(OUT, 'vw_%s.png' % k))
    print(k, 'elements', len(model['elements']), 'faces', nf, 'density', dens, flush=True)


def pliki(src=None):
    """Ścieżka w zipie -> bajty: modele vanilla models/item/<nazwa>.json i tekstury axon:item/vw_<nazwa>."""
    src = src or OUT
    f = {}
    for k in MODELE:
        f['assets/minecraft/models/item/%s.json' % k] = open(os.path.join(src, 'vw_%s.json' % k), 'rb').read()
        f['assets/axon/textures/item/vw_%s.png' % k] = open(os.path.join(src, 'vw_%s.png' % k), 'rb').read()
    return f


def main(want=()):
    os.makedirs(OUT, exist_ok=True)
    for k in MODELE:
        if not want or k in want:
            render(k)


if __name__ == '__main__':
    main(sys.argv[1:])
