"""Packages with made-up parts, ports and a made-up signed catalogue (folders, no real card)."""
import hashlib, io, json, os, pathlib, shutil, subprocess, sys, tempfile, zipfile
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True; sys.path.insert(0, H); import cards, packs, updates as U, install as I
C = '/opt/pandorydx/ports/cfw'; said = []; ok = lambda x: print('ok  ', x)
def tree(d, files):
    for f, s in files.items(): q = os.path.join(d, f); os.makedirs(os.path.dirname(q), exist_ok=True); open(q, 'w').write(s)
def all_of(d): return {os.path.relpath(os.path.join(a, f), d): open(os.path.join(a, f)).read() for a, _, fs in os.walk(d) for f in fs}
h = lambda s: hashlib.sha256(s.encode()).hexdigest(); rd = lambda q: open(q).read()
with tempfile.TemporaryDirectory(dir=C + '/build') as T:
    base, web, home, card, cache = (T + '/' + x for x in ('base', 'web', 'home', 'card', 'cache')); [os.makedirs(x) for x in (base, web + '/files', home, card + '/kiwilaser_bios')]; open(card + '/kiwilaser_bios/md5.txt', 'w').write('')
    packs.CACHE = cache; key = T + '/key.pem'; subprocess.run(['openssl', 'genrsa', '-out', key, '2048'], check=True, capture_output=True); packs.H = T + '/app'; os.makedirs(packs.H)
    open(packs.H + '/catalog.pub', 'w').write(subprocess.run(['openssl', 'rsa', '-in', key, '-noout', '-modulus'], check=True, capture_output=True, text=True).stdout.strip().split('=')[1])
    L = [{'dev': 'd', 'disk': 'd', 'mount': card, 'fs': 'vfat', 'fsver': 'FAT32', 'label': '', 'size': 1, 'model': '', 'removable': True}]
    MA, RA = 'kiwilaser/mame/', 'kiwilaser/retroarch/'
    v1 = {MA + 'mame': 'mame 1', MA + 'mame.ini': 'ini 1', MA + 'old.txt': 'old', RA + 'retroarch': 'ra 1', RA + 'versions.lock.txt': 'v1.0.0 aaa\nsnes9x bbb\n', 'roms_kiwilaser/scripts/mame.sh': 'sh 1'}
    v2 = {MA + 'mame': 'mame 2', MA + 'mame.ini': 'ini 2', MA + 'new.txt': 'new', RA + 'retroarch': 'ra 1', RA + 'versions.lock.txt': 'v1.0.0 aaa\nsnes9x bbb\n', 'roms_kiwilaser/scripts/mame.sh': 'sh 2'}
    tree(card, v1); tree(card, {MA + 'nvram/save': 'score'}); tree(base, v2)
    json.dump({'mame': {'normal': {'version': 2, 'main_sha': h('mame 2'), 'known': {h('mame 1'): 1, h('mame 2'): 2}, 'settings': {MA + 'mame.ini': [h('ini 1'), h('ini 2')]}}}, 'retroarch': {'normal': {'version': 1, 'main_sha': h('ra 1'), 'known': {h('ra 1'): 1}, 'settings': {}}}}, open(T + '/parts.json', 'w'))
    url = pathlib.Path(web, 'index.json').as_uri(); os.environ['KIWILASER_CATALOG'] = url
    def package(i, version, files, main, **k):
        n = f'{i}-{version}.zip'
        with zipfile.ZipFile(f'{web}/files/{n}', 'w') as z: [z.writestr(f, s) for f, s in files.items()]
        return {'id': i, 'title': i.title(), 'version': version, 'main': main, 'main_sha': h(next(s for f, s in files.items() if f.endswith(main))), 'room': 10, 'url': 'files/' + n, 'sha256': U.sha(f'{web}/files/{n}'), 'size': os.path.getsize(f'{web}/files/{n}')} | k
    def publish(l, sign=True):
        json.dump({'packs': [], 'packages': l}, open(web + '/index.json', 'w'))
        if sign: subprocess.run(['openssl', 'dgst', '-sha256', '-sign', key, '-out', web + '/index.sig', web + '/index.json'], check=True)
    def offers(): said.clear(); have = U.offers(T + '/parts.json', I.plan(base), None, home, said.append); return have, {i: s for i, (s, _) in U.look(card, have).items()}
    go = lambda have, *ids: U.install([have[i] for i in ids], card, cache, said.append, L)

    have, st = offers(); assert st == {'mame': 'update', 'retroarch': 'current'}, st; ok('offline: the card is compared with the parts inside the installer')
    before = all_of(card); assert go(have, 'mame') == ['mame']; a = all_of(card); assert a[MA + 'mame'] == 'mame 2' and a[MA + 'mame.ini'] == 'ini 2' and a['roms_kiwilaser/scripts/mame.sh'] == 'sh 2' and a[MA + 'nvram/save'] == 'score' and a[MA + 'new.txt'] == 'new'; assert offers()[1]['mame'] == 'current'; ok('updated: program, launcher and an unchanged settings file; the save stays')
    assert not [f for f in a if f.endswith(U.NEW)] and U.earlier(card) == {'mame': 1}; U.go_back('mame', card, said.append); b = all_of(card); assert {f: s for f, s in b.items() if not f.startswith(('kiwilaser/previous', 'kiwilaser/packages.json'))} == before, b; assert offers()[1]['mame'] == 'update'; ok('back to exactly the files before')
    U.go_back('mame', card, said.append); assert {f: s for f, s in all_of(card).items() if not f.startswith('kiwilaser/previous')} == {f: s for f, s in a.items() if not f.startswith('kiwilaser/previous')}; ok('and forward again')
    U.go_back('mame', card, said.append); tree(card, {MA + 'mame.ini': 'mine'}); go(offers()[0], 'mame'); assert rd(card + '/' + MA + 'mame.ini') == 'mine' and any('yours stays' in x for x in said); ok('a settings file the user changed is kept, and that is said')
    tree(card, {MA + 'mame': 'my own build'}); assert offers()[1]['mame'] == 'other'; ok('a program nobody published is not offered for replacing'); tree(card, {MA + 'mame': 'mame 2'})
    json.dump({'mame': {'version': 2, 'main': h('mame 2')}}, open(card + '/' + 'kiwilaser/packages.json', 'w'))

    P = {'game/pandory/game/Game': 'g1', 'game/pandory/game/game.ini': 'gi', 'game/roms_pandory/scripts/game.sh': 'gs', 'game/roms/had.zip': 'x', 'game/../../evil': 'x', 'game/kiwilaser/boot.sh': 'x'}
    port = package('game', 1, P, 'pandory/game/Game', kind='port', needs='rom.zip in pandory/game')
    ra2 = package('retroarch', 3, {RA + 'retroarch': 'ra 3', RA + 'README.txt': 'r', 'roms_pandory/scripts/x.sh': 'x'}, RA + 'retroarch', kind='part', lock='v3.0.0 ccc', known={h('ra 1'): 1})
    crt = package('mame', 9, {MA + 'mame': 'crt'}, MA + 'mame', kind='part', **{'for': 'crt'}); odd = dict(port, id='odd', kind='hologram'); publish([port, ra2, crt, odd])
    have, st = offers(); assert st == {'mame': 'current', 'retroarch': 'update', 'game': 'absent'}, st; ok('catalogue: newer part, new port; the CRT version and an unknown kind are left out')
    assert sorted(go(have, 'retroarch', 'game')) == ['game', 'retroarch']; a = all_of(card); assert a[RA + 'retroarch'] == 'ra 3' and sorted(a[RA + 'versions.lock.txt'].split('\n')) == ['', 'snes9x bbb', 'v3.0.0 ccc'] and any('rom.zip' in x for x in said)
    assert not [f for f in a if f.startswith('roms/') or f.endswith(('evil', 'boot.sh')) or f == 'roms_pandory/scripts/x.sh'] and not os.path.exists(T + '/evil'); ok('installed from the catalogue; nothing lands outside its own folders')
    U.go_back('retroarch', card, said.append); assert sorted(rd(f'{card}/{RA}versions.lock.txt').split('\n')) == ['', 'snes9x bbb', 'v1.0.0 aaa']; U.go_back('retroarch', card, said.append); assert 'v3.0.0' in rd(f'{card}/{RA}versions.lock.txt'); ok("RetroArch's version line goes back and forward with it")
    publish([package('game', 2, P | {'game/pandory/game/Game': 'g2'}, 'pandory/game/Game', kind='port', known={h('g1'): 1})]); have, st = offers(); assert st['game'] == 'update'
    open(web + '/files/game-2.zip', 'ab').write(b'x'); assert go(have, 'game') == [] and rd(card + '/pandory/game/Game') == 'g1' and any('damaged' in x for x in said); ok('a damaged download changes nothing')
    publish([dict(port, version=5)], sign=False); have, st = offers(); assert 'game' not in have and any('not signed' in x for x in said); ok('an unsigned list is ignored')

    # a new card takes the newer part along, but no port
    S = C + '/firmware/work/stock/own-dx5000'; n, o = T + '/new', T + '/orig'; os.mkdir(n); os.makedirs(o + '/roms'); [os.symlink(f'{S}/roms/{z}', f'{o}/roms/{z}') for z in ('had.zip', 'hadc.zip', 'rade.zip')]
    publish([port, ra2]); have, _ = offers(); L2 = [dict(L[0], mount=n, dev='n', disk='n'), dict(L[0], mount=o, dev='o', disk='o')]
    I.updates_file = lambda: T + '/parts.json'; I.install(o, n, base, pathlib.Path(C + '/dist/installer-changes').as_uri(), C + '/build/icache', said.append, L2, have=have); assert not os.path.exists(n + '/pandory')
    a = {f: s for f, s in ((x, rd(os.path.join(n, x))) for x in (RA + 'retroarch', RA + 'versions.lock.txt', MA + 'mame', 'kiwilaser/packages.json'))}; r = json.loads(a['kiwilaser/packages.json']); assert a[RA + 'retroarch'] == 'ra 3' and 'v3.0.0' in a[RA + 'versions.lock.txt'] and a[MA + 'mame'] == 'mame 2' and {i: v['version'] for i, v in r.items()} == {'mame': 2, 'retroarch': 3}, (a, said)
    assert {i: s for i, (s, _) in U.look(n, have).items()} == {'game': 'absent', 'mame': 'current', 'retroarch': 'current'}; ok('a new card is made with the newest versions and without ports, and is up to date')
    # two kinds of one program (normal monitor, CRT TV): one takes the place of the other and back; no file of the other kind stays behind
    X, G = 'pandory/two/two', 'pandory/two/'; f1 = {X: 'normal', G + 'a.ini': 'n1', G + 'both.txt': 'n'}; f2 = {X: 'crt', G + 'a.ini': 'c1', G + 'both.txt': 'c', G + 'debug': ''}; both = {G + 'a.ini': [h('n1'), h('c1')]}
    p1 = package('two', 1, f1, X, kind='port', needs='', known={h('normal'): 1}, settings=both, instead='two-crt', drop=[G + 'debug']); p2 = package('two-crt', 1, f2, X, kind='port', needs='', known={h('crt'): 1}, settings=both, instead='two', drop=[]); publish([p1, p2])
    have, st = offers(); assert st['two'] == st['two-crt'] == 'absent'; assert go(have, 'two') == ['two']; have, st = offers(); assert st['two'] == 'current' and st['two-crt'] == 'switch', st
    assert go(have, 'two-crt') == ['two-crt'] and all(rd(f'{card}/{f}') == s for f, s in f2.items()); have, st = offers(); assert st['two-crt'] == 'current' and st['two'] == 'switch', st
    assert go(have, 'two') == ['two'] and all(rd(f'{card}/{f}') == s for f, s in f1.items()) and not os.path.exists(f'{card}/{G}debug'); U.go_back('two', card, said.append); assert all(rd(f'{card}/{f}') == s for f, s in f2.items()), all_of(card); ok('normal and CRT version take the place of each other, also undone')
    open(f'{card}/{G}a.ini', 'w').write('mine'); have, _ = offers(); go(have, 'two'); assert rd(f'{card}/{G}a.ini') == 'mine' and rd(f'{card}/{X}') == 'normal'; ok('settings the user changed stay')
print('updates ALL OK')
