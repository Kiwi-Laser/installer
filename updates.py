"""Packages: the finished parts of a kiwilaser card (menu, RetroArch, MAME ...) and ready ports. The same package goes on a new card and updates an old one.
What can be had comes from two places: the parts inside this installer (parts.json says which version they are) and the signed online catalogue
("packages" in its index). The card remembers what was put on it in kiwilaser/packages.json; without that, a version is recognised by its program.
A port is a zip as published (pandory/ and roms_pandory/), a part a zip with kiwilaser/ and roms_kiwilaser/. See CATALOG.md."""
import hashlib, json, os, re, shutil, sys, zipfile
sys.dont_write_bytecode = True
import cards, cores, packs, raupdate
RECORD = 'kiwilaser/packages.json'; PREV = 'kiwilaser/previous'; NEW = '.kwup'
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
TOPS = {'part': ('kiwilaser', 'roms_kiwilaser'), 'port': ('pandory', 'roms_pandory')}
class UpdateError(cards.CardError): pass
def belongs(part, f):
    """not the emulators (cores): they are chosen one by one and have their own update"""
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
    assert isinstance(i['size'], int) and isinstance(i['room'], int) and i.get('for', 'any') in ('any', 'normal', 'crt') and packs.right_place(i['main'], TOPS[i['kind']]) and str(i['from']).startswith(('https://', 'file://'))
    return i | {'known': {k: int(v) for k, v in i.get('known', {}).items()}, 'settings': {k: list(v) for k, v in i.get('settings', {}).items()}, 'needs': str(i.get('needs', ''))}
def built_in(parts, plan, crt):
    """the parts inside this installer. plan: [(place on the card, file here)]"""
    if not os.path.isfile(parts): return {}
    with open(parts, encoding='utf-8') as f: d = json.load(f)
    out = {}
    for i, (title, _, main) in PARTS.items():
        e = d.get(i, {}).get('crt' if crt else 'normal') or d.get(i, {}).get('normal'); files = [(f, q) for f, q in plan if belongs(i, f)]
        if e and any(f == main for f, _ in files): out[i] = e | {'id': i, 'kind': 'part', 'title': title, 'main': main, 'files': files, 'room': sum(os.path.getsize(q) for _, q in files), 'needs': ''}
    return out
def offers(parts, plan, crt, home=None, say=None):
    """{id: the newest package}. Online replaces built in only with a higher version."""
    out = built_in(parts, plan, crt)
    if home is not None: packs.scan(home, say)
    for i in packs.ONLINE.get('packages', []):
        try: e = good(packs.located(i))
        except (AssertionError, KeyError, TypeError, ValueError, AttributeError): continue       # of a newer kind
        if e.get('for', 'any') not in ('any', 'crt' if crt else 'normal') or (e['kind'] == 'part') != (e['id'] in PARTS): continue
        if e['id'] not in out or e['version'] > out[e['id']]['version']: out[e['id']] = e
    return out

# ---- what is on the card
def record(card):
    try:
        with open(os.path.join(card, RECORD), encoding='utf-8') as f: d = json.load(f)
        return {k: v for k, v in d.items() if isinstance(v, dict)}
    except (OSError, ValueError, AttributeError): return {}
def save(card, d):
    q = os.path.join(card, RECORD); os.makedirs(os.path.dirname(q), exist_ok=True)
    with open(q + NEW, 'w', encoding='utf-8', newline='\n') as f: json.dump(d, f, indent=1); f.flush(); os.fsync(f.fileno())
    cards.replace(q + NEW, q)
def same(a, b): return os.path.isfile(a) and os.path.getsize(a) == os.path.getsize(b) and sha(a) == sha(b)
def look(card, have):
    """{id: (state, version on the card or None)}; state: 'absent', 'update', 'current', or 'other' = a program nobody published, perhaps the user's own"""
    r = record(card); out = {}
    for i, e in have.items():
        q = os.path.join(card, e['main'])
        if not os.path.isfile(q): out[i] = ('absent', None); continue
        h = sha(q)
        if i in r and r[i].get('main') == h: v = r[i].get('version')
        elif h == e['main_sha'] and 'files' in e and all(same(os.path.join(card, *f.split('/')), p) for f, p in e['files'] if not f.endswith('firmware-version.txt')): v = e['version']
        else: v = e['known'].get(h)      # the oldest version with this program
        out[i] = ('other' if v is None else 'update' if v < e['version'] else 'current', v)
    return out
def earlier(card):
    """{id: version} that can be put back"""
    out = {}
    for i in os.listdir(os.path.join(card, PREV)) if os.path.isdir(os.path.join(card, PREV)) else ():
        try:
            with open(os.path.join(card, PREV, i, 'files.json'), encoding='utf-8') as f: out[i] = json.load(f)['version']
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
def put(e, files, card, step=None, say=print):
    """All new files are on the card and checked before the first old one moves. The old ones go to previous/, so the update can be undone."""
    r = record(card); now = look(card, {e['id']: e})[e['id']]; new, kept = [], []
    for f, q in files:
        c = os.path.join(card, *f.split('/'))
        if os.path.isfile(c):
            if same(c, q): step and step(os.path.getsize(q)); continue
            if now[0] != 'absent' and is_setting(f) and sha(c) not in e['settings'].get(f, []): kept.append(f); step and step(os.path.getsize(q)); continue
        try: cards.write(q, c + NEW, step=step); new.append(f)
        except BaseException:
            for x in new + [f]:
                try: os.remove(os.path.join(card, *x.split('/')) + NEW)
                except OSError: pass
            raise
    b = os.path.join(card, PREV, e['id']); shutil.rmtree(b, ignore_errors=True); old = [f for f in new if os.path.isfile(os.path.join(card, *f.split('/')))]
    if now[0] != 'absent' and new:
        os.makedirs(b); m = os.path.join(card, *e['main'].split('/'))
        with open(os.path.join(b, 'files.json'), 'w', encoding='utf-8', newline='\n') as f: json.dump({'version': now[1], 'main': sha(m), 'files': old, 'added': [x for x in new if x not in old], 'lock': raupdate.read(os.path.join(card, raupdate.LOCK)).get('retroarch') if e.get('lock') else None}, f, indent=1); f.flush(); os.fsync(f.fileno())
    for f in new:
        c = os.path.join(card, *f.split('/'))
        if f in old: p = os.path.join(b, *f.split('/')); os.makedirs(os.path.dirname(p), exist_ok=True); cards.replace(c, p)
        cards.replace(c + NEW, c)
    e.get('lock') and lock(card, e['lock']); r[e['id']] = {'version': e['version'], 'main': e['main_sha']}; save(card, r)
    for f in kept: say(f'  {f}: you changed this file, so yours stays.')
    return len(new)
def install(chosen, card, cache, say=print, all_cards=None, check=True, step=None):
    """chosen: packages. Everything is downloaded before the card is touched. One that fails does not stop the others -> [ids that are on the card]"""
    got, done = [], []
    for e in chosen:
        try: got.append((e, get(e, cache, say)))
        except (packs.BuildError, UpdateError, zipfile.BadZipFile) as x: say(f"NOT installed: {e['title']}: {x}")
    size = lambda l: sum(os.path.getsize(q) for _, q in l)
    if check: cards.check_target(card, None, sum((os.path.getsize(q) + 65535) // 32768 * 32768 for _, l in got for _, q in l), all_cards, empty=False)
    step = step or __import__('install').progress(sum(size(l) for _, l in got), say)
    for e, l in got:
        say(f"Copying {e['title']} {day(e['version'])} ..."); put(e, l, card, step, say); done.append(e['id']); drop(e, cache)
        if e['needs']: say(f"  To add yourself: {e['needs']}")
    if got: cards.flush(card)
    return done
def go_back(i, card, say=print):
    """swaps a package with the version before; doing it twice brings the update back"""
    b = os.path.join(card, PREV, i)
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
