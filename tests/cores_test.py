"""Core choice, putting newly built ones on a card, and formatting. Formatting only ever sees made-up disks here."""
import os, sys, tempfile, types
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True; sys.path.insert(0, H); import cards, cores, erase, install as I
def fails(word, f):
    try: f()
    except (cards.CardError, cores.BuildError, ValueError) as e: assert word in str(e), e; print('ok   refused:', str(e)); return
    raise AssertionError('no error: ' + word)
B = '/opt/pandorydx/ports/cfw/dist/installer-base'; al, us = cores.pick('all', B), cores.pick('usual', B); l = [(i, i) for i in al]
assert len(al) == 128 and len(us) == 14 and cores.choose('', l, us) == us and cores.choose('all', l, us) == al and cores.choose('1-2', l, us) == al[:2] and set(cores.choose('+ 1 128', l, us)) == set(us) | {al[0], al[127]}
fails('129', lambda: cores.choose('129', l, us)); fails('Unknown', lambda: cores.pick('nonsense', B)); print('ok   choices')
f = I.base_files(B); k = [x for x in f if cores.wanted(x, ['fceumm'])]; assert len(f) - len(k) == 254 and sum('_libretro.' in x and x.startswith(cores.DIR) for x in k) == 2; assert len([x for x in f if cores.wanted(x, None)]) == len(f); print('ok   only the chosen cores go on the card')
def disk(name, **k): return {'name': name, 'path': '/dev/' + name, 'size': 6 * 10**10, 'fstype': None, 'mountpoints': [None], 'rm': True, 'ro': False, 'type': 'disk', 'model': 'M', 'serial': 'S', 'tran': 'usb'} | k
def part(name, m, **k): return {'name': name, 'path': '/dev/' + name, 'size': 1, 'fstype': 'exfat', 'fsver': '1.0', 'label': 'OLD', 'mountpoints': [m], 'type': 'part'} | k
J = {'blockdevices': [disk('zz1', children=[part('zz1p1', '/run/media/u/OLD')]), disk('hard', rm=False, children=[part('hard1', '/run/media/u/BACKUP')]), disk('sys', children=[part('sys1', '/')]), disk('home', children=[part('home1', '/home')]), disk('swap', children=[part('swap1', '[SWAP]')]),
     disk('lock', children=[part('lock1', None, type='part', children=[part('luks', None, type='crypt')])]), disk('empty', size=0), disk('ro', ro=True)]}
d = erase.disks(J); assert [x['name'] for x in d] == ['zz1'], d; assert erase.usable(d[0], None) and not erase.usable(d[0], '/run/media/u/OLD') and not erase.usable(d[0], '/run/media/u/OLD/sub') and erase.usable(d[0], '/run/media/u/OLDER') and not erase.usable(d[0] | {'size': 10**8}, None); print('ok   only sticks and cards can be erased: no hard disk, system disk, or original card')
def world(bad=None, busy=False, gone=False):
    st = {'mounts': ['/run/media/u/OLD'], 'parts': ['/dev/zz1p1']}; calls = []
    def look(): return [] if gone else [d[0] | st]
    def run(a, **k):
        calls.append(a)
        if a[1] == 'unmount' and not busy: st['mounts'] = []
        if a[1] == 'mount': st['mounts'] = ['/run/media/u/KIWILASER']
        return types.SimpleNamespace(returncode=int(bad in a), stderr='not authorized' if bad in a else '', stdout='')
    return run, look, calls
r, lk, c = world(); assert erase.fat32(d[0], '/orig', r, lk, 2) == '/run/media/u/KIWILASER'; w = [a for a in c if a[0] == 'busctl']; assert len(w) == 2 and 'Format' in w[0] and 'CreatePartitionAndFormat' in w[1] and all('/org/freedesktop/UDisks2/block_devices/zz1' in a for a in w); print('ok   formatted and opened again')
for word, kw in (('in use', {'busy': True}), ('changed or taken out', {'gone': True})): r, lk, c = world(**kw); fails(word, lambda: erase.fat32(d[0], '/orig', r, lk, 1)); assert not any(a[0] == 'busctl' for a in c)
r, lk, c = world(); fails('changed', lambda: erase.fat32(d[0], '/run/media/u/OLD', r, lk, 1)); assert c == []
r, lk, c = world('Format'); fails('not authorized', lambda: erase.fat32(d[0], None, r, lk, 1)); assert len([a for a in c if a[0] == 'busctl']) == 1
with tempfile.TemporaryDirectory(dir='/opt/pandorydx/ports/cfw/build') as T:
    n = T + '/card'; os.makedirs(n + '/kiwilaser_bios'); open(n + '/kiwilaser_bios/md5.txt', 'w').close(); kit = T + '/kit/builder'; os.makedirs(kit); open(kit + '/pandorydx-build.sh', 'w').close(); os.makedirs(n + '/' + cores.DIR)
    for i in ('gambatte', 'fceumm'): open(f'{n}/{cores.DIR}/{i}_libretro.so', 'w').write('ready')
    L = [{'dev': n, 'disk': n, 'mount': n, 'fs': 'vfat', 'fsver': 'FAT32', 'label': '', 'size': 10**10, 'model': '', 'removable': True}]; arm = b'\x7fELF\x01' + b'\0' * 13 + b'\x28\0new'
    def run(a, env):
        os.makedirs(env['OUT'] + '/cores'); open(env['OUT'] + '/retroarch', 'wb').write(arm); open(env['OUT'] + '/cores/gambatte_libretro.so', 'wb').write(arm); open(env['OUT'] + '/cores/fceumm_libretro.so', 'wb').write(b'\x7fELF\x02 for a PC')
    said = []; assert I.add_ra(T + '/kit', ['gambatte', 'fceumm'], n, T + '/w', said.append, L, run=run) == {'retroarch', 'gambatte'}; assert open(f'{n}/{cores.DIR}/gambatte_libretro.so', 'rb').read() == arm and open(f'{n}/{cores.DIR}/fceumm_libretro.so').read() == 'ready' and 'fceumm' in said[-1]; print('ok   new ones replace, one that failed stays ready-made:', said[-1])
print('cores ALL OK')
