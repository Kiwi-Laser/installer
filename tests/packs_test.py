"""The pack system with made-up packs and a made-up signed catalogue (nothing is compiled, no real game is used)."""
import hashlib, io, json, os, pathlib, subprocess, sys, tarfile, tempfile, zipfile
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True; sys.path.insert(0, H); import cards, packs, install as I
C = '/opt/pandorydx/ports/cfw'; said = []
BUILD = '''#!/bin/bash
[ -f "$TOOLS/tool-1/sdk/hello" ] || exit 1
for i in ${3//,/ }; do mkdir -p "$2/pandory/$i" "$2/roms_pandory/scripts"; echo %s > "$2/pandory/$i/prog"; printf '#!/bin/sh\\ncd /media/usb0/pandory/%%s\\n' $i > "$2/roms_pandory/scripts/$i.sh"; done
'''
FIND = '''def find(folders):
    return [{'id': 'toy', 'title': 'Toy Game', 'files': [], 'room': 1000, 'script': 'toy', 'result': 'toy/prog'}], ['a note']
'''
def tar(path, files):
    with tarfile.open(path, 'w:gz') as t:
        for n, s in files.items():
            i = tarfile.TarInfo(n); b = s.encode(); i.size = len(b); i.mode = 0o755; t.addfile(i, io.BytesIO(b))
def entry(d, i, f, **k): return {'id': i, **k, 'url': 'files/' + f, 'sha256': hashlib.sha256(open(f'{d}/files/{f}', 'rb').read()).hexdigest(), 'size': os.path.getsize(f'{d}/files/{f}')}
def pack(d, version, mark): f = f'toy-{version}.tar.gz'; tar(f'{d}/files/{f}', {'find/find.py': FIND, 'build.sh': BUILD % mark}); return entry(d, 'toy', f, type='builder', version=version, title='Toy', tools=['tool-1'])
def ok(x): print('ok  ', x)
with tempfile.TemporaryDirectory(dir=C + '/build') as T:
    home, web, card = T + '/home', T + '/web', T + '/card'; [os.makedirs(x + '/files') for x in (home, web)]; os.makedirs(card + '/kiwilaser_bios'); open(card + '/kiwilaser_bios/md5.txt', 'w').write('x')
    L = [{'dev': 'd', 'disk': 'd', 'mount': card, 'fs': 'vfat', 'fsver': 'FAT32', 'label': '', 'size': 1, 'model': '', 'removable': True}]
    packs.CACHE = T + '/cache'; key = T + '/key.pem'; subprocess.run(['openssl', 'genrsa', '-out', key, '2048'], check=True, capture_output=True)
    pub = subprocess.run(['openssl', 'rsa', '-in', key, '-noout', '-modulus'], check=True, capture_output=True, text=True).stdout.strip().split('=')[1]
    packs.H = T + '/app'; os.makedirs(packs.H); open(packs.H + '/catalog.pub', 'w').write(pub); import shutil; shutil.copy(H + '/pack-build.sh', packs.H)
    tar(f'{home}/files/tool-1.tar.gz', {'sdk/hello': 'x'})
    json.dump({'tools': [entry(home, 'tool-1', 'tool-1.tar.gz')], 'packs': [pack(home, 1, 'one')]}, open(home + '/index.json', 'w'))
    url = pathlib.Path(web, 'index.json').as_uri()
    def publish(doc, sign=True):
        open(web + '/index.json', 'w').write(json.dumps(doc))
        if sign: subprocess.run(['openssl', 'dgst', '-sha256', '-sign', key, '-out', web + '/index.sig', web + '/index.json'], check=True)
    def add():
        os.environ['KIWILASER_CATALOG'] = url; said.clear(); h, notes, files = packs.find(home, [], said.append)
        got = I.add_cps2(home, T, [i for i, _ in h], card, T + '/out', said.append, L); return h, notes, got
    h, notes, got = add(); assert got == ['toy'] and notes == ['a note'] and open(card + '/kiwilaser/toy/prog').read() == 'one\n' and any('could not be read' in x for x in said), (got, said); ok('built-in pack built with its tool; no catalogue is not an error')
    s = open(card + '/roms_kiwilaser/scripts/toy.sh').read(); assert s == '#!/bin/sh\n#ES-NAME: Toy Game\ncd /media/usb0/kiwilaser/toy\n', s; ok('folder names and title in the launcher')
    assert packs.on_card(card)['toy'] == {'pack': 'toy', 'version': 1} and packs.status(card) == {'toy': 'on the card'}; ok('the card records the version')
    new = pack(web, 2, 'two'); publish({'packs': [new], 'installer': {'version': packs.VERSION + 1, 'url': 'there'}}); packs.scan(home); packs.find(home, []); assert packs.status(card) == {'toy': 'update'}; ok('a newer pack online shows as an update')
    h, notes, got = add(); assert got == ['toy'] and open(card + '/kiwilaser/toy/prog').read() == 'two\n' and packs.on_card(card)['toy']['version'] == 2 and any('newer installer' in x for x in said); ok('updated from the catalogue; told about a newer installer')
    bad = pack(web, 3, 'evil'); publish({'packs': [bad]}, sign=False); h, notes, got = add(); assert open(card + '/kiwilaser/toy/prog').read() == 'one\n' and any('not signed' in x for x in said), said; ok('a changed list without a new signature is ignored')
    publish({'packs': [bad]}); open(web + '/files/toy-3.tar.gz', 'ab').write(b'x'); packs.CACHE = T + '/cache2'; h, notes, got = add(); assert got == [] and any('could not be looked at' in x and 'damaged' in x for x in notes), (got, notes); ok('a damaged download is refused')
    z = T + '/port.zip'
    with zipfile.ZipFile(z, 'w') as a:
        for n, s in (('game/pandory/game/Game', 'b'), ('game/roms_pandory/scripts/game.sh', '#!/bin/sh\n'), ('game/../../evil', 'x'), ('game/roms/had.zip', 'x')): a.writestr(n, s)
    shutil.copy(z, web + '/files/port-1.zip'); publish({'packs': [entry(web, 'game', 'port-1.zip', type='port', version=1, title='A Port')]}); packs.CACHE = T + '/cache3'; os.remove(home + '/index.json'); h, notes, got = add()
    assert got == ['game'] and os.path.isfile(card + '/pandory/game/Game') and os.path.isfile(card + '/roms_pandory/scripts/game.sh') and not os.path.exists(card + '/roms/had.zip') and not os.path.exists(T + '/evil'); ok('a ready port is added as published, nothing outside pandory/ and roms_pandory/')
os.environ['KIWILASER_CATALOG'] = ''
with tempfile.TemporaryDirectory() as T:
    h, n, _ = packs.find(T, [T]); assert not h and 'missing from this installer' in n[0]; ok('an installer without its builders says so')
    [os.makedirs(f'{T}/r/{x}') for x in ('a/b/c/d/e', 'z')]; z = lambda p, *n: [zipfile.ZipFile(f'{T}/r/{p}', 'w').writestr(x, 'x') for x in n]; z('one.zip', 'rom.1'); z('big.zip', 'ffight.zip'); z('had.zip', 'x'); open(T + '/r/z/sf2.7z', 'w').close(); open(T + '/r/bad.zip', 'w').write('no')
    t = '\n'.join(packs.seen([T + '/r', T + '/gone'])); assert all(w in t for w in ('3 zip files were looked at', 'big.zip has packed files inside: unpack it first', 'sf2.7z cannot be looked into', 'bad.zip could not be read', 'Folders deeper inside', 'gone cannot be opened')) and 'had.zip' not in t, t; ok('a search without a result always says what was there')
    e = {'version': 5, 'games': 3}; assert packs.since(e) == 3 and packs.since({'version': 5}) == 5; packs.P.clear(); packs.P['k'] = e | {'type': 'builder', 'title': 'K', 'id': 'k'}; packs.on_card = lambda c: {'g': {'pack': 'k', 'version': 3}, 'h': {'pack': 'k', 'version': 2}}; assert packs.builders('x') == [(packs.P['k'], 1)] and packs.outdated('x') == 1; ok('a better search alone does not offer every game again')
print('packs ALL OK')
