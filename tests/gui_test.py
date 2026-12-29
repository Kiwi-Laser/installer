"""Clicks through the window with pretend cards (folders).   gui_test.py WORKFOLDER [picture folder]    (Linux, or Windows Python under Wine)
WORKFOLDER holds orig/ (an original card with some games), base/ (a small base card), changes/"""
import os, pathlib, shutil, subprocess, sys, time
T = os.path.abspath(sys.argv[1]); SHOT = sys.argv[2] if len(sys.argv) > 2 else None; H = os.environ.get('KIWILASER_APP') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, H); sys.dont_write_bytecode = True
os.environ['LOCALAPPDATA'] = T + '/cache'; os.environ['KIWILASER_CATALOG'] = ''
import cards, erase, games, packs, install as I, gui
I.CACHE = T + '/cache/Kiwilaser'; os.makedirs(I.CACHE, exist_ok=True)
def wipe(d):      # the firmware files are read-only on purpose; Windows does not delete such files
    for b, ds, fs in os.walk(d): [os.chmod(os.path.join(b, x), 0o777) for x in ds + fs]
    shutil.rmtree(d, ignore_errors=not os.path.exists(d))
o, n, k = (os.path.join(T, x) for x in ('orig', 'new', 'stick')); [wipe(x) for x in (n, k)]; [os.mkdir(x) for x in (n, k)]; open(k + '/old.txt', 'w').write('x')
card = lambda m, **x: {'dev': m, 'disk': m, 'mount': m, 'fs': 'vfat', 'fsver': 'FAT32', 'label': os.path.basename(m).upper(), 'size': 32 * 10**9, 'model': 'Test card', 'removable': True} | x
L = [card(o), card(n), card(k)]; D = [{'path': k, 'name': 'Disk 9', 'number': 9, 'size': 32 * 10**9, 'model': 'SanDisk Ultra', 'serial': '1', 'mounts': [k], 'parts': [k], 'text': 'STICK FAT32'}]
cards.listing = lambda: L; erase.disks = lambda j=None: D; erased = []
def fat32(d, orig, **x): erased.append(d['name']); os.remove(k + '/old.txt'); return k
erase.fat32 = fat32; said = []; gui.messagebox.showerror = lambda t, m, **x: said.append(m); gui.messagebox.askyesno = lambda t, m, **x: said.append(m) or True
asked = []; gui.messagebox.askokcancel = lambda t, m, **x: asked.append(m) or True      # the explanation before Windows asks for something
# a kit with one made-up recomp
import hashlib, io, json, tarfile, zipfile; KIT = T + '/kit'; shutil.rmtree(KIT, ignore_errors=True); os.makedirs(KIT + '/files')
FIND = '''import os
def find(folders):
    have = {f for d in folders for f in os.listdir(d)}
    if {'a.rom', 'b.rom'} <= have: return [{'id': 'rec', 'title': 'Rec Game', 'files': [], 'room': 1000, 'script': 'rec', 'result': 'rec/prog'}], []
    return [], ['Rec Game: b.rom is missing.'] * ('a.rom' in have)
'''
with tarfile.open(KIT + '/files/rec-1.tar.gz', 'w:gz') as t:
    for f, s in (('find/find.py', FIND), ('build.sh', '#!/bin/bash\nmkdir -p "$2/pandory/rec" "$2/roms_pandory/scripts"; echo made > "$2/pandory/rec/prog"; echo "#!/bin/sh" > "$2/roms_pandory/scripts/rec.sh"\n')): i = tarfile.TarInfo(f); i.size = len(s); t.addfile(i, io.BytesIO(s.encode()))
b = open(KIT + '/files/rec-1.tar.gz', 'rb').read(); json.dump({'tools': [], 'packs': [{'id': 'rec', 'type': 'builder', 'version': 20260101, 'title': 'Rec', 'needs': 'a.rom + b.rom', 'tools': [], 'url': 'files/rec-1.tar.gz', 'sha256': hashlib.sha256(b).hexdigest(), 'size': len(b)}]}, open(KIT + '/index.json', 'w'))
a = gui.App(T + '/base', KIT, T + '/ra-kit', pathlib.Path(T + '/changes').as_uri(), T + '/crt')
def until(f, what, s=40):
    e = time.time() + s
    while not f():
        a.update(); time.sleep(0.01)
        assert time.time() < e, ('too slow: ' + what, a.at, said)
def cut(w):      # texts that do not fit into the window: a message nobody can read is no message
    for c in w.winfo_children():
        if c.winfo_ismapped() and c.winfo_class() in ('TLabel', 'TButton', 'TCheckbutton', 'TRadiobutton') and (c.winfo_height() < c.winfo_reqheight() or c.winfo_rooty() + c.winfo_height() > a.winfo_rooty() + a.winfo_height()): yield str(c.cget('text'))[:60]
        yield from cut(c)
def shot(name):
    for _ in range(30): a.update(); time.sleep(0.02)
    assert not list(cut(a)), (name, 'cut off', list(cut(a)))
    if SHOT: subprocess.run(['import', '-window', str(a.winfo_id()), f'{SHOT}/{name}.png'], check=False)
def walk(target, crt=False):
    a.begin('new'); until(lambda: a.seen and a.src.get_children() and len(a.dst.get_children()) == 2, 'cards'); s = {a.pick[str(a.dst), i][1]: i for i in a.dst.get_children()}
    assert a.pick[str(a.src), a.src.selection()[0]] == ('card', o); a.dst.selection_set(s[target]); said.clear(); a.forward(); assert a.at == 'cards' and 'patched by Pandory' in said.pop(); a.was.set('no'); shot('1-cards-' + os.path.basename(target)); a.forward(); until(lambda: a.at == 'crt', 'crt'); said.clear(); a.forward(); assert a.at == 'crt' and 'Yes or No' in said.pop(); a.screen.set('yes' if crt else 'no'); a.crt_text(); shot('1b-crt-' + a.screen.get()); a.forward(); until(lambda: a.at == 'games', 'games'); shot('2-games')
# a catalogue with one port (its signature is tested in updates_test.py) and one part inside the installer
packs.signed = lambda *x: True; W = T + '/web'; os.makedirs(W + '/files', exist_ok=True); open(W + '/index.sig', 'w').write('x'); sh = lambda b: hashlib.sha256(b).hexdigest(); old = {}
def catalogue(v):
    n = f'files/toy-{v}.zip'; b = f'toy {v}'.encode(); old[sh(b)] = v
    with zipfile.ZipFile(f'{W}/{n}', 'w') as z: z.writestr('toy/pandory/toy/toy', b); z.writestr('toy/roms_pandory/scripts/toy.sh', '#!/bin/sh\n')
    z = open(f'{W}/{n}', 'rb').read(); json.dump({'packages': [{'id': 'toy', 'kind': 'port', 'title': 'Toy', 'needs': 'toy.rom', 'version': v, 'main': 'pandory/toy/toy', 'main_sha': sh(b), 'known': old, 'room': 99, 'url': n, 'sha256': sh(z), 'size': len(z)}]}, open(W + '/index.json', 'w'))
catalogue(2026010101); os.environ['KIWILASER_CATALOG'] = pathlib.Path(W, 'index.json').as_uri(); os.environ['KIWILASER_PARTS'] = T + '/parts.json'; M = open(T + '/base/kiwilaser/mame/mame', 'rb').read()
json.dump({'mame': {'normal': {'version': 2026010101, 'main_sha': sh(M), 'known': {sh(M): 2026010101}, 'settings': {}}}}, open(T + '/parts.json', 'w'))
print('start'); shot('0-start')
# 1. a stick with something on it: must be erased, only after its name was typed
walk('Disk 9'); assert set(a.glist.on) == {'arcade', 'nes'}, a.glist.on; a.glist.flip('nes'); f = [r for r, _ in a.picked()]; assert f == ['roms/dino.zip', 'movies/dino.avi'], f
a.films.set(False); assert [r for r, _ in a.picked()] == ['roms/dino.zip']; a.films.set(True); a.forward(); until(lambda: a.at == 'cores', 'cores'); shot('3-cores'); assert a.which.get() == 'all'
x = next(iter(a.clist.on)); a.clist.every(False); assert a.which.get() == 'own'; a.forward(); assert said and 'at least one' in said.pop(); a.clist.flip('snes9x2002'); a.forward(); until(lambda: a.at == 'check' and not a.busy, 'check: no ports, no recomps in the first install'); shot('5-check-erase')
assert a.next.instate(['disabled']); a.typed.set('Disk 8'); assert a.next.instate(['disabled']); a.typed.set('disk 9'); assert a.next.instate(['!disabled']); assert not erased and os.listdir(k) == ['old.txt']; print('ok   nothing erased before the name is typed')
a.forward(); shot('6-work'); until(lambda: not a.busy, 'write', 900); shot('7-done'); t = a.head.cget('text'); assert t == 'The kiwilaser card is ready.' and erased == ['Disk 9'], (t, a.text.get('1.0', 'end'))
got = sorted(f for f in os.listdir(k + '/roms')); assert got == ['dino.zip', 'had.zip', 'hadc.zip', 'rade.zip'], got; assert os.path.isfile(k + '/movies/dino.avi') and not os.path.exists(k + '/roms_fc/contra.nes')
c = os.listdir(k + '/kiwilaser/retroarch/userdata/retroarch/cores'); assert 'snes9x2002_libretro.so' in c and len([x for x in c if x.endswith('.so')]) == 1, c; assert not cards.WIN or cards.fat_attr(k + '/roms/had.zip') & 1; print('ok   written after erasing, with the chosen games and emulator')
assert not os.path.exists(k + '/pandory') and json.load(open(k + '/kiwilaser/packages.json')).keys() == {'mame'} and '"Store"' in a.text.get('1.0', 'end'); print('ok   the first install has no ports, and says where they are')
# the store: a port is added, later a newer one is out
def update_page(): a.show('start'); a.begin('store'); until(lambda: a.seen and a.dst.selection(), 'card to update'); a.forward(); until(lambda: a.at == 'store' and not a.busy, 'store')
D_ = list(D); D.clear(); update_page(); assert a.ulist.on == {'toy': False, 'build:rec': False, 'mame': False}, a.ulist.on; a.ulist.flip('toy'); assert 'needs toy.rom' in a.usum.cget('text') and a.next.cget('text') == 'Copy to the card'; shot('g0-store'); a.forward(); until(lambda: a.at == 'work' and not a.busy, 'adding a port'); assert open(k + '/pandory/toy/toy').read() == 'toy 2026010101' and 'toy.rom' in a.text.get('1.0', 'end'); print('ok   port added from the store'); update_page(); assert not any(a.ulist.on.values()) and 'up to date' in a.body.winfo_children()[1].cget('text'); said.clear(); a.forward(); assert 'Nothing is marked' in said.pop(); catalogue(2026010201); update_page(); assert a.ulist.on == {'toy': True, 'build:rec': False, 'mame': False}, a.ulist.on; shot('g-update'); a.forward(); until(lambda: a.at == 'work' and not a.busy, 'updating')
assert a.head.cget('text') == 'The card is up to date.' and open(k + '/pandory/toy/toy').read() == 'toy 2026010201', a.text.get('1.0', 'end'); shot('h-updated'); print('ok   update found, marked and copied')
update_page(); a.ulist.flip('toy'); said.clear(); a.undo_packages(); until(lambda: a.at == 'work' and not a.busy, 'going back'); assert open(k + '/pandory/toy/toy').read() == 'toy 2026010101' and a.head.cget('text') == 'The earlier versions are back.'; print('ok   the version before is back')
# recomps: marked in the store, then the folder with the games is asked for; the reason is said when nothing in it can be used
import tkinter; dirs = [T + '/games/none', T + '/games/half', T + '/games/all']; [os.makedirs(x, exist_ok=True) for x in dirs]; open(dirs[1] + '/a.rom', 'w').close(); open(dirs[2] + '/a.rom', 'w').close(); open(dirs[2] + '/b.rom', 'w').close(); pick = []; gui.filedialog.askdirectory = lambda **x: pick.pop(0)
update_page(); a.ulist.every(False); a.ulist.flip('build:rec'); assert a.next.cget('text') == 'Next' and 'folder' in a.usum.cget('text'); a.forward(); assert a.at == 'recomps' and not a.busy and 'Add the folder' in a.rsum.cget('text') and 'Rec: a.rom + b.rom' in a.body.winfo_children()[1].cget('text'); shot('l-recomps'); said.clear(); a.forward(); assert a.at == 'recomps' and 'Add the folder' in said.pop()
def add(d): pick.append(d); a.more(); assert all(b.instate(['disabled']) for b in a.rbuttons); until(lambda: not a.busy, 'search'); assert all(b.instate(['!disabled']) for b in a.rbuttons); return a.rsum.cget('text')
t = add(dirs[0]); assert 'No game that can be built was found in ' + os.path.normpath(dirs[0]) in t and 'b.rom' not in t and 'There are no zip files in it.' in t, t; said.clear(); a.forward(); assert a.at == 'recomps' and said; t = add(dirs[1]); assert 'No game' in t and 'b.rom is missing' in t, t; many = packs.seen; packs.seen = lambda f, s=(): [f'A longer reason, line {i}: a name of a zip file, what is missing in it and what to do about it, longer than one line of this window.' for i in range(4)]; add(dirs[1]); shot('m2-long'); packs.seen = many; add(dirs[1]); shot('m-reason'); t = add(dirs[2]); assert t == '1 found. Mark the ones you want.' and a.rlist.on == {'rec': False}, (t, a.rlist.on); a.rlist.flip('rec'); t = add(dirs[0]); assert 'No more game' in t and a.rlist.on == {'rec': True}, (t, a.rlist.on); shot('n-found'); print('ok   recomps: folder asked for, and what is missing is said')
a.backward(); assert a.at == 'store' and a.ulist.on['build:rec']; a.forward(); assert a.at == 'recomps' and a.rlist.on == {'rec': True}; du = shutil.disk_usage; shutil.disk_usage = lambda p: du(p)._replace(free=500); said.clear(); a.forward(); assert a.at == 'recomps' and 'too full' in said.pop(); shutil.disk_usage = du; print('ok   a full card is said before the building')
if not cards.WIN: a.forward(); until(lambda: a.at == 'work' and not a.busy, 'building'); assert a.head.cget('text') == 'The card is up to date.' and open(k + '/kiwilaser/rec/prog').read() == 'made\n' and os.path.isfile(k + '/roms_kiwilaser/scripts/rec.sh'), a.text.get('1.0', 'end'); update_page(); shot('o-store-after'); print('ok   recomp built and on the card')
D.extend(D_)
# a card that runs Pandory: listed only for updates, asks first, writes only in pandory/ and roms_pandory/
pc = os.path.join(T, 'pcard'); wipe(pc); [os.makedirs(os.path.join(pc, x)) for x in ('roms', 'pandory/toy', 'roms_pandory/scripts')]; open(pc + '/pandory/toy/toy', 'w').write('toy 2026010101'); open(pc + '/roms/had.zip', 'w').write('fw'); L.append(card(pc)); D_ = list(D); D.clear()
a.show('start'); a.begin('games'); until(lambda: a.seen, 'cards'); assert not any(pc in str(v) for v in a.pick.values() if v[0] == 'card' and a.dst.get_children() and v == a.pick.get((str(a.dst), a.dst.get_children()[0]))), a.pick
a.show('start'); a.begin('store'); until(lambda: a.seen and len(a.dst.get_children()) == 2, 'both cards'); r = {a.pick[str(a.dst), i][1]: i for i in a.dst.get_children()}; assert a.dst.item(r[pc])['values'][-1] == 'Pandory card'; a.dst.selection_set(r[pc]); shot('i-pandory-card'); ask = gui.messagebox.askyesno
gui.messagebox.askyesno = lambda t, m, **x: said.append(m) and False; said.clear(); a.forward(); assert a.at == 'cards' and 'runs Pandory' in said.pop(); gui.messagebox.askyesno = ask; a.forward(); until(lambda: a.at == 'store' and not a.busy, 'pandory store'); assert a.ulist.on == {'toy': True}, a.ulist.on; shot('j-pandory-update'); a.forward(); until(lambda: a.at == 'work' and not a.busy, 'updating')
assert a.head.cget('text') == 'The card is up to date.' and open(pc + '/pandory/toy/toy').read() == 'toy 2026010201' and sorted(os.listdir(pc)) == ['pandory', 'roms', 'roms_pandory'] and os.path.isfile(pc + '/pandory/kiwilaser-installer/packages.json'), a.text.get('1.0', 'end'); print('ok   Pandory card: asked first, updated, nothing new at the top')
# offline: it says that it could not look
u = os.environ['KIWILASER_CATALOG']; os.environ['KIWILASER_CATALOG'] = pathlib.Path(W, 'nothing.json').as_uri(); a.show('start'); a.begin('store'); until(lambda: a.seen and len(a.dst.get_children()) == 2, 'cards'); a.dst.selection_set(next(i for i in a.dst.get_children() if a.pick[str(a.dst), i][1] == k)); a.forward(); until(lambda: a.at == 'store' and not a.busy, 'offline page'); w = a.body.winfo_children()[1].cget('text'); assert 'could not be read' in w and 'up to date' not in w, w; os.environ['KIWILASER_CATALOG'] = u; print('ok   offline is said, not "up to date"')
# the button for a newer installer can be seen and pressed
a.newer = ('app', 'Test', {}); a.show('start'); shot('k-newer'); b = a.next; assert b.winfo_ismapped() and b.winfo_rooty() + b.winfo_height() <= a.winfo_rooty() + a.winfo_height() and 'Update' in b.cget('text') and 'newer version' in a.note.cget('text'); hit = []; a.renew = lambda: hit.append(1); a.show('start'); a.next.invoke(); assert hit; del a.renew; a.newer = None; a.show('start'); assert not a.next.winfo_ismapped(); print('ok   "Update this installer" can be seen and pressed')
L.pop(); D.extend(D_)
# 2. repair and adding games on that card
open(k + '/roms/hadc.zip.x', 'w').close(); os.remove(k + '/roms/hadc.zip.x'); cards.fat_attr(k + '/roms/hadc.zip', 0); os.chmod(k + '/roms/hadc.zip', 0o644); open(k + '/roms/hadc.zip', 'wb').write(b'stock')
D.clear(); a.show('start'); a.begin('repair'); until(lambda: a.seen and a.dst.selection(), 'repair card'); shot('8-repair'); a.forward(); until(lambda: a.at == 'work' and not a.busy, 'repair'); assert a.head.cget('text') == 'The card is repaired.' and os.path.getsize(k + '/roms/hadc.zip') > 10**6; print('ok   repair')
a.show('start'); a.begin('games'); until(lambda: a.seen and a.dst.selection() and a.src.selection(), 'add games'); a.forward(); until(lambda: a.at == 'games', 'games'); a.forward(); until(lambda: a.at == 'work' and not a.busy, 'adding'); assert os.path.isfile(k + '/roms_fc/contra.nes'), a.text.get('1.0', 'end'); print('ok   games added')
# 2b. RetroArch update and the way back
import cores, raupdate; news = [('v1.22.2', 'v9.9.0', ['snes9x2002'])]; real = raupdate.newer; raupdate.newer = lambda c, ids=None: news[0]; rb = cores.build; arm = b'\x7fELF\x01' + b'\0' * 13 + b'\x28\0'
def build(kit, ids, work, ra=True, run=None):
    w = os.path.join(work, 'out'); os.makedirs(w, exist_ok=True); open(w + '/retroarch', 'wb').write(arm + b'NEW'); open(w + '/c.so', 'wb').write(arm + b'NEW CORE'); open(w + '/versions.lock', 'w').write('v9.9.0 ' + 'f' * 40 + '\nsnes9x2002 ' + 'f' * 40 + '\n'); return [(cores.RA + '/retroarch', w + '/retroarch')] * ra + [(f'{cores.DIR}/{i}_libretro.so', w + '/c.so') for i in ids]
cores.build = build; q = f'{k}/{cores.DIR}/snes9x2002_libretro.so'; old = open(q, 'rb').read(); a.show('start'); a.begin('update'); until(lambda: a.seen and a.dst.selection(), 'update card'); a.forward(); until(lambda: a.at == 'update', 'update page'); shot('c-update'); assert a.ulist.chosen() == ['retroarch']
if cards.WIN:      # "no" to the explanation: nothing starts
    gui.messagebox.askokcancel = lambda t, m, **x: asked.append(m) and False; a.ulist.every(True); a.forward(); until(lambda: asked and not a.busy, 'explanation'); assert a.at == 'update' and 'WSL' in asked[-1] and 'Click Yes' in asked[-1]; gui.messagebox.askokcancel = lambda t, m, **x: True; print('ok   WSL explained before Windows asks; Cancel starts nothing')
a.ulist.every(True); a.forward(); until(lambda: a.at == 'work' and not a.busy, 'update'); shot('d-updated'); assert a.head.cget('text') == 'RetroArch is updated.' and open(q, 'rb').read().endswith(b'NEW CORE') and raupdate.read(f'{k}/{raupdate.LOCK}')['retroarch'].startswith('v9.9.0'), a.text.get('1.0', 'end')
news[0] = ('v9.9.0', 'v9.9.0', []); a.show('start'); a.begin('update'); until(lambda: a.seen and a.dst.selection(), 'update card'); a.forward(); until(lambda: a.at == 'update', 'update page'); shot('e-uptodate'); said.clear(); a.forward(); assert 'Nothing is marked' in said[0]; a.undo(); until(lambda: a.at == 'work' and not a.busy, 'back'); assert a.head.cget('text') == 'The earlier versions are back.' and open(q, 'rb').read() == old and raupdate.read(f'{k}/{raupdate.LOCK}')['retroarch'].startswith('v1.22.2'), a.text.get('1.0', 'end'); cores.build = rb; raupdate.newer = real; print('ok   RetroArch updated, and back again')
D.append({'path': k, 'name': 'Disk 9', 'number': 9, 'size': 32 * 10**9, 'model': 'SanDisk Ultra', 'serial': '1', 'mounts': [k], 'parts': [k], 'text': 'STICK FAT32'})
# 2c. a CRT card: the CRT files in place of the normal ones, remembered on the card, and RetroArch updates stay CRT
m = lambda r: open(f'{n}/{r}', 'rb').read() if os.path.exists(f'{n}/{r}') else b''; rab, mmb = 'kiwilaser/retroarch/retroarch', 'kiwilaser/mame/mame'; assert not I.crt_card(k) and cores.MARK not in open(f'{k}/{rab}', 'rb').read()
walk(n, True); a.forward(); until(lambda: a.at == 'cores', 'cores'); a.forward(); until(lambda: a.at == 'check', 'check'); a.backward(); a.backward(); a.backward(); assert a.at == 'crt' and a.screen.get() == 'yes'; [a.forward() for _ in range(3)]; assert a.at == 'check', a.at; shot('f-check-crt'); a.forward(); until(lambda: a.at == 'work' and not a.busy, 'crt card', 900)
assert a.head.cget('text') == 'The kiwilaser card is ready.' and I.crt_card(n) and cores.MARK in m(rab) and m(mmb) == open(T + '/crt/' + mmb, 'rb').read() != open(T + '/base/' + mmb, 'rb').read() and m('roms_kiwilaser/scripts/crt_report.sh'), a.text.get('1.0', 'end')
kinds = []; cores.build = lambda kit, ids, work, ra=True, run=None, crt=False: kinds.append(crt) or []
for c in (n, k): I.add_ra('', [], c, T + '/w', lambda t: None, L)
assert kinds == [True, False]; cores.build = rb; wipe(n); os.mkdir(n); print('ok   CRT question: must be answered, CRT card written and remembered')
# 2d. a finished card is changed to CRT and back with its own button; "no change" and no answer are said
D_ = list(D); D.clear(); was = I.updates.SCREEN_PARTS; I.updates.SCREEN_PARTS = ('mame',); json.dump({'mame': {'normal': {'version': 2026010101, 'main_sha': sh(M), 'known': {sh(M): 2026010101}, 'settings': {}}, 'crt': {'version': 2026010101, 'main_sha': sh(open(T + '/crt/' + mmb, 'rb').read()), 'known': {}, 'settings': {}}}}, open(T + '/parts.json', 'w'))
def change(v): a.show('start'); a.begin('screen'); until(lambda: a.seen and a.dst.selection(), 'card'); a.forward(); until(lambda: a.at == 'crt' and not a.busy, 'screen'); a.screen.set(v); a.crt_text(); shot('p-screen-' + v)
mk = lambda: open(f'{k}/{mmb}', 'rb').read(); change('no'); assert 'ALPHA' in ' '.join(c.cget('text') for c in a.body.winfo_children() if c.winfo_class() == 'TRadiobutton'); said.clear(); a.forward(); assert a.at == 'crt' and 'already' in said.pop()
change('yes'); a.forward(); until(lambda: a.at == 'work' and not a.busy, 'to CRT'); assert 'CRT TV (alpha' in a.head.cget('text') and I.crt_card(k) and mk() == open(T + '/crt/' + mmb, 'rb').read(), a.text.get('1.0', 'end'); change('no'); a.forward(); until(lambda: a.at == 'work' and not a.busy, 'back'); assert 'normal monitor' in a.head.cget('text') and not I.crt_card(k) and mk() == M, a.text.get('1.0', 'end'); I.updates.SCREEN_PARTS = was; D.extend(D_); print('ok   a finished card changed to CRT and back')
# 3. stop in the middle: no firmware in roms/
walk(n); a.forward(); a.forward(); until(lambda: a.at == 'check', 'check'); shot('9-check'); a.forward(); until(lambda: a.busy and a.percent.cget('text') not in ('', '0%'), 'some percent'); a.halt(); until(lambda: not a.busy, 'stop'); shot('a-stopped')
assert 'not finished' in a.head.cget('text') and not os.path.exists(n + '/roms/hadc.zip'); print('ok   stopped: no firmware in roms')
# 4. too small, unknown firmware
wipe(n); os.mkdir(n); du = shutil.disk_usage; shutil.disk_usage = lambda p: du(p)._replace(free=10**7); walk(n); a.forward(); a.forward(); until(lambda: a.at == 'check', 'check'); assert a.next.instate(['disabled']); shot('b-small'); shutil.disk_usage = du; print('ok   too small: cannot be written')
q = o + '/roms/rade.zip'; b = open(q, 'rb').read(); open(q, 'ab').write(b'x'); said.clear(); a.show('start'); a.begin('new'); until(lambda: a.seen and len(a.dst.get_children()) >= 1, 'cards'); a.dst.selection_set('0'); a.was.set('no'); a.forward(); until(lambda: said and not a.busy, 'refusal'); open(q, 'wb').write(b); assert 'not known yet' in said[-1] and a.at == 'cards' and os.listdir(n) == []; print('ok   unknown firmware refused:', said[-1].split('\n')[1].strip()[:60])
a.destroy(); print('window ALL OK')
