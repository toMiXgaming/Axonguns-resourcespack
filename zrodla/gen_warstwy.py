#!/usr/bin/env python3
"""Warstwy pancerza AXON na postaci (equipment layers, układ vanilla 64x32 x4 = 256x128).

Styl: pancerze robione ręcznie z tego, co leży na mapie (worki, skóra, złom, opony, znaki drogowe).
Dla każdego zestawu powstają:
  humanoid/<zestaw>.png          - hełm (głowa), kamizelka (tułów + ramiona), buty
  humanoid_leggings/<zestaw>.png - ochraniacze nóg (nogi + pas)
oraz equipment/<zestaw>.json. pliki() dokłada też ikony z gen_pancerze_ikony.py.
Użycie: gen_warstwy.py - zapisuje tekstury do zrodla/build/warstwy/ (podgląd: preview_warstwy.py).
"""
import io, json, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw  # noqa: E402
from rzemioslo import MAT, tekstura  # noqa: E402

S = 4  # piksele na teksel vanilla

HEAD = dict(top=(8, 0, 16, 8), bottom=(16, 0, 24, 8), right=(0, 8, 8, 16), front=(8, 8, 16, 16),
            left=(16, 8, 24, 16), back=(24, 8, 32, 16))
BODY = dict(top=(20, 16, 28, 20), bottom=(28, 16, 36, 20), right=(16, 20, 20, 32), front=(20, 20, 28, 32),
            left=(28, 20, 32, 32), back=(32, 20, 40, 32))
ARM = dict(top=(44, 16, 48, 20), bottom=(48, 16, 52, 20), right=(40, 20, 44, 32), front=(44, 20, 48, 32),
           left=(48, 20, 52, 32), back=(52, 20, 56, 32))
LEG = dict(top=(4, 16, 8, 20), bottom=(8, 16, 12, 20), right=(0, 20, 4, 32), front=(4, 20, 8, 32),
           left=(8, 20, 12, 32), back=(12, 20, 16, 32))
SIDES = ('right', 'front', 'left', 'back')


class Layer:
    def __init__(self, seed):
        self.img = Image.new('RGBA', (64 * S, 32 * S), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)
        self.rnd = random.Random(seed)
        self.tex = {}

    # prostokąt na ścianie: współrzędne w tekselach względem lewego górnego rogu ściany
    def px(self, face, x0=0, y0=0, x1=None, y1=None):
        fx0, fy0, fx1, fy1 = face
        x1 = fx1 - fx0 if x1 is None else x1
        y1 = fy1 - fy0 if y1 is None else y1
        return (int(round((fx0 + x0) * S)), int(round((fy0 + y0) * S)),
                int(round((fx0 + x1) * S)), int(round((fy0 + y1) * S)))

    def _mat(self, name):
        if name not in self.tex:
            self.tex[name] = tekstura(name, 64 * S, 32 * S, seed=self.rnd.randrange(999), skala=2)
        return self.tex[name]

    def fill(self, face, mat, x0=0, y0=0, x1=None, y1=None):
        r = self.px(face, x0, y0, x1, y1)
        if r[2] > r[0] and r[3] > r[1]:
            self.img.paste(self._mat(mat).crop(r), r[:2])

    def mul(self, x, y, k):
        if 0 <= x < self.img.width and 0 <= y < self.img.height:
            r, g, b, a = self.img.getpixel((x, y))
            if a:
                self.img.putpixel((x, y), (min(255, int(r * k)), min(255, int(g * k)), min(255, int(b * k)), a))

    def edge(self, r, light=1.35, dark=0.55):
        """Wypukła krawędź: jasno u góry i z lewej, ciemno na dole i z prawej."""
        x0, y0, x1, y1 = r
        for x in range(x0, x1):
            self.mul(x, y0, light)
            self.mul(x, y1 - 1, dark)
        for y in range(y0 + 1, y1 - 1):
            self.mul(x0, y, 1.15)
            self.mul(x1 - 1, y, 0.7)

    def shadow(self, r):
        """Cień pod naszytym elementem."""
        x0, y0, x1, y1 = r
        for x in range(x0 + 1, x1 + 1):
            self.mul(x, y1, 0.6)
        for y in range(y0 + 1, y1 + 1):
            self.mul(x1, y, 0.7)

    def plate(self, face, mat, x0, y0, x1, y1, rivets=True, ragged=False):
        self.fill(face, mat, x0, y0, x1, y1)
        r = self.px(face, x0, y0, x1, y1)
        self.edge(r)
        self.shadow(r)
        if ragged:      # pogięte, nierówne brzegi blachy
            for x in range(r[0], r[2], 3):
                if self.rnd.random() < 0.45:
                    y = self.rnd.choice((r[1], r[3] - 1))
                    self.d.point([(x, y), (x + 1, y)], fill=(38, 30, 26, 255))
        if rivets:
            for x in (r[0] + 1, r[2] - 3):
                for y in (r[1] + 1, r[3] - 3):
                    self.rivet(x, y)

    def rivet(self, x, y):
        self.d.point((x, y), fill=(232, 230, 220, 255))
        self.d.point([(x + 1, y), (x, y + 1)], fill=(150, 146, 138, 255))
        self.d.point((x + 1, y + 1), fill=(46, 38, 32, 255))

    def patch(self, face, mat, x0, y0, x1, y1, thread=(222, 204, 160)):
        """Łata przyszyta grubą nicią."""
        self.fill(face, mat, x0, y0, x1, y1)
        r = self.px(face, x0, y0, x1, y1)
        self.shadow(r)
        for x in range(r[0] + 1, r[2] - 1, 3):
            self.d.point([(x, r[1] + 1), (x, r[3] - 2)], fill=thread + (255,))
        for y in range(r[1] + 1, r[3] - 1, 3):
            self.d.point([(r[0] + 1, y), (r[2] - 2, y)], fill=thread + (255,))

    def stitch(self, face, x0, y0, x1, y1, thread=(214, 196, 150)):
        """Szew: krzyżyki wzdłuż linii."""
        r = self.px(face, x0, y0, x1, y1)
        n = max(abs(r[2] - r[0]), abs(r[3] - r[1])) // 4
        for i in range(n + 1):
            x = r[0] + (r[2] - r[0]) * i // max(1, n)
            y = r[1] + (r[3] - r[1]) * i // max(1, n)
            x, y = min(x, self.img.width - 2), min(y, self.img.height - 2)
            self.d.point([(x, y), (x + 1, y + 1)], fill=thread + (255,))
            self.d.point([(x + 1, y), (x, y + 1)], fill=(60, 44, 30, 255))

    def strap(self, face, x0, y0, x1, y1, mat='skora_c', buckle=None):
        self.fill(face, mat, x0, y0, x1, y1)
        r = self.px(face, x0, y0, x1, y1)
        self.edge(r, 1.4, 0.55)
        self.shadow(r)
        if buckle is not None:
            bx, by = self.px(face, buckle[0], buckle[1], buckle[0], buckle[1])[:2]
            self.d.rectangle([bx, by, bx + 4, by + 4], outline=(196, 170, 96, 255))
            self.d.line([(bx + 2, by + 1), (bx + 2, by + 3)], fill=(96, 80, 44, 255))

    def band(self, part, faces, mat, y0, y1, buckle_front=None):
        """Pas dookoła części ciała."""
        for f in faces:
            w = part[f][2] - part[f][0]
            self.strap(part[f], 0, y0, w, y1, mat,
                       buckle=buckle_front if f == 'front' else None)

    def diag(self, face, x0, y0, x1, y1, mat, width=1.2):
        """Pas lub lina na skos."""
        ax, ay = self.px(face, x0, y0, x0, y0)[:2]
        bx, by = self.px(face, x1, y1, x1, y1)[:2]
        mask = Image.new('L', self.img.size, 0)
        md = ImageDraw.Draw(mask)
        md.line([(ax, ay), (bx, by)], fill=255, width=int(width * S))
        clip = Image.new('L', self.img.size, 0)
        r = self.px(face)
        ImageDraw.Draw(clip).rectangle([r[0], r[1], r[2] - 1, r[3] - 1], fill=255)
        mask = Image.composite(mask, Image.new('L', self.img.size, 0), clip)
        self.img.paste(self._mat(mat), (0, 0), mask)
        m = mask.load()
        for y in range(r[1], r[3]):
            for x in range(r[0], r[2]):
                if m[x, y]:
                    if y == 0 or not m[x, y - 1]:
                        self.mul(x, y, 1.35)
                    elif y + 1 >= self.img.height or not m[x, y + 1]:
                        self.mul(x, y, 0.55)

    def ragged(self, face, y_bottom, depth=1.2):
        """Postrzępiony dół (przezroczyste zęby) od wysokości y_bottom w górę."""
        r = self.px(face, 0, 0, None, y_bottom)
        x = r[0]
        while x < r[2]:
            w = self.rnd.randint(2, 4)
            h = self.rnd.randint(0, int(depth * S))
            if h:
                self.d.rectangle([x, r[3] - h, min(x + w, r[2]) - 1, r[3] - 1], fill=(0, 0, 0, 0))
            x += w

    def fur(self, face, mat, x0, y0, x1, y1, tuft=1.0):
        """Pas futra z włosem zwisającym w dół."""
        self.fill(face, mat, x0, y0, x1, y1)
        r = self.px(face, x0, y0, x1, y1)
        base = MAT[mat][1]
        limit = self.px(face)[3]
        for x in range(r[0], r[2]):
            h = self.rnd.randint(0, int(tuft * S))
            k = self.rnd.choice((0.75, 1.0, 1.25))
            for y in range(r[3], min(limit, r[3] + h)):
                self.d.point((x, y), fill=tuple(min(255, int(v * k)) for v in base) + (255,))

    def chain(self, face, x0, y0, x1, y1):
        ax, ay = self.px(face, x0, y0, x0, y0)[:2]
        bx, by = self.px(face, x1, y1, x1, y1)[:2]
        n = max(1, max(abs(bx - ax), abs(by - ay)) // 4)
        for i in range(n + 1):
            x, y = ax + (bx - ax) * i // n, ay + (by - ay) * i // n
            box = [x, y, x + 4, y + 2] if i % 2 == 0 else [x + 1, y - 1, x + 3, y + 3]
            self.d.rectangle(box, outline=(176, 176, 170, 255))

    def hazard(self, face, x0, y0, x1, y1):
        """Żółto-czarne skośne pasy (kawałek barierki)."""
        r = self.px(face, x0, y0, x1, y1)
        for y in range(r[1], r[3]):
            for x in range(r[0], r[2]):
                k = self.rnd.uniform(0.82, 1.05)
                if self.rnd.random() < 0.08:
                    c = (120, 78, 46)
                else:
                    c = (214, 166, 36) if ((x + y) // 5) % 2 == 0 else (36, 32, 28)
                self.d.point((x, y), fill=tuple(int(v * k) for v in c) + (255,))
        self.edge(r)

    def strips(self, face, mats, count, length=3.0, width=1):
        """Paski worka i trawy (strój snajpera)."""
        r = self.px(face)
        for _ in range(count):
            mat = self.rnd.choice(mats)
            base = mat if isinstance(mat, tuple) else MAT[mat][1]
            x = self.rnd.randrange(r[0], r[2])
            y = self.rnd.randrange(r[1], r[3])
            k = self.rnd.uniform(0.7, 1.25)
            col = tuple(min(255, int(v * k)) for v in base) + (255,)
            h = self.rnd.randint(S, int(length * S))
            x2 = x + self.rnd.randint(-3, 3)
            self.d.line([(x, y), (max(r[0], min(r[2] - 1, x2)), min(r[3] - 1, y + h))], fill=col,
                        width=self.rnd.choice((width, width + 1)))

    def shade(self, part, top=1.10, bottom=0.80):
        """Światło z góry na całej części."""
        for f, face in part.items():
            r = self.px(face)
            h = max(1, r[3] - r[1] - 1)
            for y in range(r[1], r[3]):
                k = 1.0 if f in ('top', 'bottom') else top + (bottom - top) * (y - r[1]) / h
                if f == 'bottom':
                    k = 0.7
                for x in range(r[0], r[2]):
                    self.mul(x, y, k * (0.86 if x in (r[0], r[2] - 1) else 1.0))


# ------------------------------------------------------------ pomocnicze kształty

def cover(L, part, mat, y0=0, y1=None, faces=SIDES):
    for f in faces:
        L.fill(part[f], mat, 0, y0, None, y1)


def head_shell(L, mat, front=3.0, side=8, back=8, top=True):
    """Nakrycie głowy: góra, front do wysokości `front`, boki i tył."""
    if top:
        L.fill(HEAD['top'], mat)
    L.fill(HEAD['front'], mat, 0, 0, 8, front)
    L.fill(HEAD['right'], mat, 0, 0, 8, side)
    L.fill(HEAD['left'], mat, 0, 0, 8, side)
    L.fill(HEAD['back'], mat, 0, 0, 8, back)


def head_hood(L, mat, opening=1.2, chin=7.4):
    """Kaptur z otworem na twarz."""
    head_shell(L, mat, front=1.8)
    L.fill(HEAD['front'], mat, 0, 0, opening, 8)
    L.fill(HEAD['front'], mat, 8 - opening, 0, 8, 8)
    L.fill(HEAD['front'], mat, 0, chin, 8, 8)
    r = L.px(HEAD['front'], opening, 1.8, 8 - opening, chin)
    for x in range(r[0], r[2]):
        L.mul(x, r[1] - 1, 0.55)
    for y in range(r[1], r[3]):
        L.mul(r[0] - 1, y, 0.65)
        L.mul(r[2], y, 0.65)


def torso(L, mat):
    for f in BODY:
        L.fill(BODY[f], mat)


def sleeves(L, mat, length=12, top=True):
    for f in SIDES:
        L.fill(ARM[f], mat, 0, 0, 4, length)
    if top:
        L.fill(ARM['top'], mat)


def boots(L, mat, high=6.5, sole='guma'):
    for f in SIDES:
        L.fill(LEG[f], mat, 0, high, 4, 12)
        L.fill(LEG[f], sole, 0, 11, 4, 12)
        r = L.px(LEG[f], 0, high, 4, 12)
        for x in range(r[0], r[2]):
            L.mul(x, r[1], 1.35)
            L.mul(x, L.px(LEG[f], 0, 11, 4, 12)[1] - 1, 0.6)
    L.fill(LEG['bottom'], sole)


def trousers(L, mat, length=9.6, belt='skora_c'):
    """Spodnie na warstwie nóg: nogawki do kostki i pas na biodrach."""
    for f in SIDES:
        L.fill(LEG[f], mat, 0, 0, 4, length)
        w = BODY[f][2] - BODY[f][0]
        L.fill(BODY[f], mat, 0, 8.4, w, 12)
        L.strap(BODY[f], 0, 8.4, w, 9.6, belt, buckle=(3.4, 8.5) if f == 'front' else None)
    L.fill(LEG['top'], mat)
    L.fill(BODY['bottom'], mat)


def laces(L, y0, n=3, col=(214, 200, 168)):
    fr = LEG['front']
    for i in range(n):
        y = y0 + i * 1.1
        if y > 10.4:
            break
        a = L.px(fr, 1.2, y, 2.8, y + 0.7)
        L.d.line([(a[0], a[1]), (a[2] - 1, a[3] - 1)], fill=col + (255,))
        L.d.line([(a[2] - 1, a[1]), (a[0], a[3] - 1)], fill=col + (255,))


# ------------------------------------------------------------ zestawy (L1: góra, L2: nogi)

def tulacz(L, P):
    # szmaciana chusta na głowie
    head_shell(L, 'szmata_cz', front=2.6, side=4.2, back=6.0)
    for f in SIDES:
        L.strap(HEAD[f], 0, 2.2, 8, 3.2, 'szmata')
    L.patch(HEAD['right'], 'worek', 2, 0.3, 4.6, 2.0)
    L.fill(HEAD['back'], 'szmata_cz', 2.5, 5.5, 5.5, 8)
    L.ragged(HEAD['back'], 8, 1.5)
    # worek po ziemniakach przewiązany liną
    torso(L, 'worek')
    for f in SIDES:
        L.ragged(BODY[f], 12, 1.4)
    L.band(BODY, SIDES, 'lina', 8.2, 9.4)
    L.strap(BODY['front'], 3.2, 9.2, 4.0, 11.4, 'lina')
    L.patch(BODY['front'], 'szmata', 0.8, 3.0, 3.6, 6.2)
    L.patch(BODY['back'], 'drelich', 3.6, 2.2, 6.8, 5.6)
    L.stitch(BODY['front'], 5.6, 0.6, 5.6, 7.6, (80, 60, 40))
    L.diag(BODY['front'], 0.5, 0, 5.0, 8.4, 'lina', 0.7)
    sleeves(L, 'szmata', 9.5)
    for f in SIDES:
        L.ragged(ARM[f], 9.5, 1.5)
        L.strap(ARM[f], 0, 6.0, 4, 7.0, 'worek_c')
    L.patch(ARM['right'], 'worek', 0.8, 1.0, 3.2, 3.4)
    # nogi owinięte szmatami, sznurek
    boots(L, 'worek_c', 7.4, sole='skora_c')
    for f in SIDES:
        for y in (8.2, 9.7):
            L.strap(LEG[f], 0, y, 4, y + 0.55, 'lina')
    trousers(P, 'drelich', 9.8, belt='lina')
    for f in SIDES:
        P.ragged(LEG[f], 9.8, 1.0)
    P.patch(LEG['front'], 'worek', 0.6, 4.2, 3.4, 6.8)
    P.patch(LEG['right'], 'szmata_cz', 1.0, 1.0, 3.0, 3.0)


def zlomiarz(L, P):
    # garnek z uchami i skórzany pasek pod brodą
    head_shell(L, 'blacha', front=3.0, side=3.6, back=4.4)
    for f in SIDES:
        L.plate(HEAD[f], 'stal', 0, 2.4 if f == 'front' else 3.0, 8, 3.0 if f == 'front' else 3.6, rivets=False)
    for f in ('right', 'left'):
        L.plate(HEAD[f], 'stal', 2.8, 1.2, 5.2, 2.4)
        L.strap(HEAD[f], 3.4, 3.6, 4.4, 8, 'skora_c')
    L.patch(HEAD['top'], 'rdza', 1.2, 1.4, 4.4, 4.0, thread=(60, 48, 40))
    # koszula, znak drogowy na piersi, blachy i opona na ramieniu
    torso(L, 'szmata')
    L.plate(BODY['front'], 'lakier_zl', 0.6, 1.2, 7.4, 7.6, ragged=True)
    a = L.px(BODY['front'], 4.0, 2.2, 4.0, 2.2)[:2]
    b = L.px(BODY['front'], 6.4, 6.4, 6.4, 6.4)[:2]
    c = L.px(BODY['front'], 1.6, 6.4, 1.6, 6.4)[:2]
    L.d.line([a, b, c, a], fill=(150, 44, 34, 255), width=3)
    L.d.line([(a[0], a[1] + 5), (a[0], a[1] + 10)], fill=(36, 30, 26, 255), width=2)
    L.d.point([(a[0], a[1] + 13), (a[0] + 1, a[1] + 13)], fill=(36, 30, 26, 255))
    L.plate(BODY['front'], 'rdza', 1.0, 8.0, 4.4, 10.6, ragged=True)
    L.plate(BODY['front'], 'blacha', 4.4, 8.4, 7.2, 10.8, ragged=True)
    for f in ('right', 'left'):
        L.strap(BODY[f], 0, 3.0, 4, 4.2, 'guma')
        L.strap(BODY[f], 0, 7.0, 4, 8.2, 'guma')
    L.strap(BODY['front'], 1.0, 0, 2.2, 1.4, 'guma')
    L.strap(BODY['front'], 5.8, 0, 7.0, 1.4, 'guma')
    L.plate(BODY['back'], 'rdza', 0.8, 1.2, 7.2, 6.6, ragged=True)
    L.plate(BODY['back'], 'lakier_g', 1.6, 7.0, 6.4, 10.4, ragged=True)
    for x in (1.0, 5.8):
        L.strap(BODY['back'], x, 0, x + 1.2, 12, 'guma')
    sleeves(L, 'szmata', 9.0)
    for f in ARM:
        if f != 'bottom':
            L.fill(ARM[f], 'guma', 0, 0, 4, None if f == 'top' else 3.4)
    for f in SIDES:
        L.strap(ARM[f], 0, 6.4, 4, 9.0, 'skora_c')
    L.plate(ARM['right'], 'blacha', 0.5, 4.0, 3.5, 6.2)
    # kalosze z blaszanym noskiem
    boots(L, 'guma', 6.4)
    L.plate(LEG['front'], 'blacha', 0.3, 9.2, 3.7, 11.0)
    for f in SIDES:
        L.strap(LEG[f], 0, 6.4, 4, 7.2, 'lakier_zl')
    trousers(P, 'plotno_c', 9.8, belt='guma')
    P.plate(LEG['front'], 'rdza', 0.4, 4.2, 3.6, 7.0, ragged=True)
    for f in SIDES:
        P.strap(LEG[f], 0, 5.0, 4, 5.6, 'guma')
    P.plate(LEG['right'], 'lakier_cz', 0.6, 1.0, 3.4, 3.6)
    P.patch(LEG['back'], 'szmata', 0.8, 1.4, 3.2, 4.0)


def lowca(L, P):
    # kaptur ze skóry z futrzanym brzegiem
    head_hood(L, 'skora', 1.1, 7.6)
    L.fur(HEAD['front'], 'futro_b', 0, 1.2, 8, 2.2, 0.5)
    L.fill(HEAD['front'], 'futro_b', 0.6, 2.0, 1.5, 7.4)
    L.fill(HEAD['front'], 'futro_b', 6.5, 2.0, 7.4, 7.4)
    L.stitch(HEAD['top'], 4, 0.4, 4, 7.4)
    L.stitch(HEAD['back'], 4, 0.4, 4, 7.4)
    # kaftan z dwóch skór, futrzany kołnierz, rzemienie i kościane kołki
    torso(L, 'skora')
    L.stitch(BODY['front'], 4.0, 2.4, 4.0, 11.6)
    for y in (4.0, 5.8, 7.6):
        L.strap(BODY['front'], 2.8, y, 5.2, y + 0.55, 'skora_c')
        L.fill(BODY['front'], 'futro_b', 3.7, y - 0.15, 4.3, y + 0.75)
    for f in SIDES:
        w = BODY[f][2] - BODY[f][0]
        L.fur(BODY[f], 'futro', 0, 0, w, 1.8, 1.0)
        L.ragged(BODY[f], 12, 0.8)
    L.fill(BODY['top'], 'futro')
    L.diag(BODY['front'], 0.6, 1.6, 7.6, 10.4, 'skora_c', 1.0)
    L.diag(BODY['back'], 7.4, 1.6, 0.4, 10.4, 'skora_c', 1.0)
    L.band(BODY, SIDES, 'skora_c', 9.6, 10.8, buckle_front=(3.4, 9.7))
    L.patch(BODY['back'], 'skora_j', 1.6, 3.0, 6.4, 7.6)
    sleeves(L, 'skora_j', 10.0)
    for f in ARM:
        if f != 'bottom':
            L.fill(ARM[f], 'futro', 0, 0, 4, None if f == 'top' else 2.6)
    for f in SIDES:
        L.fur(ARM[f], 'futro', 0, 2.0, 4, 2.8, 0.7)
        L.strap(ARM[f], 0, 7.0, 4, 10.0, 'skora_c')
        L.stitch(ARM[f], 0.3, 8.4, 3.7, 8.4)
    boots(L, 'skora_c', 6.8, sole='skora_cz')
    for f in SIDES:
        L.fur(LEG[f], 'futro', 0, 6.2, 4, 7.6, 0.8)
    laces(L, 8.4, 2)
    trousers(P, 'skora_j', 9.8)
    for f in SIDES:
        P.stitch(LEG[f], 0.4, 1.0, 0.4, 9.0)
    P.patch(LEG['front'], 'skora_c', 0.6, 4.0, 3.4, 6.6)
    P.fur(BODY['back'], 'futro', 1.0, 9.6, 7.0, 11.0, 1.0)


def cien(L, P):
    # czarny kaptur, maska z chusty i gogle spawalnicze
    head_hood(L, 'czarne', 0.9, 8)
    L.fill(HEAD['front'], 'czarne_c', 0.9, 5.0, 7.1, 8)
    L.stitch(HEAD['front'], 1.2, 5.3, 6.8, 5.3, (110, 100, 90))
    L.strap(HEAD['front'], 0, 2.0, 8, 2.9, 'skora_cz')
    for x in (1.2, 4.4):
        L.plate(HEAD['front'], 'rdza', x, 1.5, x + 2.4, 3.5, rivets=False)
        r = L.px(HEAD['front'], x + 0.5, 1.9, x + 1.9, 3.1)
        L.d.rectangle([r[0], r[1], r[2] - 1, r[3] - 1], fill=(64, 116, 108, 255))
        L.d.point([(r[0] + 1, r[1] + 1), (r[0] + 2, r[1] + 1)], fill=(186, 232, 214, 255))
    for f in ('right', 'left', 'back'):
        L.strap(HEAD[f], 0, 2.0, 8, 2.9, 'skora_cz')
    # płaszcz z czarnej skóry, klamry i pas na ukos
    torso(L, 'skora_cz')
    L.fill(BODY['front'], 'czarne_c', 2.6, 0, 5.4, 6.0)
    L.stitch(BODY['front'], 2.4, 0.4, 2.4, 11.4, (112, 100, 90))
    L.stitch(BODY['front'], 5.6, 0.4, 5.6, 11.4, (112, 100, 90))
    for y in (6.4, 8.4):
        L.strap(BODY['front'], 1.6, y, 6.4, y + 0.9, 'czarne_c', buckle=(3.4, y))
    L.diag(BODY['front'], 7.6, 0.6, 0.4, 9.6, 'skora_c', 1.1)
    for x, y in ((5.0, 3.0), (3.9, 4.3), (2.8, 5.5)):
        L.plate(BODY['front'], 'blacha', x, y, x + 0.7, y + 1.3, rivets=False)
    L.band(BODY, SIDES, 'skora_c', 10.2, 11.4, buckle_front=(3.4, 10.3))
    L.patch(BODY['back'], 'czarne', 1.4, 2.0, 6.6, 8.4, thread=(120, 108, 96))
    L.diag(BODY['back'], 0.4, 0.6, 7.6, 9.6, 'skora_c', 1.1)
    for f in SIDES:
        L.ragged(BODY[f], 12, 0.6)
    sleeves(L, 'skora_cz', 10.4)
    for f in SIDES:
        L.strap(ARM[f], 0, 6.6, 4, 7.4, 'skora_c')
        L.fill(ARM[f], 'czarne_c', 0, 8.0, 4, 10.4)
        for y in (8.6, 9.6):
            L.strap(ARM[f], 0, y, 4, y + 0.4, 'skora_cz')
    L.plate(ARM['right'], 'skora_c', 0.4, 0.8, 3.6, 3.4)
    boots(L, 'skora_cz', 5.8)
    for f in SIDES:
        for y in (6.6, 8.6):
            L.strap(LEG[f], 0, y, 4, y + 0.7, 'skora_c')
    L.d.point([L.px(LEG['front'], 1.8, 6.8)[:2], L.px(LEG['front'], 1.8, 8.8)[:2]], fill=(214, 190, 110, 255))
    trousers(P, 'czarne', 9.8, belt='skora_cz')
    P.plate(LEG['front'], 'skora_cz', 0.5, 4.2, 3.5, 6.8)
    P.strap(LEG['right'], 0, 1.6, 4, 2.4, 'skora_c')
    P.plate(LEG['right'], 'skora_c', 1.0, 1.8, 3.0, 5.0, rivets=False)
    P.plate(LEG['right'], 'blacha', 1.6, 0.6, 2.4, 1.8, rivets=False)


def lis(L, P):
    # czapka z lisiego futra z nausznikami
    head_shell(L, 'futro_lis', front=2.8, side=4.0, back=5.0)
    for f in SIDES:
        L.fur(HEAD[f], 'futro_lis', 0, 2.0, 8, 2.8 if f == 'front' else 3.4, 0.6)
    for f in ('right', 'left'):
        L.fur(HEAD[f], 'futro_lis', 2.0, 3.4, 6.0, 6.2, 1.0)
        L.fill(HEAD[f], 'futro_b', 3.2, 5.6, 4.8, 6.6)
    L.fill(HEAD['front'], 'futro_b', 3.0, 0.4, 5.0, 2.4)
    for x in (0.4, 5.8):
        L.fill(HEAD['top'], 'futro_b', x, 5.6, x + 1.8, 7.6)
    L.fur(HEAD['back'], 'futro_lis', 3.0, 4.6, 5.0, 6.8, 1.2)
    # łatana kamizelka z płótna, pomarańczowa chusta, sakwy i lina
    torso(L, 'plotno_z')
    L.fill(BODY['front'], 'plotno_c', 3.4, 2.0, 4.6, 12)
    L.stitch(BODY['front'], 3.4, 2.2, 3.4, 11.6)
    for x0 in (0.5, 4.8):
        L.patch(BODY['front'], 'skora', x0, 7.0, x0 + 2.7, 10.2)
        L.strap(BODY['front'], x0, 7.0, x0 + 2.7, 8.0, 'skora_c')
        L.rivet(*L.px(BODY['front'], x0 + 1.1, 7.6)[:2])
    for f in SIDES:
        w = BODY[f][2] - BODY[f][0]
        L.fill(BODY[f], 'plotno_o', 0, 0, w, 1.6)
    for y in range(4):
        L.fill(BODY['front'], 'plotno_o', 1.6 + y * 0.6, 1.6 + y * 0.7, 6.4 - y * 0.6, 2.3 + y * 0.7)
    L.fill(BODY['top'], 'plotno_o')
    L.patch(BODY['front'], 'szmata', 0.5, 3.4, 2.6, 5.6)
    L.band(BODY, SIDES, 'lina', 10.6, 11.6)
    L.diag(BODY['back'], 0.4, 0.8, 7.6, 10.0, 'lina', 0.9)
    L.patch(BODY['back'], 'skora', 1.4, 3.2, 6.6, 9.4)
    L.strap(BODY['back'], 1.4, 3.2, 6.6, 4.8, 'skora_c', buckle=(3.4, 4.0))
    sleeves(L, 'plotno_c', 9.6)
    for f in SIDES:
        L.strap(ARM[f], 0, 6.8, 4, 9.6, 'skora')
        L.stitch(ARM[f], 2.0, 7.0, 2.0, 9.4)
    L.patch(ARM['right'], 'plotno_o', 0.8, 1.2, 3.2, 3.4)
    boots(L, 'skora', 6.4, sole='skora_cz')
    for f in SIDES:
        L.strap(LEG[f], 0, 6.4, 4, 7.4, 'futro_lis')
    laces(L, 8.0, 3)
    trousers(P, 'plotno_z', 9.8, belt='skora')
    P.patch(LEG['front'], 'plotno_o', 0.7, 4.2, 3.3, 6.6)
    P.patch(LEG['right'], 'plotno_c', 0.6, 1.0, 3.4, 3.8)
    P.strap(LEG['right'], 0.6, 1.0, 3.4, 1.9, 'skora')
    for f in SIDES:
        P.strap(LEG[f], 0, 8.4, 4, 9.0, 'lina')


def ranger(L, P):
    # skórzana uszanka milicyjna z blaszaną odznaką
    head_shell(L, 'welna_g', front=2.6, side=4.0, back=5.0)
    for f in SIDES:
        L.fur(HEAD[f], 'futro', 0, 1.8, 8, 3.0, 0.3)
    for f in ('right', 'left'):
        L.fur(HEAD[f], 'futro', 2.0, 3.0, 6.0, 6.8, 0.6)
        L.strap(HEAD[f], 3.4, 6.6, 4.4, 8, 'skora_c')
    L.plate(HEAD['front'], 'blacha', 3.1, 0.5, 4.9, 2.1, rivets=False)
    # stary granatowy szynel, skórzany pas z koalicyjką, gwiazda z puszki
    torso(L, 'welna_g')
    for f in SIDES:
        w = BODY[f][2] - BODY[f][0]
        L.fill(BODY[f], 'welna_gc', 0, 0, w, 1.2)
    L.stitch(BODY['front'], 4.6, 1.2, 4.6, 11.8, (120, 128, 150))
    for y in (2.4, 4.6, 6.8):
        L.plate(BODY['front'], 'blacha', 3.6, y, 4.4, y + 0.8, rivets=False)
    L.patch(BODY['front'], 'welna_gc', 0.6, 6.4, 3.0, 8.4, thread=(130, 136, 156))
    sx, sy = L.px(BODY['front'], 5.2, 2.4)[:2]
    L.d.polygon([(sx + 4, sy), (sx + 6, sy + 3), (sx + 9, sy + 4), (sx + 6, sy + 6), (sx + 7, sy + 9),
                 (sx + 4, sy + 7), (sx + 1, sy + 9), (sx + 2, sy + 6), (sx - 1, sy + 4), (sx + 2, sy + 3)],
                fill=(214, 180, 90, 255), outline=(110, 86, 36, 255))
    L.diag(BODY['front'], 7.4, 0.2, 0.8, 9.0, 'skora', 1.0)
    L.diag(BODY['back'], 0.6, 0.2, 7.2, 9.0, 'skora', 1.0)
    L.band(BODY, SIDES, 'skora', 9.0, 10.6, buckle_front=(3.4, 9.3))
    L.plate(BODY['front'], 'skora_c', 0.6, 8.6, 2.4, 11.4, rivets=False)
    L.patch(BODY['back'], 'welna_gc', 1.6, 2.0, 6.4, 5.0, thread=(130, 136, 156))
    sleeves(L, 'welna_g', 10.0)
    for f in SIDES:
        L.fill(ARM[f], 'welna_gc', 0, 8.6, 4, 10.0)
    L.strap(ARM['right'], 0.6, 1.4, 3.4, 3.0, 'szmata_cz')
    L.plate(ARM['right'], 'blacha', 1.4, 1.7, 2.6, 2.7, rivets=False)
    boots(L, 'skora_cz', 6.0)
    for f in SIDES:
        L.strap(LEG[f], 0, 6.0, 4, 6.8, 'skora')
    laces(L, 7.4, 3)
    trousers(P, 'welna_gc', 9.8, belt='skora')
    for f in ('right', 'left'):
        P.fill(LEG[f], 'szmata_cz', 1.6, 0, 2.4, 9.8)
    P.patch(LEG['front'], 'skora', 0.5, 4.2, 3.5, 6.8)


def ghillie(L, P):
    trawy = ('worek', (86, 110, 46), (58, 84, 34), (130, 128, 62), 'worek_c')
    head_hood(L, 'plotno_c', 1.2, 7.0)
    for f in ('top', 'right', 'left', 'back'):
        L.strips(HEAD[f], trawy, 46, 2.4)
    for x0, x1 in ((0, 1.4), (6.6, 8)):
        L.strips((HEAD['front'][0] + x0, HEAD['front'][1], HEAD['front'][0] + x1, HEAD['front'][3]), trawy, 10, 2.4)
    L.strips((HEAD['front'][0], HEAD['front'][1], HEAD['front'][2], HEAD['front'][1] + 1.8), trawy, 18, 1.4)
    torso(L, 'plotno_c')
    for f in BODY:
        L.strips(BODY[f], trawy, 80 if f in ('front', 'back') else 40, 3.6)
    L.band(BODY, SIDES, 'lina', 9.0, 9.8)
    L.diag(BODY['front'], 0.6, 0.4, 7.4, 9.0, 'skora_c', 0.8)
    for f in SIDES:
        L.ragged(BODY[f], 12, 1.6)
    sleeves(L, 'plotno_c', 10.4)
    for f in SIDES + ('top',):
        L.strips(ARM[f], trawy, 34, 3.2)
    for f in SIDES:
        L.ragged(ARM[f], 10.4, 1.4)
    boots(L, 'worek_c', 7.0, sole='skora_c')
    for f in SIDES:
        L.strap(LEG[f], 0, 8.6, 4, 9.2, 'lina')
        L.strips((LEG[f][0], LEG[f][1] + 6.6, LEG[f][2], LEG[f][1] + 9.6), trawy, 10, 1.6)
    trousers(P, 'plotno_c', 10.4, belt='lina')
    for f in SIDES:
        P.strips(LEG[f], trawy, 44, 3.2)
        P.ragged(LEG[f], 10.4, 1.2)
        P.strips((BODY[f][0], BODY[f][1] + 9.4, BODY[f][2], BODY[f][3]), trawy, 16, 2.0)


def legion(L, P):
    # stary stalowy hełm w płóciennym pokrowcu, pasek pod brodą
    head_shell(L, 'lakier_z', front=2.6, side=4.6, back=5.6)
    for f in SIDES:
        h = {'front': 2.6, 'back': 5.6}.get(f, 4.6)
        L.plate(HEAD[f], 'stal', 0, h - 0.8, 8, h, rivets=False)
        L.strap(HEAD[f], 0, h - 2.0, 8, h - 1.3, 'guma')
    for f in ('right', 'left'):
        L.strap(HEAD[f], 3.4, 4.6, 4.3, 8, 'skora')
        L.rivet(*L.px(HEAD[f], 3.6, 2.4)[:2])
    L.patch(HEAD['top'], 'worek_c', 1.0, 1.0, 4.0, 3.6)
    # pospawane płyty malowane na zielono na płóciennej bluzie
    torso(L, 'plotno_c')
    L.plate(BODY['front'], 'lakier_z', 0.5, 1.2, 7.5, 6.2)
    L.plate(BODY['front'], 'lakier_z', 1.0, 6.4, 7.0, 8.8)
    L.plate(BODY['front'], 'blacha', 1.4, 9.0, 6.6, 10.6, ragged=True)
    L.stitch(BODY['front'], 4.0, 1.6, 4.0, 5.8, (206, 196, 176))
    nx, ny = L.px(BODY['front'], 1.6, 2.4)[:2]        # namalowana trafaretem siódemka
    L.d.line([(nx, ny), (nx + 5, ny), (nx + 2, ny + 8)], fill=(222, 218, 196, 255), width=2)
    for x in (0.8, 5.8):
        L.strap(BODY['front'], x, 0, x + 1.4, 2.0, 'skora', buckle=(x + 0.2, 0.9))
    L.plate(BODY['back'], 'lakier_z', 0.6, 1.0, 7.4, 8.4)
    L.patch(BODY['back'], 'worek_c', 1.6, 6.8, 6.4, 11.0)
    for f in ('right', 'left'):
        L.plate(BODY[f], 'stal', 0.4, 3.0, 3.6, 8.0)
        L.strap(BODY[f], 0, 8.6, 4, 9.6, 'skora')
    L.band(BODY, SIDES, 'skora', 10.8, 12, buckle_front=(3.4, 10.9))
    L.fill(BODY['top'], 'lakier_z')
    sleeves(L, 'plotno_c', 10.0)
    L.fill(ARM['top'], 'lakier_z')
    for f in SIDES:
        L.plate(ARM[f], 'lakier_z', 0, 0.2, 4, 3.6, ragged=True)
        L.strap(ARM[f], 0, 4.0, 4, 4.6, 'skora')
        L.strap(ARM[f], 0, 7.2, 4, 10.0, 'skora_c')
    L.plate(ARM['right'], 'stal', 0.6, 7.4, 3.4, 9.8)
    boots(L, 'skora_c', 6.2)
    L.plate(LEG['front'], 'stal', 0.3, 9.0, 3.7, 11.0)
    for f in SIDES:
        L.strap(LEG[f], 0, 6.2, 4, 7.0, 'skora')
    laces(L, 7.4, 2)
    trousers(P, 'plotno_c', 9.8, belt='skora')
    P.plate(LEG['front'], 'lakier_z', 0.4, 3.6, 3.6, 7.2)
    P.plate(LEG['front'], 'stal', 0.8, 7.4, 3.2, 9.6)
    P.plate(LEG['right'], 'lakier_z', 0.4, 0.8, 3.6, 3.2)
    P.patch(LEG['back'], 'worek_c', 0.8, 1.4, 3.2, 4.0)


def bastion(L, P):
    # maska spawalnicza na stalowym czerepie
    head_shell(L, 'stal', front=8, side=6.6, back=6.6)
    L.plate(HEAD['front'], 'rdza', 0.6, 1.4, 7.4, 8.0)
    r = L.px(HEAD['front'], 1.6, 3.0, 6.4, 4.6)
    L.d.rectangle([r[0] - 2, r[1] - 2, r[2] + 1, r[3] + 1], fill=(52, 48, 46, 255))
    L.d.rectangle([r[0], r[1], r[2] - 1, r[3] - 1], fill=(18, 30, 32, 255))
    L.d.line([(r[0] + 2, r[1] + 1), (r[0] + 6, r[1] + 1)], fill=(120, 214, 200, 255))
    for x in (2.4, 3.6, 4.8):
        a = L.px(HEAD['front'], x, 5.6, x + 0.5, 7.2)
        L.d.rectangle([a[0], a[1], a[2] - 1, a[3] - 1], fill=(30, 24, 22, 255))
    L.hazard(HEAD['front'], 0.6, 1.4, 7.4, 2.4)
    for f in ('right', 'left'):
        L.plate(HEAD[f], 'blacha', 2.4, 2.0, 5.6, 5.2)
        L.rivet(*L.px(HEAD[f], 3.8, 3.4)[:2])
    L.plate(HEAD['top'], 'rdza', 3.0, 0.2, 5.0, 7.8)
    for f in ('right', 'left', 'back'):
        L.plate(HEAD[f], 'rdza', 0, 5.4, 8, 6.6)
    # napierśnik z beczki, opony na ramionach, łańcuch
    torso(L, 'guma')
    L.plate(BODY['front'], 'stal', 0.2, 0.8, 7.8, 6.4)
    L.hazard(BODY['front'], 0.2, 6.4, 7.8, 8.0)
    L.plate(BODY['front'], 'rdza', 0.8, 8.2, 7.2, 10.0)
    L.plate(BODY['front'], 'stal', 1.6, 10.0, 6.4, 11.8)
    L.plate(BODY['front'], 'lakier_cz', 2.4, 2.0, 5.6, 4.8, ragged=True)
    L.chain(BODY['front'], 0.4, 1.0, 3.8, 5.4)
    L.chain(BODY['front'], 3.8, 5.4, 7.2, 1.0)
    L.plate(BODY['back'], 'rdza', 0.4, 0.8, 7.6, 7.0)
    L.plate(BODY['back'], 'stal', 1.2, 7.4, 6.8, 11.2)
    L.hazard(BODY['back'], 1.2, 2.4, 6.8, 3.8)
    for f in ('right', 'left'):
        L.plate(BODY[f], 'stal', 0.2, 2.0, 3.8, 6.0)
        L.plate(BODY[f], 'rdza', 0.2, 6.4, 3.8, 10.4)
    L.fill(BODY['top'], 'stal')
    sleeves(L, 'plotno_c', 10.0)
    L.fill(ARM['top'], 'guma')
    for f in SIDES:
        L.fill(ARM[f], 'guma', 0, 0, 4, 4.0)
        L.edge(L.px(ARM[f], 0, 0, 4, 4.0))
        L.plate(ARM[f], 'stal', 0, 6.4, 4, 10.4)
    L.plate(ARM['right'], 'rdza', 0.4, 0.8, 3.6, 3.2)
    L.chain(ARM['right'], 0.2, 4.2, 3.4, 4.8)
    boots(L, 'stal', 5.6)
    L.plate(LEG['front'], 'rdza', 0.2, 8.8, 3.8, 11.0)
    for f in SIDES:
        L.strap(LEG[f], 0, 5.6, 4, 6.8, 'guma')
        L.rivet(*L.px(LEG[f], 1.8, 7.8)[:2])
    trousers(P, 'guma', 9.8, belt='stal')
    P.plate(LEG['front'], 'stal', 0.2, 0.8, 3.8, 4.0)
    P.fill(LEG['front'], 'guma', 0.2, 4.2, 3.8, 6.2)
    P.edge(P.px(LEG['front'], 0.2, 4.2, 3.8, 6.2))
    P.plate(LEG['front'], 'rdza', 0.4, 6.4, 3.6, 9.6)
    P.plate(LEG['right'], 'rdza', 0.2, 0.8, 3.8, 5.0)
    P.hazard(LEG['right'], 0.2, 5.2, 3.8, 6.2)
    P.plate(LEG['back'], 'stal', 0.6, 1.0, 3.4, 4.0)


# kolejność = poziomy 1..5
ZESTAWY = {'tulacz': tulacz, 'zlomiarz': zlomiarz, 'lowca': lowca, 'cien': cien, 'lis': lis,
           'ranger': ranger, 'ghillie': ghillie, 'legion': legion, 'bastion': bastion}


def build(name):
    """Zwraca (warstwa humanoid, warstwa humanoid_leggings)."""
    seed = sum(map(ord, name)) * 17
    L, P = Layer(seed), Layer(seed + 1)
    ZESTAWY[name](L, P)
    for part in (HEAD, BODY, ARM, LEG):
        L.shade(part, 1.08, 0.84)
    P.shade(LEG, 1.04, 0.86)
    P.shade(BODY, 1.04, 0.90)
    return L.img, P.img


def pliki():
    """Pliki pancerzy dla paczki: warstwy na postaci i ikony: {ścieżka w zipie: bajty}."""
    files = {}
    for name in ZESTAWY:
        l1, l2 = build(name)
        for sub_dir, img in (('humanoid', l1), ('humanoid_leggings', l2)):
            buf = io.BytesIO()
            img.save(buf, 'PNG', optimize=True)
            files['assets/axon/textures/entity/equipment/%s/%s.png' % (sub_dir, name)] = buf.getvalue()
        files['assets/axon/equipment/%s.json' % name] = json.dumps(
            {'layers': {'humanoid': [{'texture': 'axon:' + name}],
                        'humanoid_leggings': [{'texture': 'axon:' + name}]}}, indent=2).encode()
    from gen_pancerze_ikony import pliki as ikony
    files.update(ikony())
    return files


def main():
    out = os.path.join(HERE, 'build', 'warstwy')
    os.makedirs(out, exist_ok=True)
    for name in ZESTAWY:
        l1, l2 = build(name)
        l1.save(os.path.join(out, name + '.png'))
        l2.save(os.path.join(out, name + '_nogi.png'))
    print('warstwy:', out, '(%d zestawów)' % len(ZESTAWY))


if __name__ == '__main__':
    main()
