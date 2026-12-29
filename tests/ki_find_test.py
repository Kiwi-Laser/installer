"""Killer Instinct's finder with stand-in files (their checksums take the place of the real ones; no game data): the ways people keep the game,
what is said when something is missing, and that the builder gets kinst.zip + kinst.chd under their right names."""
import importlib.util, os, shutil, sys, tempfile, zipfile, zlib
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = importlib.util.spec_from_file_location('f', os.path.join(H, 'packsrc', 'ultracombo', 'find.py')); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); data = {}
for g in m.GAMES:
    for n in g['roms']: data[n] = ((n + g['id']).encode() * 99999)[:1 << 19]; g['roms'][n] = zlib.crc32(data[n])
k1, k2 = (list(g['roms']) for g in m.GAMES); sha = {g['name']: g['sha1'] for g in m.GAMES}
def z(p, names, pre=''):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with zipfile.ZipFile(p, 'w') as a: [a.writestr(pre + n, data[n]) for n in names]
def f(p, b): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(b)
def chd(p, name='kinst', version=5): h = bytearray(b'MComprHD' + bytes(4) + version.to_bytes(4, 'big') + bytes(200)); a = {3: 80, 4: 48, 5: 84}[version]; h[a:a + 20] = bytes.fromhex(sha[name]) if name else bytes(20); f(p, bytes(h))
with tempfile.TemporaryDirectory() as T:
    n = 0
    def case(what, make, ids, *words, pick='', no=()):
        global n; n += 1; d = f'{T}/{n}'; os.makedirs(d); make(d); ok, notes = m.find([os.path.join(d, x) for x in ([pick] if isinstance(pick, str) else pick)]); t = '\n'.join(notes)
        assert [g['id'] for g in ok] == ids and all(w in t for w in words) and not any(w in t for w in no) and (words or not notes), (what, ok, notes); print('ok  ', what); return ok
    both = lambda d: (z(d + '/kinst.zip', k1), chd(d + '/kinst.chd')); mame = lambda d: (z(d + '/kinst.zip', k1), chd(d + '/kinst/kinst.chd'))
    case('zip and disk file side by side', both, ['ki1']); case("MAME's folders", mame, ['ki1']); case('MAME: only the folder kinst chosen', mame, ['ki1'], pick='kinst')
    case('both games', lambda d: (both(d), z(d + '/kinst2.zip', k2), chd(d + '/kinst2.chd', 'kinst2')), ['ki1', 'ki2']); case('unpacked ROM files', lambda d: ([f(f'{d}/{x.upper()}', data[x]) for x in k1], chd(d + '/kinst.chd')), ['ki1'])
    case('a folder inside the zip, other names', lambda d: (z(d + '/Killer Instinct (v1.5d).zip', k1, 'kinst/'), chd(d + '/Killer Instinct.chd')), ['ki1']); case('zip and disk file in two folders', lambda d: (z(d + '/a/x/kinst.zip', k1), chd(d + '/b/y/kinst.chd')), ['ki1'], pick=['a', 'b'])
    case('older kinds of disk file', lambda d: (z(d + '/kinst.zip', k1), chd(d + '/a.chd', version=4), z(d + '/kinst2.zip', k2), chd(d + '/b.chd', 'kinst2', 3)), ['ki1', 'ki2']); case('disk file with an unknown checksum but the right name', lambda d: (z(d + '/kinst.zip', k1), chd(d + '/kinst.chd', None)), ['ki1'])
    case('no disk file', lambda d: z(d + '/kinst.zip', k1), [], 'kinst.chd was not found'); case('no ROMs', lambda d: chd(d + '/kinst.chd'), [], 'not the ROMs (kinst.zip)'); case('an older version of the game', lambda d: (z(d + '/kinst.zip', k1[1:]), chd(d + '/kinst.chd')), [], 'version 1.5d is needed', 'ki-l15d.u98')
    case('not complete', lambda d: (z(d + '/kinst.zip', k1[:-1]), chd(d + '/kinst.chd')), [], 'not complete (u36-l1 missing)'); case('a damaged disk file', lambda d: (z(d + '/kinst.zip', k1), f(d + '/kinst.chd', b'<html>')), [], 'not a disk file')
    case('a damaged zip', lambda d: (f(d + '/kinst.zip', b'PK\3\4no'), chd(d + '/kinst.chd')), [], 'kinst.zip could not be read'); inzip = lambda d, *l: [zipfile.ZipFile(f'{d}/{o}', 'w', zipfile.ZIP_DEFLATED).write(f'{d}/{i}', i) or os.remove(f'{d}/{i}') for i, o in l]
    case('the disk file in a zip of its own (a tester on Windows, 2026-12-29)', lambda d: (both(d), inzip(d, ('kinst.chd', 'kinst-chd.zip'))), ['ki1'])
    def one(d):
        both(d)
        with zipfile.ZipFile(d + '/Killer Instinct.zip', 'w') as a: [a.write(f'{d}/{x}', 'KI/' + x) for x in ('kinst.zip', 'kinst.chd')]
        os.remove(d + '/kinst.zip'); os.remove(d + '/kinst.chd')
    case('one download with both in it', one, ['ki1'])
    def secret(d):
        both(d); inzip(d, ('kinst.chd', 'kinst-chd.zip')); b = bytearray(open(d + '/kinst-chd.zip', 'rb').read()); b[6] |= 1; b[b.index(b'PK\1\2') + 8] |= 1; f(d + '/kinst-chd.zip', bytes(b))
    case('a zip with a password', secret, [], 'kinst-chd.zip has kinst.chd inside, but cannot be opened here')
    case('7z', lambda d: (f(d + '/kinst.7z', b'7z'), chd(d + '/kinst.chd')), [], 'kinst.7z', 'unpack it first'); case("the box's own SNES version is not meant", lambda d: (f(d + '/roms/x', b''), zipfile.ZipFile(d + '/roms/kinst.zip', 'w').writestr('1.u14', b'x'), zipfile.ZipFile(d + '/roms/kinstb.zip', 'w').writestr('1.u14', b'x')), [])
    def raw(p, name, good=True): os.makedirs(os.path.dirname(p), exist_ok=True); g = next(g for g in m.GAMES if g['name'] == name); open(p, 'wb').write(b'x' * 1000 if good else b'y' * 1000)
    for g in m.GAMES: g['raw'] = (1000 + (g['id'] == 'ki2'), __import__('hashlib').sha1(b'x' * 1000).hexdigest())
    fin = case('a card with the finished game (Pandory)', lambda d: ([f(f'{d}/ultracombo/run/{x}', data[x]) for x in k1], raw(d + '/ultracombo/run/kinst.raw', 'kinst')), ['ki1'], pick='ultracombo')
    for good in (True, False):
        g, o = f'{T}/g{good}', f'{T}/o{good}'; os.makedirs(g); os.makedirs(o); [shutil.copy(p, f'{g}/{i:04}-{os.path.basename(p)}') for i, p in enumerate(fin[0]['files'])]; good or raw(next(f'{g}/{x}' for x in os.listdir(g) if x.endswith('.raw')), 'kinst', False)
        try: m.collect(g, o, ['ki1']); assert good and sorted(os.listdir(o)) == ['kinst.chd', 'kinst.zip'] and open(o + '/kinst.chd', 'rb').read() == b'x' * 1000
        except SystemExit as e: assert not good and "does not have the game's disk" in str(e), e
    print('ok   raw disk: taken, and refused when it was changed')
    ok = case('for the builder', lambda d: (z(d + '/KI.zip', k1[:5], 'a/'), [f(f'{d}/{x}', data[x]) for x in k1[5:]], chd(d + '/disk.chd'), inzip(d, ('disk.chd', 'disk.zip')), z(d + '/kinst2.zip', k2), chd(d + '/kinst2.chd', 'kinst2')), ['ki1', 'ki2'])
    g, o = T + '/gathered', T + '/roms'; os.makedirs(g); os.makedirs(o); [shutil.copy(p, f'{g}/{i:04}-{os.path.basename(p)}') for i, p in enumerate(sorted(ok[0]['files'] + ok[1]['files']))]; m.collect(g, o, ['ki1']); assert sorted(os.listdir(o)) == ['kinst.chd', 'kinst.zip'], os.listdir(o)
    with zipfile.ZipFile(o + '/kinst.zip') as a: assert a.namelist() == k1 and all(a.read(x) == data[x] for x in k1) and open(o + '/kinst.chd', 'rb').read(8) == b'MComprHD'; print('ok   the builder gets kinst.zip and kinst.chd, only of the chosen game')
print('ki_find ALL OK')
