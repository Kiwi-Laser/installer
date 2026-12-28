"""Copying games: folders with a pretend card list, small stand-in games (the user's backup is never touched)."""
import io, os, shutil, sys, tempfile, zipfile
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True; sys.path.insert(0, H); import cards, firmware, games, install as I
C = '/opt/pandorydx/ports/cfw'; OWN = C + '/firmware/work/stock/own-dx5000'; log = []
def sums(d): return {os.path.relpath(os.path.join(a, f), d): firmware.md5(os.path.join(a, f)) for a, _, fs in os.walk(d) for f in fs}
def put(p, b): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(b)
def fails(word, f):
    try: f()
    except cards.CardError as e: assert word in str(e), e; print('ok   refused:', e); return
    raise AssertionError('no error: ' + word)
with tempfile.TemporaryDirectory(dir=C + '/build') as T:
    o, n, base = T + '/orig', T + '/new', T + '/base'; shutil.copytree(OWN, o); os.mkdir(n)
    put(base + '/kiwilaser/x', b'base'); put(base + '/roms_fc/Nova.nes', b'ours')
    def z(name):
        b = io.BytesIO(); zipfile.ZipFile(b, 'w').writestr(name, b'q' * 50); return b.getvalue()
    G = {'roms/a game.zip': b'a' * 70000, 'roms/kof97.zip': z('232-p1.bin'), 'roms/0001.zip': z('Mario (USA).nes'), 'roms/ad.zip': z('ad.smc'), 'roms/md_x.zip': z('x.bin'), 'movies/kof97.avi': b'k' * 5, 'movies/nobody.avi': b'n', 'roms/samples/s.zip': b's', 'roms_md/b.md': b'b' * 9, 'roms_fc/Nova.nes': b'users own', 'romsp/c.bin': b'c' * 40000, 'romsp/c.srm': b'save', 'romsp/bios.bin': b'B' * 524288, 'romsp/scph1001.bin': b'S' * 524288, 'movies/0001.avi': b'v' * 99}
    for k, v in G.items(): put(f'{o}/{k}', v)
    put(o + '/fileri_kiwilaser/no.zip', b'n'); put(o + '/roms_kiwilaser/no.zip', b'n'); os.makedirs(o + '/roms_sfc')
    f = games.scan(o); assert {g: len(l) for g, l in f.items()} == {'arcade': 3, 'nes': 2, 'snes': 1, 'megadrive': 2, 'playstation': 4, 'videos': 3}, f; assert not any(r.lower().endswith(('had.zip', 'hadc.zip', 'rade.zip')) for l in f.values() for r, _ in l); print('ok   found the games, not the firmware or other folders')
    assert games.pick(f, 'none') == [] and len(games.pick(f, 'all')) == 14 and [r for r, _ in games.pick(f, 'arcade')] == ['roms/a game.zip', 'roms/kof97.zip', 'roms/samples/s.zip', 'movies/kof97.avi'] and not any('movies' in r for r, _ in games.pick(f, 'arcade,novideos')); fails('Unknown kind', lambda: games.pick(f, 'gmes')); print('ok   choices')
    card = lambda m: {'dev': m, 'disk': m, 'mount': m, 'fs': 'vfat', 'fsver': 'FAT32', 'label': 'X', 'size': 8 * 10**9, 'model': '', 'removable': True}; L = [card(o), card(n)]; before = sums(o); U = 'file://' + C + '/dist/installer-changes'
    I.install(o, n, base, U, T + '/cache', log.append, L, copy=games.pick(f, 'arcade,nes,snes,megadrive')); got = sums(n)
    assert all(got[k] == before[k] for k in G if k[:6] != 'romsp/' and 'nobody' not in k and 'Nova' not in k) and not any(k.startswith('romsp') for k in got); assert open(n + '/roms_fc/Nova.nes', 'rb').read() == b'ours'; assert any('LEFT OUT' in l for l in log); print('ok   install with games; a file we ship is not replaced, and that is reported')
    assert got['roms/had.zip'] == got['kiwilaser_bios/had.zip'] != before['roms/had.zip']; assert '  100%' in log, log; print('ok   patched firmware in roms, not the stock one; progress reaches 100%')
    put(n + '/romsp/c.srm', b'SAVE'); log.clear(); I.add_games(o, n, games.pick(f, 'all'), log.append, L); g2 = sums(n); assert g2['romsp/c.bin'] == before['romsp/c.bin'] and open(n + '/romsp/c.srm', 'rb').read() == b'SAVE'; assert {k: v for k, v in g2.items() if not k.startswith('romsp') and not k.startswith('roms_kiwilaser/bios/')} == got; assert open(n + '/roms_kiwilaser/bios/scph1001.bin', 'rb').read(1) == b'S' and 'roms_kiwilaser/bios/bios.bin' not in g2; print('ok   PlayStation BIOS where RetroArch looks'); print('ok   adding games later keeps everything on the card, saves too')
    fails('not a kiwilaser card', lambda: I.add_games(n, o, []))
    du = shutil.disk_usage; shutil.disk_usage = lambda p: du(p)._replace(free=10); shutil.rmtree(n + '/romsp'); fails('not enough room', lambda: I.add_games(o, n, games.pick(f, 'all'), log.append, L)); assert not os.path.exists(n + '/romsp'); shutil.disk_usage = du
    os.chmod(o + '/romsp/c.bin', 0); put(o + '/romsp/bad:name.bin', b'x'); log.clear(); I.add_games(o, n, games.scan(o)['playstation'], log.append, L); os.chmod(o + '/romsp/c.bin', 0o644); t = '\n'.join(log); assert 'c.bin: could not be read' in t and 'cannot store this name' in t and sorted(os.listdir(n + '/romsp')) == ['bios.bin', 'c.srm', 'scph1001.bin']; os.remove(o + '/romsp/bad:name.bin'); print('ok   an unreadable game is reported, the rest goes on')
    w = cards.write
    def pulled(s, d, **k): open(d, 'wb').write(b'half'); raise OSError(5, 'Input/output error')
    cards.write = pulled
    try: I.add_games(o, n, games.scan(o)['playstation'], log.append, L); raise AssertionError('card pulled out was not noticed')
    except OSError as e: assert e.errno == 5
    cards.write = w; I.add_games(o, n, games.scan(o)['playstation'], log.append, L); assert sums(n)['romsp/c.bin'] == before['romsp/c.bin'] and not [k for k in sums(n) if k.endswith('.kwnew')]; print('ok   card pulled out while copying: the next run finishes it, no half game left')
    assert sums(o) == before; print('ok   original unchanged')
with tempfile.TemporaryDirectory() as T:
    os.makedirs(T + '/roms'); open(T + '/roms/a.zip', 'wb').write(b'x' * 10); open(T + '/roms/b.zip', 'wb').write(b'x' * 11); t = {('a.zip', 10): 'nes', ('b.zip', 10): 'nes'}
    f = games.scan(T, table=t); assert [r for r, _ in f['nes']] == ['roms/a.zip'] and [r for r, _ in f['arcade']] == ['roms/b.zip'], f; assert len(games.known()) > 5000; print('ok   known games are not opened; same name with another size is')
print('games ALL OK')
