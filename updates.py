"""Packages: the finished parts of a kiwilaser card (menu, RetroArch, MAME ...) and ready ports. The same package goes on a new card and updates an old one.
Cards that still run Pandory can be updated too: with the packages as published for Pandory, and only in pandory/ and roms_pandory/.
What can be had comes from two places: the parts inside this installer (parts.json says which version they are) and the signed online catalogue
("packages" in its index). The card remembers what was put on it in packages.json (root()); without that, a version is recognised by its program.
A port is a zip as published (pandory/ and roms_pandory/), a part a zip with kiwilaser/ and roms_kiwilaser/. See CATALOG.md."""
import hashlib, json, os, re, shutil, sys, zipfile
sys.dont_write_bytecode = True
import cards, cores, packs, raupdate
NEW = '.kwup'
def card_kind(card):
    """'kiwilaser': made by this installer; 'pandory': Pandory is installed on it; None: neither"""
    if os.path.isfile(os.path.join(card, 'kiwilaser_bios', 'md5.txt')): return 'kiwilaser'
    return 'pandory' if os.path.isdir(os.path.join(card, 'pandory')) and os.path.isdir(os.path.join(card, 'roms_pandory')) and not os.path.isdir(os.path.join(card, 'kiwilaser')) else None
def root(card):
    """where the record and the earlier versions are kept"""
    return 'pandory/kiwilaser-installer' if card_kind(card) == 'pandory' else 'kiwilaser'
def record_file(card): return os.path.join(card, *root(card).split('/'), 'packages.json')
def prev(card, *p): return os.path.join(card, *root(card).split('/'), 'previous', *p)
S = 'roms_kiwilaser/scripts/'
# id: (title, its files (a name ending in / = the whole folder), the program its version is recognised by)
PARTS = {
    'start': ('Kiwilaser start-up', ('kiwilaser/kiwilaser', 'kiwilaser/boot.sh', 'kiwilaser/bios.sh', 'kiwilaser/firmware-version.txt', 'kiwilaser/licenses/', 'kiwilaser/drivers/', S + 'usb_audio_default.sh'), 'kiwilaser/kiwilaser'),
    'menu': ('EmulationStation, the menu', ('kiwilaser/es/', S + 'EmulationStation.sh'), 'kiwilaser/es/es'),
    'retroarch': ('RetroArch', ('kiwilaser/retroarch/', S + 'retroarch.sh', S + 'zzzredirect.sh', S + 'zzzredirect_off.sh', S + 'crt_report.sh'), 'kiwilaser/retroarch/retroarch'),
    'mame': ('MAME 2010', ('kiwilaser/mame/', S + 'mame.sh'), 'kiwilaser/mame/mame'),
    'geolith': ('Geolith (Neo Geo)', ('kiwilaser/geolith/', S + 'geolith.sh'), 'kiwilaser/geolith/geolith'),
    'nestopia': ('Nestopia (NES)', ('kiwilaser/nestopia/', S + 'nestopia.sh'), 'kiwilaser/nestopia/nestopia'),
    'snes9x': ('Snes9x (SNES)', ('kiwilaser/snes9x/', S + 'snes9x.sh'), 'kiwilaser/snes9x/snes9x'),
    'genesis': ('Genesis Plus GX (Mega Drive)', ('kiwilaser/genesis/', S + 'genesis.sh'), 'kiwilaser/genesis/genesis_plus_gx'),
    'vice': ('VICE (C64)', ('kiwilaser/vice/', S + 'vice.sh'), 'kiwilaser/vice/x64sc'),
    'openbor': ('OpenBOR', ('kiwilaser/openbor/', S + 'ob6297.sh', S + 'ob6391.sh'), 'kiwilaser/openbor/openbor-6391/OpenBOR'),
    'mpv': ('mpv (videos and music)', ('kiwilaser/mpv/', S + 'mpv-launch.sh'), 'kiwilaser/mpv/mpv')}
LAUNCHER = tuple(f'kiwilaser/es/{d}/dxnative-boothook.patch' for d in ('patches', 'licenses'))      # cards until 2026-12-30 had the program dxnative as launcher; now it is a script and has no such file
SCREEN_PARTS = ('mame', 'retroarch')      # these two exist in a version for normal monitors and one for CRT TVs
TOPS = {'part': ('kiwilaser', 'roms_kiwilaser'), 'port': ('pandory', 'roms_pandory')}
class UpdateError(cards.CardError): pass
def belongs(part, f):
    """not the emulators (cores): they are chosen one by one and have their own update"""
    if f in LAUNCHER: return part == 'start'      # the launcher's source patch lies in the menu's folder, but belongs to the launcher
    return any(f.startswith(p) if p.endswith('/') else f == p for p in PARTS[part][1]) and f != raupdate.LOCK and not (f.startswith(cores.DIR + '/') and f.endswith('.so'))
def is_setting(f):
    """files somebody may have edited: kept when they were changed"""
    n = f.rsplit('/', 1)[-1].lower(); return n.endswith(('.ini', '.cfg', '.conf')) or n == 'config.xml'
def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while b := f.read(1 << 20): h.update(b)
    return h.hexdigest()
def day(v): t = str(v); return f'{t[:4]}-{t[4:6]}-{t[6:8]}' + (f' ({int(t[8:])})' if int(t[8:] or 1) > 1 else '')

# ---- what can be had
def good(i):
    """an entry of the catalogue that this installer understands"""
    assert packs.ID.fullmatch(i['id']) and i['kind'] in TOPS and isinstance(i['version'], int) and i['title'] and re.fullmatch('[0-9a-f]{64}', i['sha256']) and re.fullmatch('[0-9a-f]{64}', i['main_sha'])
    assert isinstance(i['size'], int) and isinstance(i['room'], int) and i.get('for', 'any') in ('any', 'normal', 'crt', 'pandory') and packs.right_place(i['main'], TOPS[i['kind']]) and str(i['from']).startswith(('https://', 'file://'))
    return i | {'known': {k: int(v) for k, v in i.get('known', {}).items()}, 'settings': {k: list(v) for k, v in i.get('settings', {}).items()}, 'needs': str(i.get('needs', '')), 'section': str(i.get('section') or 'Ports'), 'once': [f for f in i.get('once', []) if isinstance(f, str)], 'drop': [f for f in i.get('drop', []) if isinstance(f, str) and packs.right_place(f, TOPS[i['kind']])]}
def built_in(parts, plan, crt):
    """the parts inside this installer. plan: [(place on the card, file here)]"""
    if not os.path.isfile(parts): return {}
    with open(parts, encoding='utf-8') as f: d = json.load(f)
    out = {}
    for i, (title, _, main) in PARTS.items():
        e = d.get(i, {}).get('crt' if crt else 'normal') or d.get(i, {}).get('normal'); files = [(f, q) for f, q in plan if belongs(i, f)]
        if e and any(f == main for f, _ in files): out[i] = e | {'id': i, 'kind': 'part', 'title': title, 'main': main, 'files': files, 'room': sum(os.path.getsize(q) for _, q in files), 'needs': ''}
    return out
def offers(parts, plan, crt, home=None, say=None, kind='kiwilaser'):
    """{id: the newest package} for this kind of card. Online replaces built in only with a higher version."""
    out = built_in(parts, plan, crt) if kind == 'kiwilaser' else {}
    if home is not None: packs.scan(home, say)
    for i in packs.ONLINE.get('packages', []):
        try: e = good(packs.located(i))
        except (AssertionError, KeyError, TypeError, ValueError, AttributeError): continue       # of a newer kind
        if e.get('for', 'any') not in (('any', 'crt' if crt else 'normal') if kind == 'kiwilaser' else ('any', 'pandory')) or (e['kind'] == 'part') != (e['id'] in PARTS): continue
        if e['kind'] == 'part' and kind != 'kiwilaser': continue
        if e['id'] not in out or e['version'] > out[e['id']]['version']: out[e['id']] = e
    return out

# ---- what is on the card
def record(card):
    try:
        with open(record_file(card), encoding='utf-8') as f: d = json.load(f)
        return {k: v for k, v in d.items() if isinstance(v, dict)}
    except (OSError, ValueError, AttributeError): return {}
def save(card, d):
    q = record_file(card); os.makedirs(os.path.dirname(q), exist_ok=True)
    with open(q + NEW, 'w', encoding='utf-8', newline='\n') as f: json.dump(d, f, indent=1); f.flush(); os.fsync(f.fileno())
    cards.replace(q + NEW, q)
def same(a, b): return os.path.isfile(a) and os.path.getsize(a) == os.path.getsize(b) and sha(a) == sha(b)
def look(card, have):
    """{id: (state, version on the card or None)}; state: 'absent', 'update', 'current', 'switch' = the card has the one this can take the place of (normal
    monitor or CRT), or 'other' = a program nobody published, perhaps the user's own"""
    r = record(card); out = {}
    for i, e in have.items():
        q = os.path.join(card, e['main'])
        if not os.path.isfile(q): out[i] = ('absent', None); continue
        h = sha(q)
        if i in r and r[i].get('main') == h: v = r[i].get('version')
        elif h == e['main_sha'] and 'files' in e and all(same(os.path.join(card, *f.split('/')), p) for f, p in e['files'] if not f.endswith('firmware-version.txt')): v = e['version']
        else: v = e['known'].get(h)      # the oldest version with this program
        x = have.get(e.get('instead')) if v is None else None; x = x and (x['version'] if h == x['main_sha'] else x['known'].get(h))
        out[i] = ('switch', x) if x else ('other' if v is None else 'update' if v < e['version'] else 'current', v)
    return out
def earlier(card):
    """{id: version} that can be put back"""
    out = {}
    for i in os.listdir(prev(card)) if os.path.isdir(prev(card)) else ():
        try:
            with open(prev(card, i, 'files.json'), encoding='utf-8') as f: out[i] = json.load(f)['version']
        except (OSError, ValueError, KeyError): pass
    return out

# ---- getting, putting on the card, going back
def get(e, cache, say=print):
    """[(place on the card, file here)] of a package"""
    if 'files' in e: return e['files']
    z = packs.fetch(e, say); d = os.path.join(cache, 'packages', f"{e['id']}-{e['sha256'][:16]}"); out = []
    shutil.rmtree(d, ignore_errors=True)
    with zipfile.ZipFile(z) as a:
        for i in a.infolist():
            p = i.filename.split('/'); p = p if p[0] in TOPS[e['kind']] else p[1:]; f = '/'.join(p)
            if i.is_dir() or not packs.right_place(f, TOPS[e['kind']]): continue
            q = os.path.join(d, *p); os.makedirs(os.path.dirname(q), exist_ok=True)
            with a.open(i) as x, open(q, 'wb') as y: shutil.copyfileobj(x, y, 1 << 20)
            out.append((f, q))
    if e['main'] not in dict(out): raise UpdateError(f"The package of {e['title']} is not complete.")
    return sorted(out)
def drop(e, cache): 'files' in e or shutil.rmtree(os.path.join(cache, 'packages', f"{e['id']}-{e['sha256'][:16]}"), ignore_errors=True)
def lock(card, line):
    """RetroArch's line in the list of versions; returns the line before"""
    q = os.path.join(card, raupdate.LOCK); d = raupdate.read(q); old = d.get('retroarch')
    if line: raupdate.write(q, d | {'retroarch': line})
    return old
def compare(e, files, card):
    """what putting this package on the card means: (its state there, [files that are new or different], [settings files the user changed: they stay])"""
    now = look(card, {e['id']: e})[e['id']]; new, kept = [], []; d = os.path.join(card, *cores.DIR.split('/')); mine = {n[:-len('_libretro.so')] for n in (os.listdir(d) if os.path.isdir(d) else ()) if n.endswith('_libretro.so')}
    for f, q in files:
        if now[0] != 'absent' and not cores.wanted(f, mine): continue      # belongs to an emulator the user did not choose
        c = os.path.join(card, *f.split('/'))
        if os.path.isfile(c):
            if f in e.get('once', []) or same(c, q): continue
            if now[0] != 'absent' and is_setting(f) and sha(c) not in e['settings'].get(f, []): kept.append(f); continue
        new.append(f)
    return now, new, kept
def put(e, files, card, step=None, say=print, plan=None):
    """All new files are on the card and checked before the first old one moves. The old ones go to previous/, so the update can be undone."""
    r = record(card); now, new, kept = plan or compare(e, files, card); src = dict(files); done = []
    new = [f for f in new if f not in e.get('once', []) or not os.path.isfile(os.path.join(card, *f.split('/')))]      # another package may have brought it by now
    for f in new:
        try: cards.write(src[f], os.path.join(card, *f.split('/')) + NEW, step=step); done.append(f)
        except BaseException:
            for x in done + [f]:
                try: os.remove(os.path.join(card, *x.split('/')) + NEW)
                except OSError: pass
            raise
    gone = [f for f in e.get('drop', []) if f not in src and os.path.isfile(os.path.join(card, *f.split('/')))] if now[0] != 'absent' else []      # files only the other kind has
    b = prev(card, e['id']); shutil.rmtree(b, ignore_errors=True); old = [f for f in new if os.path.isfile(os.path.join(card, *f.split('/')))]
    if now[0] != 'absent' and new + gone:
        os.makedirs(b); m = os.path.join(card, *e['main'].split('/'))
        with open(os.path.join(b, 'files.json'), 'w', encoding='utf-8', newline='\n') as f: json.dump({'version': now[1], 'main': sha(m), 'files': old + gone, 'added': [x for x in new if x not in old], 'lock': raupdate.read(os.path.join(card, raupdate.LOCK)).get('retroarch') if e.get('lock') else None}, f, indent=1); f.flush(); os.fsync(f.fileno())
    for f in new:
        c = os.path.join(card, *f.split('/'))
        if f in old: p = os.path.join(b, *f.split('/')); os.makedirs(os.path.dirname(p), exist_ok=True); cards.replace(c, p)
        cards.replace(c + NEW, c)
    for f in gone: p = os.path.join(b, *f.split('/')); os.makedirs(os.path.dirname(p), exist_ok=True); cards.replace(os.path.join(card, *f.split('/')), p)
    e.get('lock') and lock(card, e['lock']); r[e['id']] = {'version': e['version'], 'main': e['main_sha']}; save(card, r)
    for f in kept: say(f'  {f}: you changed this file, so yours stays.')
    return len(new)
def install(chosen, card, cache, say=print, all_cards=None, check=True, step=None):
    """chosen: packages. Everything is downloaded before the card is touched. One that fails does not stop the others -> [ids that are on the card]"""
    got, done = [], []
    for e in chosen:
        try: got.append((e, get(e, cache, say)))
        except (packs.BuildError, UpdateError, OSError, zipfile.BadZipFile) as x: say(f"NOT installed: {e['title']}: {x}")      # (nothing was written to the card yet)
    say('Comparing with the card ...'); plans = {e['id']: compare(e, l, card) for e, l in got}; size = lambda e, l: sum(os.path.getsize(q) for f, q in l if f in plans[e['id']][1])
    if check: cards.check_target(card, None, sum((os.path.getsize(q) + 65535) // 32768 * 32768 for e, l in got for f, q in l if f in plans[e['id']][1]), all_cards, empty=False)
    step = step or __import__('install').progress(sum(size(e, l) for e, l in got), say)
    for e, l in got:
        say(f"Copying {e['title']} {day(e['version'])} ..."); put(e, l, card, step, say, plans[e['id']]); done.append(e['id']); drop(e, cache)
        if e['needs']: say(f"  To add yourself: {e['needs']}")
    if got: cards.flush(card)
    return done
def go_back(i, card, say=print):
    """swaps a package with the version before; doing it twice brings the update back"""
    b = prev(card, i)
    try:
        with open(os.path.join(b, 'files.json'), encoding='utf-8') as f: m = json.load(f)
    except (OSError, ValueError): raise UpdateError('There is no earlier version of that on this card.') from None
    r = record(card); files, added = [], []; at = lambda root, f: os.path.join(root, *f.split('/'))
    for f in m['files']:
        c, p = at(card, f), at(b, f)
        if not os.path.isfile(p): continue
        if os.path.isfile(c): cards.replace(c, p + NEW); cards.replace(p, c); cards.replace(p + NEW, p); files.append(f)
        else: os.makedirs(os.path.dirname(c), exist_ok=True); cards.replace(p, c); added.append(f)
    for f in m['added']:
        c, p = at(card, f), at(b, f)
        if os.path.isfile(c): os.makedirs(os.path.dirname(p), exist_ok=True); cards.replace(c, p); files.append(f)
    now = r.get(i, {}); line = lock(card, m['lock']) if m.get('lock') else None
    with open(os.path.join(b, 'files.json'), 'w', encoding='utf-8', newline='\n') as f: json.dump({'version': now.get('version'), 'main': now.get('main'), 'files': files, 'added': added, 'lock': line}, f, indent=1)
    r[i] = {'version': m['version'], 'main': m['main']}; save(card, r); cards.flush(card); say(f"{PARTS[i][0] if i in PARTS else i}: back at {day(m['version']) if m['version'] else 'the version before'}.")
