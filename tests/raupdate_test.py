"""RetroArch update: version records, the online check (made-up answers), putting files on, and the way back. No network, no real card."""
import os, sys, tempfile
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True; sys.path.insert(0, H); import cards, cores, install as I, raupdate as R
def fails(word, f):
    try: f()
    except cards.CardError as e: assert word in str(e), e; print('ok   refused:', e); return
    raise AssertionError('no error: ' + word)
A, B, C = 'a' * 40, 'b' * 40, 'c' * 40
assert R.is_newer('v1.22.2', 'v1.23') and R.is_newer('v1.9.9', 'v1.10.0') and not R.is_newer('v1.22.2', 'v1.22.2') and not R.is_newer('v1.22.10', 'v1.22.9'); print('ok   version numbers')
web = {R.REPO: b'x refs/tags/v1.9.0\n x refs/tags/v1.22.2\n x refs/tags/v1.22.2^{}\n x refs/tags/v1.23.0-rc1\n x refs/tags/v1.23.0\n', 'https://h/snes': (B + ' HEAD\0caps').encode(), 'https://h/gb/': f'{A} HEAD\0caps\n003f{C} refs/heads/libretro\n'.encode()}
def get(u, most=0, first=False):
    if u == R.RULES: return b'libretro_snes9x_git_url="https://h/snes"\nlibretro_gambatte_git_url="https://h/gb/"\n  libretro_gambatte_git_branch="libretro"\nlibretro_dead_git_url="https://h/dead"\n'
    k = u.split('info/refs')[0]; k = k if k in web else k.rstrip('/')
    if k not in web: raise OSError('404')
    return web[k]
real = R.get; R.get = get; assert R.newest_ra() == 'v1.23.0' and R.newest_cores(['snes9x', 'gambatte', 'dead', 'odd']) == {'snes9x': B, 'gambatte': C}; print('ok   newest versions, also from another branch; a dead address is left out')
with tempfile.TemporaryDirectory(dir='/opt/pandorydx/ports/cfw/build') as T:
    n = T + '/card'; ra, dr = f'{n}/{cores.RA}', f'{n}/{cores.DIR}'; os.makedirs(dr); os.makedirs(n + '/kiwilaser_bios'); open(n + '/kiwilaser_bios/md5.txt', 'w').close()
    put = lambda f, t: open(f, 'w').write(t); get_ = lambda f: open(f, 'rb').read(); arm = b'\x7fELF\x01' + b'\0' * 13 + b'\x28\0'; put(ra + '/retroarch', 'old ra'); [put(f'{dr}/{i}_libretro.so', 'old ' + i) for i in ('snes9x', 'gambatte', 'dead', 'norecord')]
    put(ra + '/versions.lock.txt', f'snes9x {A}\ngambatte {C}\ndead {A}\nv1.22.2 {A}\nlibretro-super {A}\n'); lock0 = get_(ra + '/versions.lock.txt')
    assert R.newer(n) == ('v1.22.2', 'v1.23.0', ['snes9x']) and R.newer(n, ['gambatte'])[2] == [] and R.newer(n, []) == ('v1.22.2', 'v1.23.0', []); print('ok   only what is newer')
    def off(*a, **k): raise OSError('no route')
    R.get = off; fails('internet', lambda: R.newer(n)); R.get = get; fails('no earlier', lambda: R.go_back(n))
    L = [{'dev': n, 'disk': n, 'mount': n, 'fs': 'vfat', 'fsver': 'FAT32', 'label': '', 'size': 10**10, 'model': '', 'removable': True}]; built = []
    def build(kit, ids, work, ra=True, run=None):
        built.append((ra, list(ids))); o = T + '/w/out'; os.makedirs(o + '/cores', exist_ok=True); open(o + '/retroarch', 'wb').write(arm + b'new ra'); open(o + '/cores/snes9x_libretro.so', 'wb').write(arm + b'new snes'); put(o + '/versions.lock', f'v1.23.0 {B}\nsnes9x {B}\n')
        return [(cores.RA + '/retroarch', o + '/retroarch')] * ra + [(f'{cores.DIR}/{i}_libretro.so', f'{o}/cores/{i}_libretro.so') for i in ids if i == 'snes9x']
    cores.build = build; said = []; every = lambda: {os.path.relpath(os.path.join(d, f), n): get_(os.path.join(d, f)) for d, _, fs in os.walk(n) for f in fs}; before = every()
    assert I.update_ra('kit', n, T + '/w', said.append, all_cards=L) == {'retroarch', 'snes9x'} and built == [(True, ['snes9x'])]; assert get_(ra + '/retroarch').endswith(b'new ra') and get_(dr + '/snes9x_libretro.so').endswith(b'new snes') and get_(dr + '/gambatte_libretro.so') == b'old gambatte'
    assert R.read(ra + '/versions.lock.txt')['retroarch'] == f'v1.23.0 {B}' and R.read(ra + '/versions.lock.txt')['libretro-super'] == f'libretro-super {A}' and get_(ra + '/previous/retroarch') == b'old ra'; after = every(); print('ok   updated, records too:', said[1])
    assert I.update_ra('kit', n, T + '/w', said.append, all_cards=L) == set() and len(built) == 1 and 'up to date' in said[-1] and every() == after; print('ok   a second time: nothing to do, the way back stays')
    R.go_back(n, said.append); x = every(); assert {k: v for k, v in x.items() if 'previous/' not in k} == {k: (b''.join(sorted(v.splitlines(True))) if k.endswith('lock.txt') else v) for k, v in before.items()} or R.read(ra + '/versions.lock.txt')['snes9x'] == f'snes9x {A}' and get_(ra + '/retroarch') == b'old ra' and get_(dr + '/snes9x_libretro.so') == b'old snes9x'; assert 'v1.22.2' in said[-1]; print('ok   back:', said[-1])
    R.go_back(n, said.append); assert every() == after; R.go_back(n, said.append); print('ok   back and forth gives the same files')
    w = cards.write; k = [0]
    def pulled(*a, **q):
        k[0] += 1
        if k[0] == 2: raise OSError(5, 'pulled out')
        return w(*a, **q)
    cards.write = pulled
    try: I.update_ra('kit', n, T + '/w', said.append, all_cards=L); raise AssertionError
    except OSError: pass
    cards.write = w; assert get_(ra + '/retroarch') == b'old ra' and get_(dr + '/snes9x_libretro.so') == b'old snes9x' and 'v1.22.2' in R.read(ra + '/versions.lock.txt')['retroarch']; print('ok   card pulled out while copying: the old versions still run')
    I.update_ra('kit', n, T + '/w', said.append, all_cards=L); assert not [f for f in every() if f.endswith('.kwnew')] and get_(ra + '/retroarch').endswith(b'new ra')
    assert I.add_ra('kit', ['gambatte'], n, T + '/w', said.append, L, ra=False) == set() and built[-1] == (False, ['gambatte']) and 'NOT built' in said[-1]; print('ok   ', said[-1])
print('raupdate ALL OK')
