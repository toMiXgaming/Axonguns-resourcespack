#!/usr/bin/env python3
"""Wyrzuca z paczki broń QualityArmory, której AxonGuns nie używa (karabiny, miecze świetlne, granaty itd.).

Użycie: python3 zrodla/usun_qa.py plik.zip [...]  (build_pack.py, buduj_1_21_11.py i dodaj_shadery.py wołają `patch`).

Numery usuniętej broni na kuszy zostają, ale pokazują zwykłą kuszę (usunięcie wpisu dałoby
broń z numerem niżej). Pliki modeli, ich warianty AxonGuns i tekstury znikają, o ile nic innego ich nie używa.
Dźwięki zostają, bo AxonGuns korzysta z nich po nazwie.
"""
import json
import os
import sys
import zipfile

# numery QA (1-85), których AxonGuns używa; nowe bronie AxonGuns (86+) i skiny (101+) nie są ruszane
ZOSTAJA = {1, 3, 4, 6, 7, 9, 11, 16, 17, 20, 25, 27, 48, 49, 51, 53, 54, 58, 60, 64, 78}
KUSZA = 'assets/minecraft/items/crossbow.json'
STARA_KUSZA = 'axon_1_21_0/assets/minecraft/models/item/crossbow.json'
BRON = 'assets/axon/items/bron.json'
STARA_BRON = 'axon_1_21_0/assets/axon/models/item/bron.json'
WARIANTY = 'assets/axon/models/bron/'
PUSTA = {'type': 'minecraft:model', 'model': 'minecraft:item/crossbow'}


def usuniety(numer):
    return 0 < numer < 86 and numer not in ZOSTAJA


def _plik(ref, rodzaj, ext):
    ns, p = ref.split(':', 1) if ':' in ref else ('minecraft', ref)
    return 'assets/%s/%s/%s.%s' % (ns, rodzaj, p, ext)


def _refy(o, out):
    if isinstance(o, dict):
        if isinstance(o.get('model'), str):
            out.add(o['model'])
        for v in o.values():
            _refy(v, out)
    elif isinstance(o, list):
        for v in o:
            _refy(v, out)
    return out


def _bez_usunietych(o):
    """Wpisy bron.json (10000 + numer) usuniętej broni wskazują na zwykłą kuszę."""
    if isinstance(o, dict):
        if str(o.get('type', '')).endswith('range_dispatch') and o.get('index', 0) == 0:
            for e in o.get('entries', []):
                if usuniety(int(e['threshold']) - 10000):
                    e['model'] = PUSTA
        for v in o.values():
            _bez_usunietych(v)
    elif isinstance(o, list):
        for v in o:
            _bez_usunietych(v)


def zmiany(z):
    """(pliki do nadpisania, pliki do usunięcia)."""
    names = set(z.namelist())
    nowe, stare = {}, set()   # stare: modele, na które wskazywały usunięte wpisy

    kusza = json.loads(z.read(KUSZA))
    for e in kusza['model']['entries']:
        if usuniety(int(e['threshold'])) and e['model'] != PUSTA:
            _refy(e['model'], stare)
            e['model'] = PUSTA
    nowe[KUSZA] = kusza
    for plik in (STARA_KUSZA, STARA_BRON):   # nakładka 1.21-1.21.3
        if plik not in names:
            continue
        d = json.loads(z.read(plik))
        for o in d.get('overrides', []):
            numer = o['predicate'].get('custom_model_data', 0)
            numer = numer - 10000 if numer > 10000 else numer   # AxonGuns: 10000 + numer QA
            if usuniety(numer) and o['model'] != 'item/crossbow':
                stare.add(o['model'])
                o['model'] = 'item/crossbow'
        nowe[plik] = d
    if BRON in names:
        d = json.loads(z.read(BRON))
        _bez_usunietych(d)
        nowe[BRON] = d
    stare = {r for r in stare if r.startswith(('qualityarmory:', 'axon:bron/'))}
    # modele broni, na które nic nie wskazuje (osierocone resztki z QA), też idą do kosza
    stare |= {'qualityarmory:' + n[len('assets/qualityarmory/models/'):-5] for n in names
              if n.startswith(('assets/qualityarmory/models/gun/', 'assets/qualityarmory/models/melee/'))
              and n.endswith('.json')}   # nowsze zipy QA mają też wpisy katalogów
    if not stare:
        return {}, set()

    def dane(n):
        return nowe[n] if n in nowe else json.loads(z.read(n))

    def domkniecie(refy):
        """Modele z rodzicami i ich tekstury."""
        modele, tekstury, kolejka = set(), set(), [_plik(r, 'models', 'json') for r in refy]
        while kolejka:
            n = kolejka.pop()
            if n in modele or n not in names:
                continue
            modele.add(n)
            d = dane(n)
            if d.get('parent'):
                kolejka.append(_plik(d['parent'], 'models', 'json'))
            for o in d.get('overrides', []):
                kolejka.append(_plik(o['model'], 'models', 'json'))
            for t in (d.get('textures') or {}).values():
                if not t.startswith('#'):
                    tekstury.add(_plik(t, 'textures', 'png'))
        return modele, tekstury

    nazwy = {r.split(':', 1)[1].rsplit('/', 1)[1] + '.json' for r in stare}
    warianty = {n for n in names if n.startswith(WARIANTY) and n.rsplit('/', 1)[1] in nazwy}
    zywe = set()
    for n in names:
        if '/items/' in n and n.endswith('.json'):
            _refy(dane(n), zywe)
        elif n.startswith('assets/minecraft/models/'):
            zywe.add('minecraft:' + n[len('assets/minecraft/models/'):-5])
        elif n.startswith('axon_1_21_0/') and '/models/item/' in n and n.endswith('.json'):
            d = dane(n)
            zywe.update(o['model'] for o in d.get('overrides', []))
            if d.get('parent'):
                zywe.add(d['parent'])
    modele_zywe, tekstury_zywe = domkniecie(zywe)
    modele_stare, tekstury_stare = domkniecie(stare)
    modele_war, tekstury_war = domkniecie({'axon:' + n[len('assets/axon/models/'):-5] for n in warianty})
    usun = (modele_stare | modele_war) - modele_zywe
    tekstury = {t for t in (tekstury_stare | tekstury_war) - tekstury_zywe if t in names}
    usun |= tekstury | {t + '.mcmeta' for t in tekstury if t + '.mcmeta' in names}
    return nowe, usun


def patch(path):
    with zipfile.ZipFile(path) as z:
        nowe, usun = zmiany(z)
    if not nowe:
        print('usun_qa: %s, nic do usunięcia' % os.path.basename(path))
        return
    tmp = path + '.tmp'
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for i in zin.infolist():
            if i.filename in usun:
                continue
            if i.filename in nowe:
                zout.writestr(i, json.dumps(nowe[i.filename], separators=(',', ':'), ensure_ascii=False))
            else:
                zout.writestr(i, zin.read(i.filename))
    os.replace(tmp, path)
    print('usun_qa: %s, usunięto %d plików' % (os.path.basename(path), len(usun)))


if __name__ == '__main__':
    for p in sys.argv[1:]:
        patch(p)
