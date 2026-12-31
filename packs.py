"""Recomps and ports come as packs (CATALOG.md): finds what the user's files can make, builds it on this PC and puts it on the card.
The installer knows no game by name. It reads the packs it came with and, when it can, the online catalogue, which is only believed when it is
signed with the key that matches catalog.pub: a pack runs programs on the user's PC and on the box. A higher version replaces a built-in pack."""
import hashlib, http.client, importlib.util, json, os, re, shutil, subprocess, sys, tarfile, urllib.parse, urllib.request, zipfile
sys.dont_write_bytecode = True
import cards, games
H = os.path.dirname(os.path.abspath(__file__))
URL = 'https://raw.githubusercontent.com/Kiwi-Laser/catalog/main/index.json'
VERSION = 20270101      # of the installer itself: the catalogue can say that a newer one is out
CACHE = os.environ.get('KIWILASER_CACHE') or (os.path.join(os.environ['LOCALAPPDATA'], 'Kiwilaser') if os.name == 'nt' else os.path.join(os.path.expanduser('~'), '.cache', 'kiwilaser'))
RECORD = 'kiwilaser/packs.json'      # on the card: which game was made by which version of which pack
SUBS = [(b'Pandory DX', b'Kiwilaser'), (b'roms_pandory', b'roms_kiwilaser'), (b'/pandory/', b'/kiwilaser/'), (b'Pandory', b'Kiwilaser'), (b'pandory/', b'kiwilaser/')]
ID = re.compile(r'[a-z0-9][a-z0-9_.-]{0,39}')
class BuildError(Exception): pass
G = {}          # game id -> its entry (with 'pack'); filled by find()
P, T = {}, {}   # packs and tools by id
notes = []      # what the last find() has to tell the user
ONLINE = {}     # the catalogue as last read and checked (updates.py takes its "packages")
WHERE = ['']    # its address

# ---- the lists
def signed(data, sig, pub):
    """RSA PKCS#1 v1.5 with SHA-256 (openssl dgst -sha256 -sign)"""
    n = int(pub, 16); k = (n.bit_length() + 7) // 8
    if len(sig) != k or int.from_bytes(sig, 'big') >= n: return False
    t = bytes.fromhex('3031300d060960864801650304020105000420') + hashlib.sha256(data).digest()
    return pow(int.from_bytes(sig, 'big'), 65537, n).to_bytes(k, 'big') == b'\x00\x01' + b'\xff' * (k - 3 - len(t)) + b'\x00' + t
def get(url, limit):
    with urllib.request.urlopen(url, timeout=10) as r: b = r.read(limit + 1)
    if len(b) > limit: raise ValueError('too large')
    return b
def right_place(f, tops):
    """a path below one of these top folders and nowhere else"""
    p = f.split('/'); return len(p) > 1 and p[0] in tops and not any(x in ('', '.', '..') or '\\' in x or ':' in x for x in p)
def located(i, url=None): return i | {'from': urllib.parse.urljoin(url or WHERE[0], i['url'])}
def entries(doc, key, base):
    """the good entries of an index; one of a newer kind is left out, not an error"""
    out = {}
    for i in doc.get(key, []):
        try:
            assert ID.fullmatch(i['id']) and re.fullmatch('[0-9a-f]{64}', i['sha256']) and isinstance(i['size'], int)
            if key == 'packs': assert i['type'] in ('builder', 'port') and isinstance(i['version'], int) and i['title'] and all(ID.fullmatch(t) for t in i.get('tools', []))
            if '://' in base:
                u = urllib.parse.urljoin(base, i['url']); assert urllib.parse.urlparse(u).scheme == urllib.parse.urlparse(base).scheme
            else: u = os.path.join(base, *i['url'].split('/'))
            out[i['id']] = i | {'from': u}
        except (AssertionError, KeyError, TypeError, AttributeError): pass
    return out
def read_index(say=None, url=None, pub=None):
    """(the online catalogue, its address) when it can be read and is signed by us, else None. Changes nothing here: the window also asks from the side."""
    url = os.environ.get('KIWILASER_CATALOG', URL) if url is None else url
    if not url: return None
    try:
        data = get(url, 1 << 20); sig = get(url.removesuffix('.json') + '.sig', 4096)
        if not signed(data, sig, pub or open(os.path.join(os.environ.get('KIWILASER_HOME') or H, 'catalog.pub')).read().strip()): say and say('The online list is not signed by kiwilaser: it is ignored.'); return None
        d = json.loads(data); return (d, url) if isinstance(d, dict) else None
    except (OSError, ValueError, http.client.HTTPException): say and say('The online list could not be read: using what came with the installer.'); return None
def scan(home, say=None, url=None, pub=None):
    """fills P and T: the built-in packs of home/index.json, then what the online catalogue adds or replaces"""
    P.clear(); T.clear(); ONLINE.clear(); p = os.path.join(home, 'index.json')
    if os.path.isfile(p):
        with open(p, encoding='utf-8') as f: d = json.load(f)
        T.update(entries(d, 'tools', home)); P.update(entries(d, 'packs', home))
    got = read_index(say, url, pub)
    if not got: return
    d, url = got
    ONLINE.update(d); WHERE[0] = url
    for i, e in entries(d, 'tools', url).items(): T.setdefault(i, e)      # a tool never changes under its name
    for i, e in entries(d, 'packs', url).items():
        if i not in P or e['version'] > P[i]['version']: P[i] = e
    v = d.get('installer') or {}
    if say and isinstance(v.get('version'), int) and v['version'] > max(VERSION, int(os.environ.get('KIWILASER_HOME_VERSION') or 0)): say(f"A newer installer is out: {v.get('url', 'see github.com/Kiwi-Laser')}")
def right(path, sha):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while b := f.read(1 << 20): h.update(b)
    return h.hexdigest() == sha
def fetch(e, say=print):
    """the file of a pack or tool; a downloaded one is checked against its SHA-256 and downloaded once"""
    name = e.get('title', e['id'])
    if '://' not in e['from']:
        if not os.path.isfile(e['from']): raise BuildError(f'The installer is not complete: {e["from"]} is missing.')
        return e['from']      # came with the installer
    d = os.path.join(CACHE, 'packs'); os.makedirs(d, exist_ok=True); q = os.path.join(d, f"{e['id']}-{e['sha256'][:16]}" + ('.zip' if e.get('type') == 'port' or 'kind' in e else '.tar.gz'))
    if os.path.isfile(q) and right(q, e['sha256']): return q
    say(f'Getting {name} ({e["size"] // 10**6 + 1} MB) ...')
    try:
        with urllib.request.urlopen(e['from'], timeout=60) as r, open(q + '.part', 'wb') as f:
            n = 0; tell = getattr(say, 'detail', None)      # the window: progress, and its Stop button works meanwhile
            while b := r.read(1 << 18): f.write(b); n += len(b); tell and tell(f'{n // 10**6} of {e["size"] // 10**6 + 1} MB')
    except (OSError, http.client.HTTPException) as x: raise BuildError(f'{name} could not be downloaded. Is the internet connected? ({x or type(x).__name__})') from x
    if not right(q + '.part', e['sha256']): os.remove(q + '.part'); raise BuildError(f'The download of {name} is damaged. Please try again.')
    try: cards.replace(q + '.part', q)
    except OSError as x: raise BuildError(f'{name} could not be saved on this PC ({x}).') from x
    for o in os.listdir(d):      # older downloads of the same thing
        if re.fullmatch(re.escape(e['id']) + r'-[0-9a-f]{16}\.(zip|tar\.gz)', o) and o != os.path.basename(q):
            try: os.remove(os.path.join(d, o))
            except OSError: pass
    return q
def finder(e, say):
    """the pack's own find(folders) -> (games, notes): only its find/ folder is unpacked for that"""
    d = os.path.join(CACHE, 'find', f"{e['id']}-{e['sha256'][:16]}"); m = os.path.join(d, 'find', 'find.py')
    if not os.path.isfile(os.path.join(d, 'ok')):
        q = fetch(e, say); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
        with tarfile.open(q) as t:
            for i in t:
                p = i.name.removeprefix('./').split('/')
                if i.isreg() and p[0] == 'find' and not any(x in ('', '.', '..') or '\\' in x or ':' in x for x in p):
                    o = os.path.join(d, *p); os.makedirs(os.path.dirname(o), exist_ok=True)
                    with open(o, 'wb') as f: shutil.copyfileobj(t.extractfile(i), f)
        open(os.path.join(d, 'ok'), 'w').close()
    s = importlib.util.spec_from_file_location('find_' + re.sub(r'\W', '_', e['id']), m); x = importlib.util.module_from_spec(s); s.loader.exec_module(x); return x.find
def on_card(card):
    try:
        with open(os.path.join(card, RECORD), encoding='utf-8') as f: d = json.load(f)
        return {k: v for k, v in d.items() if isinstance(v, dict)}
    except (OSError, ValueError, AttributeError): return {}
def outdated(card):
    """how many recomps on the card have a newer pack (they are built again from the user's files)"""
    return sum(v.get('pack') in P and since(P[v['pack']]) > v.get('version', 0) for v in on_card(card).values())
def seen(folders, said=()):
    """what lies in folders in which no game was found: there must always be something to go by, whatever the pack's own search says"""
    out, zips, packed, deep, nested = [], 0, [], False, []
    for f in folders:
        if not os.path.isdir(f): out.append(f'{f} cannot be opened (any more).'); continue
        for d, dirs, names in os.walk(f, onerror=lambda x: out.append(f'{x.filename} could not be opened.')):
            if os.path.relpath(d, f).count(os.sep) >= 3: deep = deep or bool(dirs); dirs[:] = []
            for n in names:
                if not n.lower().endswith('.zip') or n.lower() in games.PACKS: continue
                zips += 1
                if zips > 500 or any(n in s for s in said): continue      # (thousands of zips on a slow card)
                try:
                    with zipfile.ZipFile(os.path.join(d, n)) as z:
                        if any(x.lower().endswith(('.zip', '.7z', '.rar', '.chd')) for x in z.namelist()): nested.append(n)
                except (OSError, zipfile.BadZipFile): out.append(f'{n} could not be read (a damaged download?).')
            packed += [n for n in names if n.lower().endswith(('.7z', '.rar')) and not any(n in s for s in said)]
    out.append(f'{zips} zip file{"s were" if zips != 1 else " was"} looked at.' if zips else 'There are no zip files in it.')
    if nested: out.append(f"{', '.join(nested[:3])}{f' and {len(nested) - 3} more' if nested[3:] else ''} {'have' if nested[1:] else 'has'} packed files inside: unpack {'them' if nested[1:] else 'it'} first.")
    if packed: out.append(f"{', '.join(packed[:3])}{f' and {len(packed) - 3} more' if packed[3:] else ''} cannot be looked into: unpack {'them' if packed[1:] else 'it'} first.")
    if deep: out.append('Folders deeper inside were not searched: choose the folder the games are in.')
    return out[:8]
def since(e):
    """games built by this version of the pack or a later one are the same: a pack can get a better search without every game being built again"""
    return min(e['version'], e.get('games', e['version']))
def builders(card):
    """[(recomp pack, how many of its games on the card have a newer version)]"""
    have = on_card(card).values(); return sorted(((e, sum(v.get('pack') == k and since(e) > v.get('version', 0) for v in have)) for k, e in P.items() if e['type'] == 'builder'), key=lambda x: x[0]['title'].lower())
def status(card):
    """{game id: 'update' | 'on the card'} for the games of the last find()"""
    have = on_card(card); return {i: 'update' if since(P[g['pack']]) > have[i].get('version', 0) else 'on the card' for i, g in G.items() if i in have}

# ---- finding, building, copying
def find(home, folders, say=None, only=None):
    """([(id, title)] of what can be made or added, [notes], {id: the files it is made from}); only: the packs to look with"""
    scan(home, say); G.clear(); notes.clear(); files = {}
    if not any(e['type'] == 'builder' and (only is None or k in only) for k, e in P.items()): notes.append(f'The programs that build recomps are missing from this installer ({os.path.join(home, "index.json")}). Please unpack the whole download again.')
    for k, e in P.items():
        if only is not None and k not in only: continue
        if e['type'] == 'port': G[k] = {'title': e['title'], 'pack': k, 'room': 3 * e['size']}; files[k] = []; continue
        try:
            found, n = finder(e, say or print)(folders)
            for g in found:
                assert ID.fullmatch(g['id']) and ID.fullmatch(g['script']) and '..' not in g['result']
                G[g['id']] = g | {'pack': k}; files[g['id']] = g['files']
            notes.extend(n)
        except Exception as x: notes.append(f"{e['title']}: could not be looked at ({x})")      # one broken pack must not hide the others
    return sorted(((i, g['title']) for i, g in G.items()), key=lambda x: x[1].lower()), list(notes), files
def gather(files, ids, folder):
    """a folder with links to (Windows: copies of) just the files these games need: the builders then read those and nothing else"""
    shutil.rmtree(folder, ignore_errors=True); os.makedirs(folder)
    for n, z in enumerate(sorted({z for i in ids for z in files.get(i, [])})): (shutil.copyfile if cards.WIN else os.symlink)(os.path.abspath(z), os.path.join(folder, f'{n:04}-{os.path.basename(z)}'))
    return folder
def rename_texts(out, titles):
    """kiwilaser's folder names and the game's title in what a builder made (published for Pandory's names)"""
    scripts = os.path.join(out, 'roms_kiwilaser', 'scripts')
    for d, _, fs in os.walk(out):
        for f in fs:
            p = os.path.join(d, f)
            if os.path.getsize(p) > 1 << 20: continue
            with open(p, 'rb') as h: b = h.read()
            if b'\0' in b: continue
            c = b
            for x, y in SUBS: c = c.replace(x, y)
            if d == scripts and f[:-3] in titles and b'#ES-NAME:' not in c:
                l = c.split(b'\n', 1); c = l[0] + b'\n#ES-NAME: ' + titles[f[:-3]].encode() + b'\n' + l[1]     # the title in the menu's list
            if c != b: m = os.stat(p).st_mode; open(p, 'wb').write(c); os.chmod(p, m)
def extract_port(path, out):
    """a ready port: only pandory/ and roms_pandory/ go to the card (the Ports list shows both names); a single folder around them is dropped"""
    n = 0
    with zipfile.ZipFile(path) as z:
        for i in z.infolist():
            p = i.filename.split('/')
            if p[0] not in ('pandory', 'roms_pandory'): p = p[1:]
            if i.is_dir() or not right_place('/'.join(p), ('pandory', 'roms_pandory')): continue
            q = os.path.join(out, *p); os.makedirs(os.path.dirname(q), exist_ok=True)
            with z.open(i) as a, open(q, 'wb') as b: shutil.copyfileobj(a, b, 1 << 20)
            n += 1
    if not n: raise BuildError(f'{os.path.basename(path)} has no pandory/ or roms_pandory/ folder')
def merge(src, dst):
    for d, _, fs in os.walk(src):
        o = os.path.join(dst, os.path.relpath(d, src)); os.makedirs(o, exist_ok=True)
        for f in fs: os.replace(os.path.join(d, f), os.path.join(o, f))
TOOLS = ('gcc', 'g++', 'make', 'cmake', 'ninja', 'pkg-config', 'python3', 'unzip')
GET = (('pacman', 'sudo pacman -S --needed base-devel cmake ninja python sdl2-compat zlib unzip ccache'), ('apt-get', 'sudo apt install build-essential cmake ninja-build pkg-config python3 libsdl2-dev zlib1g-dev unzip ccache'),
       ('dnf', 'sudo dnf install gcc-c++ make cmake ninja-build pkgconf python3 SDL2-devel zlib-devel unzip ccache'), ('zypper', 'sudo zypper install gcc-c++ make cmake ninja pkg-config python3 SDL2-devel zlib-devel unzip ccache'))
def check_tools():
    """the programs the builders need on your own Linux (on Windows the installer's small Linux has them)"""
    miss = [t for t in TOOLS if not shutil.which(t)]
    if 'pkg-config' not in miss: miss += [n for l, n in (('sdl2', 'the SDL2 development files'), ('zlib', 'the zlib development files')) if subprocess.run(['pkg-config', '--exists', l]).returncode]
    if miss: raise BuildError('To build recomps these are needed and not installed: ' + ', '.join(miss) + ''.join(f'\nInstall them with:  {c}' for p, c in GET if shutil.which(p)))
def build(home, roms, ids, out, run=subprocess.run, say=print):
    """builds into out/, each pack on its own; returns the ids that were really made"""
    if not cards.WIN and any(P[G[i]['pack']]['type'] == 'builder' for i in ids): check_tools()
    if cards.WIN and run is subprocess.run: import wsl; run = wsl.runner(say)
    for d in ('pandory', 'roms_pandory', 'kiwilaser', 'roms_kiwilaser', 'logs', 'p'): shutil.rmtree(os.path.join(out, d), ignore_errors=True)
    os.makedirs(out, exist_ok=True); done = []
    for k in sorted({G[i]['pack'] for i in ids}):
        e = P[k]; mine = [i for i in ids if G[i]['pack'] == k]; o = os.path.join(out, 'p', k); os.makedirs(o)
        try:
            if e['type'] == 'port': extract_port(fetch(e, say), o); merge(o, out); done += mine; continue
            missing = [t for t in e.get('tools', []) if t not in T]
            if missing: raise BuildError(f"{e['title']} needs a newer installer ({missing[0]}).")
            run(['bash', os.path.join(H, 'pack-build.sh'), fetch(e, say), o, roms, ','.join(mine)] + [f"{t}={fetch(T[t], say)}" for t in e.get('tools', [])], env=os.environ | {'PANDORY_WRAPPED': '1'})
            for a, b in (('pandory', 'kiwilaser'), ('roms_pandory', 'roms_kiwilaser')):
                if os.path.isdir(os.path.join(o, a)): os.rename(os.path.join(o, a), os.path.join(o, b))
            rename_texts(o, {G[i]['script']: G[i]['title'] for i in mine})
            made = [i for i in mine if os.path.isfile(os.path.join(o, 'kiwilaser', *G[i]['result'].split('/'))) and os.path.isfile(os.path.join(o, 'roms_kiwilaser', 'scripts', G[i]['script'] + '.sh'))]
            if os.path.isdir(os.path.join(o, 'logs')): merge(os.path.join(o, 'logs'), os.path.join(out, 'logs'))
            for d in ('kiwilaser', 'roms_kiwilaser'):
                if made and os.path.isdir(os.path.join(o, d)): merge(os.path.join(o, d), os.path.join(out, d))
            done += made
        except (BuildError, OSError, zipfile.BadZipFile, tarfile.TarError) as x: say(str(x))
    return [i for i in ids if i in done]
def titles(ids): return [(i, G[i]['title']) for i in ids if i in G]
def room(files, ids): return sum(G[i]['room'] for i in ids if i in G)
def files(out):
    l = []
    for top in ('kiwilaser', 'roms_kiwilaser', 'pandory', 'roms_pandory'):
        for d, _, fs in os.walk(os.path.join(out, top)):
            for f in sorted(fs): p = os.path.join(d, f); l.append((os.path.relpath(p, out).replace(os.sep, '/'), os.path.getsize(p)))
    return sorted(l)
def put(out, card, step=None, ids=()):
    """A game built again replaces the one on the card; saves and settings of the game stay."""
    l = files(out)
    for r, _ in l: q = os.path.join(card, r); cards.write(os.path.join(out, r), q + games.TMP, step=step); cards.replace(q + games.TMP, q)
    have = on_card(card) | {i: {'pack': G[i]['pack'], 'version': P[G[i]['pack']]['version']} for i in ids}
    p = os.path.join(card, RECORD); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', newline='\n') as f: json.dump(have, f, indent=1)
    return len(l)
def choose(text, have):
    """'all', '' or '1 3-5' -> ids"""
    t = text.replace(',', ' ').split()
    if t in (['all'], ['a']): return [i for i, _ in have]
    n = []
    for x in t:
        a, _, b = x.partition('-')
        if not a.isdigit() or (b and not b.isdigit()) or '-' in x and not b or not 1 <= int(a) <= int(b or a) <= len(have): raise ValueError(x)
        n += range(int(a), int(b or a) + 1)
    return [have[i - 1][0] for i in sorted(set(n))]
