"""The whole install on folders with a pretend card list (no real card is touched).   install_test.py full|refuse|broken"""
import functools, hashlib, http.server, os, shutil, sys, tempfile, threading
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True; sys.path.insert(0, H); import cards, firmware, install as I
C = '/opt/pandorydx/ports/cfw'; BASE = C + '/dist/installer-base'; OWN = C + '/firmware/work/stock/own-dx5000'; DONE = C + '/dist/firmware/own-dx5000'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=C + '/dist/installer-changes')); threading.Thread(target=s.serve_forever, daemon=True).start(); URL = f'http://127.0.0.1:{s.server_port}'
def fails(word, f):
    try: f()
    except (cards.CardError, firmware.FirmwareError, OSError) as e: assert word in str(e), e; print('ok   refused:', str(e).splitlines()[0]); return
    raise AssertionError('no error: ' + word)
def sums(d): return {os.path.relpath(os.path.join(a, f), d).replace(os.sep, '/'): firmware.md5(os.path.join(a, f)) for a, _, fs in os.walk(d) for f in fs}
quiet = lambda *a: None
with tempfile.TemporaryDirectory(dir=C + '/build') as T:
    o, n = T + '/orig', T + '/new'; shutil.copytree(OWN, o); os.mkdir(n)
    card = lambda m, **k: {'dev': m, 'disk': m, 'mount': m, 'fs': 'vfat', 'fsver': 'FAT32', 'label': 'X', 'size': 8 * 10**9, 'model': '', 'removable': True} | k
    L = [card(o), card(n)]; go = lambda l=L, new=n, base=BASE, url=URL: I.install(o, new, base, url, T + '/cache', quiet, l)
    if sys.argv[1] == 'full':
        before = sums(o); go(); assert sums(o) == before; print('ok   original card unchanged')
        want = sums(BASE); got = sums(n); extra = set(got) - set(want); assert all(got[k] == v for k, v in want.items())
        assert extra == {'kiwilaser_bios/md5.txt', 'kiwilaser_bios/checked', 'kiwilaser/packages.json'} | {f'{d}/{z}' for d in ('roms', 'kiwilaser_bios') for z in ('had.zip', 'hadc.zip', 'rade.zip')}, extra; print('ok   card = base + patched files,', len(got), 'files')
        for z in ('had.zip', 'hadc.zip', 'rade.zip'): assert got['roms/' + z] == got['kiwilaser_bios/' + z] == firmware.md5(f'{DONE}/{z}')
        [os.chmod(f'{n}/roms/{z}', 0o644) for z in ('had.zip', 'hadc.zip')]; shutil.copy(OWN + '/roms/had.zip', n + '/roms/had.zip'); os.remove(n + '/roms/hadc.zip'); open(n + '/roms/rade.zip.kwnew', 'w').write('x'); I.put_back(n)
        g2 = sums(n); assert {k: v for k, v in g2.items() if not k.endswith('kwnew')} == {k: v for k, v in got.items()}; print('ok   repair')
        fails('not empty', go); assert sums(n) == g2
        c = T + '/crtcard'; os.mkdir(c); CRT = C + '/dist/installer-crt'; I.install(o, c, BASE, URL, T + '/cache', quiet, [card(o), card(c)], crt=CRT); gc = sums(c); wc = sums(CRT); assert all(gc[k] == v for k, v in wc.items()) and all(gc[k] == v for k, v in want.items() if k not in wc) and set(gc) == set(got) | set(wc)
        assert I.crt_card(c) and not I.crt_card(n) and gc['kiwilaser/retroarch/retroarch'] != got['kiwilaser/retroarch/retroarch'] and gc['kiwilaser/mame/mame'] != got['kiwilaser/mame/mame']; print('ok   CRT card = the same card with', len(wc), 'files from the CRT set:', len(set(wc) & set(want)), 'replaced')
    if sys.argv[1] == 'refuse':
        fails('same one', lambda: go(new=o)); fails('same device', lambda: go([card(o, disk='d'), card(n, disk='d')])); fails('inside this computer', lambda: go([card(o), card(n, removable=False)]))
        fails('must be FAT32', lambda: go([card(o), card(n, fs='exfat', fsver='1.0')])); fails('must be FAT32', lambda: go([card(o), card(n, fsver='FAT16')])); fails('top folder', lambda: go([card(o)]))
        du = shutil.disk_usage; shutil.disk_usage = lambda p: du(p)._replace(free=9 * 10**8); fails('too small', go); shutil.disk_usage = du
        fails('not complete', lambda: I.install(o, n, BASE, URL, T + '/cache', quiet, L, crt=T + '/nothing')); assert os.listdir(n) == []
        fails('refused', lambda: go(url='http://127.0.0.1:1'))
        os.makedirs(o + '/x'); shutil.move(o + '/roms/hadc.zip', o + '/x/hadc.zip'); fails('not an original', go); assert os.listdir(n) == []; print('ok   nothing was written in any refused case')
        fails('not a kiwilaser card', lambda: I.put_back(o))
    if sys.argv[1] == 'broken':
        w = cards.write; k = [0]
        def pulled(*a, **q):
            k[0] += 1
            if k[0] == 40: raise OSError(5, 'Input/output error')
            return w(*a, **q)
        cards.write = pulled; fails('Input/output', go); cards.write = w; assert os.listdir(n + '/roms') == []; print('ok   card pulled out: no packs in roms, so the box never starts half a firmware')
        n2 = T + '/n2'; os.mkdir(n2); r = os.read; left = [1]
        def flip(fd, z):
            b = r(fd, z)
            if left[0] and b and os.readlink(f'/proc/self/fd/{fd}').startswith(os.path.realpath(n2)): left[0] = 0; return bytes([b[0] ^ 1]) + b[1:]
            return b
        os.read = flip; fails('reads back wrong', lambda: go([card(o), card(n2)], n2)); os.read = r
print(sys.argv[1], 'ALL OK')
