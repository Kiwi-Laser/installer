"""The search of the NBA Jam pack: made-up files with the right checksums (no game data), in the forms people have them. ROMS=<folder with a real nbajam.zip> adds that."""
import io, os, struct, sys, tempfile, zipfile, zlib
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True; sys.path.insert(0, H + '/packsrc/nbajam'); import find as F
T = [0] * 256
for n in range(256):
    c = n
    for _ in range(8): c = c >> 1 ^ (0xedb88320 if c & 1 else 0)
    T[n] = c
BACK = {t >> 24: n for n, t in enumerate(T)}
def forge(crc, size=0x20000):
    """size bytes with this CRC-32: the last four are worked out"""
    b = struct.pack('<I', crc) * (size // 4 - 1); want = crc ^ 0xffffffff; have = zlib.crc32(b) ^ 0xffffffff; idx = []
    for _ in range(4): n = BACK[want >> 24]; idx.append(n); want = (want ^ T[n]) << 8 & 0xffffffff
    out = b''
    for n in reversed(idx): out += bytes([(have ^ n) & 255]); have = have >> 8 ^ T[n]
    b += out; assert zlib.crc32(b) == crc; return b
data = {}
def rom(c): return data.setdefault(c, forge(int(c, 16)))
def files(g, pick=0): return [(n, c) for group in F.GAMES[g][3] for n, c in group[min(pick, len(group) - 1)]]
def z(path, l):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as a: [a.writestr(f'x{i}.{n}', rom(c) if isinstance(c, str) else c) for i, (n, c) in enumerate(l)]
    return path
def ids(r): return [g['id'][:-7] for g in r[0]]
def ok(x): print('ok  ', x)
with tempfile.TemporaryDirectory(dir=os.environ.get('TMP_BIG', '/opt/pandorydx/ports/cfw/build')) as D:
    d = lambda n: os.path.join(D, n)
    for g in F.GAMES:
        z(d(f'{g}/whatever.zip'), files(g)); r = F.find([d(g)]); assert ids(r) == [g] and not r[1], (g, r); assert r[0][0]['script'] == g and r[0][0]['result'] == f'nbajam/recomp/{g}.so'
    ok('each of the five games from a zip with any name, and no word about the others')
    for g, p in (('nbajamte', 1), ('nbahangt', 1), ('nbamht', 1)): z(d(f'alt-{g}/a.zip'), files(g, p)); assert ids(F.find([d(f'alt-{g}')])) == [g]
    ok('the other versions the game knows: L1.1, 1.03, T.E. from its source repository')
    l = files('nbamht'); z(d('split/nbamht.zip'), l[:2]); z(d('split/nbahangt.zip'), l[2:]); r = F.find([d('split')]); assert ids(r) == ['nbamht'] and len(r[0][0]['files']) == 2 and not r[1], r; ok('Maximum Hangtime split between two zips')
    os.makedirs(d('loose/a')); [open(d(f'loose/a/{i}'), 'wb').write(rom(c)) for i, (_, c) in enumerate(files('nbajam'))]; assert ids(F.find([d('loose')])) == ['nbajam']; ok('unpacked files')
    b = open(z(d('t/i.zip'), files('nbajam')), 'rb').read(); z(d('nested/my roms.zip'), [('nbajam.zip', b)]); r = F.find([d('nested')]); assert ids(r) == ['nbajam'], r; ok('a zip in a zip')
    z(d('all/a.zip'), files('nbajam')); z(d('all/b.zip'), files('nbajamte')); z(d('all/c.zip'), files('nbahangt')); assert ids(F.find([d('all')])) == ['nbajam', 'nbajamte', 'nbahangt'] ; ok('three at once')
    z(d('miss/nbajam.zip'), files('nbajam')[:-2]); r = F.find([d('miss')]); assert not r[0] and 'files are missing (ug23, uj23)' in r[1][0], r
    z(d('ver/nbajam.zip'), [('uj12', b'x' * 0x80000)] + files('nbajam')[2:]); r = F.find([d('ver')]); assert not r[0] and "another version of the game's program: revision 3.01" in r[1][0], r
    z(d('un/nbahangt.zip'), [(f'u{i}', b'x%d' % i * 0x40000) for i in range(3)]); r = F.find([d('un')]); assert not r[0] and 'none of the files' in r[1][0], r
    os.makedirs(d('bad')); open(d('bad/nbajam.zip'), 'w').write('no zip'); open(d('bad/nba jam.7z'), 'w').write('x'); r = F.find([d('bad')]); assert not r[0] and len(r[1]) == 2 and all(('damaged' in x) or ('unpack it first' in x) for x in r[1]), r; ok('incomplete, another version, unknown, damaged, 7z: each says why')
    z(d('none/ffight.zip'), [('a', b'x' * 0x80000)]); os.makedirs(d('empty')); assert F.find([d('none'), d('empty')]) == ([], []); assert F.find([d('gone')])[0] == []; ok('other games are not mentioned')
    F.collect(d('all'), d('to'), ['nbajam-recomp', 'nbahangt-recomp']); assert sorted(os.listdir(d('to'))) == ['nbahangt', 'nbajam']
    with zipfile.ZipFile(d('to/nbajam/nbajam.zip')) as a: assert {i.CRC for i in a.infolist()} == {int(c, 16) for _, c in files('nbajam')} and a.testzip() is None
    ok('collected: one clean zip for each game')
    if R := os.environ.get('ROMS'): assert ids(F.find([R])) == ['nbajam']; ok('the real nbajam.zip')
print('nbajam find ALL OK')
