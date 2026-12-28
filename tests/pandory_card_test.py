"""A card that runs Pandory, made from older published zips, is updated with the catalogue as it is (github/catalog, not uploaded yet is fine). Needs the zips in build/ports-dl."""
import glob, hashlib, json, os, pathlib, shutil, sys, tempfile, zipfile
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True; sys.path.insert(0, H); import packs, updates as U, install as I
C = '/opt/pandorydx/ports/cfw'; DL = C + '/build/ports-dl/'; ok = lambda x: print('ok  ', x, flush=True); os.environ['KIWILASER_CATALOG'] = pathlib.Path(C + '/github/catalog/index.json').as_uri()
OLD = ('es-pandorydx~es-pandorydx-20261225-v74~es-pandory-74.zip', 'retroarch-pandorydx-builder~retroarch-pandorydx-20261221~retroarch.zip', 'mame~pandorydx-20261215~mame.zip', 'openjazz~pandorydx-20261222-2~openjazz.zip', 'nestopia-pandorydx~pandorydx-20261221-2~nestopia.zip')
def unzip(z, to, skip=()):
    with zipfile.ZipFile(z) as a:
        for i in a.infolist():
            f = '/'.join(i.filename.split('/')[1:])
            if i.is_dir() or not f or f in skip: continue
            q = os.path.join(to, f); os.makedirs(os.path.dirname(q), exist_ok=True)
            with a.open(i) as x, open(q, 'wb') as y: shutil.copyfileobj(x, y, 1 << 20)
def tree(d): return {os.path.relpath(os.path.join(a, f), d): U.sha(os.path.join(a, f)) for a, _, fs in os.walk(d) for f in fs}
with tempfile.TemporaryDirectory(dir=C + '/build') as T:
    card, cache = T + '/card', T + '/cache'; os.makedirs(card); os.makedirs(cache + '/packs'); packs.CACHE = cache
    for z in OLD: unzip(DL + z, card)
    put = lambda f, s: (os.makedirs(os.path.dirname(f'{card}/{f}'), exist_ok=True), open(f'{card}/{f}', 'w').write(s))
    put('roms/had.zip', 'firmware'); put('roms/mslug.zip', 'game'); put('pandory/pandory', 'launcher'); put('pandory/openjazz/data/JAZZ.000', 'mine'); put('pandory/es/es_settings.cfg', 'my menu settings'); put('pandory_backups/had.zip', 'original')
    S = 'pandory/retroarch/retroarch.overrides.cfg'; open(f'{card}/{S}', 'a').write('\nvideo_smooth = "true"\n'); put('pandory/sfiii/sfiii', 'a test build of my own'); mine = tree(card)
    assert U.card_kind(card) == 'pandory' and not U.card_kind(T); L = [{'dev': 'd', 'disk': 'd', 'mount': card, 'fs': 'vfat', 'fsver': 'FAT32', 'label': '', 'size': 1, 'model': '', 'removable': True}]
    have = U.offers(C + '/installer/parts.json', [], None, C + '/dist/installer-packs', print, 'pandory'); st = {i: s for i, (s, _) in U.look(card, have).items()}; up = sorted(i for i, s in st.items() if s == 'update')
    assert up == ['openjazz', 'pandory-es', 'pandory-mame', 'pandory-retroarch'] and st['sfiii'] == 'other' and st['pandory-nestopia'] == 'current' and st['amiberry'] == 'absent' and not set(U.PARTS) & set(have), st; ok('found: ' + ', '.join(f"{have[i]['title']} {U.day(U.look(card, have)[i][1])} -> {U.day(have[i]['version'])}" for i in up))
    by = {U.sha(f): f for f in glob.glob(DL + '*.zip')}
    for i in up: os.link(by[have[i]['sha256']], f"{cache}/packs/{i}-{have[i]['sha256'][:16]}.zip") if os.stat(DL).st_dev == os.stat(cache).st_dev else shutil.copy(by[have[i]['sha256']], f"{cache}/packs/{i}-{have[i]['sha256'][:16]}.zip")
    said = []; assert sorted(U.install([have[i] for i in up], card, cache, said.append, L)) == up; now = tree(card); assert any(S in x and 'yours stays' in x for x in said)
    want = {}
    for i in up: unzip(by[have[i]['sha256']], T + '/fresh', have[i]['once'])
    fresh = tree(T + '/fresh'); wrong = [f for f, h in fresh.items() if now.get(f) != h]; assert wrong == [S], wrong[:9]; assert now[S] == mine[S]; ok(f'{len(fresh)} files are the same as in the newest zips; only the settings file changed by hand is kept')
    M = 'roms_pandory/scripts/mame.sh'
    with zipfile.ZipFile(by[have['pandory-mame']['sha256']]) as z: assert now[M] == hashlib.sha256(z.read('mame/' + M)).hexdigest()
    ok("MAME's own launcher stays, not the one that comes with the menu")
    A = 'pandory/kiwilaser-installer/'; touched = [f for f in now if mine.get(f) != now[f] and f not in fresh and not f.startswith(A)]; assert not touched, touched; assert not [f for f in mine if f not in now], 'something is gone'
    assert all(now[f] == mine[f] for f in ('roms/had.zip', 'roms/mslug.zip', 'pandory/pandory', 'pandory/openjazz/data/JAZZ.000', 'pandory/es/es_settings.cfg', 'pandory_backups/had.zip', 'pandory/sfiii/sfiii')) and set(os.listdir(card)) == {'roms', 'pandory', 'roms_pandory', 'pandory_backups'}; ok('firmware, games, launcher, data, menu settings and the own test build are untouched; no new folder at the top')
    assert {s for i, (s, _) in U.look(card, have).items() if i in up} == {'current'}
    for i in up: U.go_back(i, card, said.append)
    back = {f: h for f, h in tree(card).items() if not f.startswith(A)}; assert back == mine, [f for f in set(back) | set(mine) if back.get(f) != mine.get(f)][:9]; ok('going back gives exactly the card from before')
print('pandory card ALL OK')
