"""A finished card changed from a normal monitor to a CRT TV and back, with the real files: the same as a card made for that screen from the start."""
import hashlib, os, pathlib, sys, tempfile
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True; sys.path.insert(0, H); os.environ['KIWILASER_CATALOG'] = ''; import cards, install as I
C = '/opt/pandorydx/ports/cfw'; BASE, CRT = C + '/dist/installer-base', C + '/dist/installer-crt'; o = C + '/firmware/work/stock/own-dx5000'; said = []
SKIP = ('kiwilaser/packages.json', I.raupdate.LOCK)      # the list of versions is compared by what it says, not by the order of its lines
def tree(d): return {os.path.relpath(os.path.join(a, f), d): hashlib.file_digest(open(os.path.join(a, f), 'rb'), 'sha256').hexdigest() for a, _, fs in os.walk(d) for f in fs if os.path.relpath(os.path.join(a, f), d) not in SKIP}
with tempfile.TemporaryDirectory(dir=C + '/build') as T:
    card = lambda m: {'dev': m, 'disk': m, 'mount': m, 'fs': 'vfat', 'fsver': 'FAT32', 'label': 'X', 'size': 64 * 10**9, 'model': '', 'removable': True}; n, c = T + '/normal', T + '/crt'
    for d, k in ((n, None), (c, CRT)): os.mkdir(d); I.install(o, d, BASE, pathlib.Path(C + '/dist/installer-changes').as_uri(), C + '/build/icache', said.append, [card(o), card(d)], crt=k, ra=['snes9x2002'])
    assert any('alpha versions, not tested on a real CRT' in x and 'MAME 2010' in x and 'RetroArch' in x for x in said); N, K = tree(n), tree(c); diff = {f for f in N.keys() | K.keys() if N.get(f) != K.get(f)}; print('ok   the two kinds differ in', len(diff), 'files'); assert 'kiwilaser/screen.txt' in diff and len(diff) > 8
    os.makedirs(n + '/kiwilaser/mame/nvram', exist_ok=True); open(n + '/kiwilaser/mame/nvram/save', 'w').write('score'); N = tree(n); K['kiwilaser/mame/nvram/save'] = N['kiwilaser/mame/nvram/save']
    go = lambda to: I.change_screen(n, to, BASE, CRT, T + '/cache', said.append, [card(n)]); go(True); g = tree(n); assert I.raupdate.read(f'{n}/{I.raupdate.LOCK}') == I.raupdate.read(f'{c}/{I.raupdate.LOCK}'); assert g == K, sorted(f for f in g.keys() | K.keys() if g.get(f) != K.get(f)); assert I.crt_card(n); print('ok   changed to CRT: the same files as a card made for a CRT, saves kept')
    said.clear(); go(True); assert 'already' in said[0]; go(False); g = tree(n); assert g == N, sorted(f for f in g.keys() | N.keys() if g.get(f) != N.get(f)); assert not I.crt_card(n); print('ok   changed back: as it was before')
    u = I.updates.install; I.updates.install = lambda l, *a, **k: u(l[:1], *a, **k)      # RetroArch could not be fetched
    try: go(True); raise SystemExit('no error')
    except cards.CardError as e: assert 'not finished' in str(e) and not I.crt_card(n)
    I.updates.install = u; go(True); assert tree(n) == K; print('ok   an unfinished change is said, and can be done again')
print('screen ALL OK')
