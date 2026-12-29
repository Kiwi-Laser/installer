"""Copying the user's games as they are: the menu itself sorts roms/ into its lists. The original is only read."""
import concurrent.futures, os, re, struct, sys
sys.dont_write_bytecode = True
import cards, firmware
PACKS = {n.lower() for n in firmware.NAMES}; TMP = '.kwnew'; MAX = 2 ** 32 - 1
GROUPS = [('arcade', 'Arcade'), ('nes', 'NES / Famicom'), ('snes', 'Super Nintendo'), ('megadrive', 'Mega Drive / Master System'), ('consoles', 'Other consoles'), ('playstation', 'PlayStation')]
VIDEOS = 'videos'   # previews, movies/<game>.avi: always copied with their games
NOVIDEOS = 'novideos'
FOLDERS = {'mame2010': 'arcade', 'roms_fba2012': 'arcade', 'roms_mame2003': 'arcade', 'roms_fc': 'nes', 'roms_sfc': 'snes', 'roms_md': 'megadrive', 'romsp': 'playstation', 'roms_playstation': 'playstation'}
# the same rules as the menu (ES FileData.cpp, zipGameEntry + classifyZip); tests/sort_test.sh compares the two
EXT = {**dict.fromkeys(('nes', 'fds', 'unf', 'unif'), 'nes'), **dict.fromkeys(('sfc', 'smc', 'swc', 'fig'), 'snes'), **dict.fromkeys(('md', 'gen', 'smd', 'sms', 'gg', '32x'), 'megadrive'), **dict.fromkeys(('gb', 'gbc', 'gba', 'pce', 'a26', 'vb'), 'consoles')}
ROM = set(EXT) - {'unif'} | {'bin'}; SKIP = {'txt', 'nfo', 'diz', 'doc', 'htm', 'html', 'jpg', 'png', 'url', 'pdf'}
PREFIX = {'fc': 'nes', 'nes': 'nes', 'sfc': 'snes', 'snes': 'snes', 'md': 'megadrive', 'gen': 'megadrive', 'sms': 'megadrive', 'gg': 'megadrive', 'gb': 'consoles', 'gbc': 'consoles', 'gba': 'consoles', 'pce': 'consoles'}
def entry(path):
    first = b''
    with open(path, 'rb') as f:
        for _ in range(32):
            h = f.read(30)
            if len(h) != 30 or h[:4] != b'PK\3\4': break
            flags, = struct.unpack_from('<H', h, 6); csize, = struct.unpack_from('<I', h, 18); n, x = struct.unpack_from('<HH', h, 26)
            if not 0 < n < 400: break
            name = f.read(n)
            if len(name) != n: break
            if name[-1:] != b'/':
                e = name.rsplit(b'.', 1)[1].lower().decode('latin-1') if b'.' in name else ''
                if e in ROM: return name
                if e not in SKIP and not first: first = name
            if flags & 8: break
            f.seek(x + csize, 1)
    return first
def kind(path):
    n = entry(path).decode('latin-1'); i = n.rfind('.'); e = n[i + 1:].lower() if i >= 0 and len(n) - i <= 6 else ''
    k = EXT.get(e) or ('consoles' if ' ' in n or '(' in n else 'arcade')
    if k in ('arcade', 'consoles'): k = PREFIX.get(os.path.basename(path).lower().split('_', 1)[0], k) if '_' in os.path.splitext(os.path.basename(path))[0] else k
    return k
def stem(r): return os.path.splitext(os.path.basename(r))[0].lower()
def known(file=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'known-games.txt')):
    """{(zip name, size): system}: games sorted before, so that their zips need not be opened (minutes on a slow disk)"""
    out = {}; g = None
    if os.path.isfile(file):
        for l in open(file, encoding='utf-8'):
            l = l.rstrip('\n')
            if l.startswith('['): g = l[1:-1]
            elif l and not l.startswith('#'): n, _, f = l.partition(' '); out[f, int(n)] = g
    return out
def scan(original, say=None, table=None):
    """{system: [(relative path, size)]}, previews under 'videos'; the firmware files in roms/ are never in it."""
    out = {g: [] for g, _ in GROUPS}; out[VIDEOS] = []; mixed = []; at = {}
    for top in sorted(os.listdir(original)):
        t = top.lower(); g = VIDEOS if t == 'movies' else FOLDERS.get(t)
        if not (g or t == 'roms') or not os.path.isdir(os.path.join(original, top)): continue
        for d, ds, fs in os.walk(os.path.join(original, top)):
            ds.sort()
            for f in sorted(fs):
                p = os.path.join(d, f); r = os.path.relpath(p, original).replace(os.sep, '/'); main = t == 'roms' and os.path.dirname(r).lower() == 'roms'
                if (main and f.lower() in PACKS) or f.endswith(TMP) or os.path.islink(p): continue
                if main and f.lower().endswith('.zip'): st = os.stat(p); mixed.append((r, st.st_size)); at[r] = st.st_ino
                else: out[g or 'arcade'].append((r, os.path.getsize(p)))   # samples, settings and extra files in roms/ belong to arcade games
    def look(x):
        try: return kind(os.path.join(original, x[0]))
        except OSError: return 'arcade'      # copying it will say what is wrong
    table = known() if table is None else table; new = []
    for x in mixed:
        g = table.get((os.path.basename(x[0]), x[1]))
        if g: out[g].append(x)
        else: new.append(x)
    mixed = new; mixed.sort(key=lambda x: at[x[0]])     # in the order they are on the disk: much faster on a hard drive
    bar = getattr(say, 'bar', None)
    if mixed and say: say(f'Sorting {len(mixed)} games by system' + (' (some minutes on a hard disk)' if len(mixed) > 1000 else '') + ' ...')
    with concurrent.futures.ThreadPoolExecutor(4) as t:
        for n, (x, g) in enumerate(zip(mixed, t.map(look, mixed)), 1):
            out[g].append(x)
            if bar: bar(n * 100 // len(mixed))
            elif say and len(mixed) > 1000 and n * 10 // len(mixed) > (n - 1) * 10 // len(mixed): say(f'  {n * 100 // len(mixed)}%')
    return {g: sorted(l) for g, l in out.items() if l}
def left_behind(original):
    """what a card patched by Pandory has besides its games; '' for others"""
    l = [d for d in sorted(os.listdir(original)) if d.lower() in ('pandory', 'roms_pandory') and os.path.isdir(os.path.join(original, d))]
    return f"Not copied: {' and '.join(l)} (Pandory's ports with their own games, settings and saves). The Store adds the ports again; your own files for them can be copied over from the old card." if l else ''
def previews(found, systems):
    want = {stem(r) for g in systems for r, _ in found.get(g, [])}; return [x for x in found.get(VIDEOS, []) if stem(x[0]) in want]
def size(l): return sum(s for _, s in l)
def room(l): return sum((s + 65535) // 32768 * 32768 for _, s in l)
def text(l): return f'{len(l)} files, {size(l) / 1e9:.1f} GB'
def pick(found, words):
    """'all', 'none' or for example 'arcade,nes' -> one list of files, with the previews of those games ('novideos': without)"""
    w = {x.strip() for x in words.split(',') if x.strip()}; names = {g for g, _ in GROUPS}; v = NOVIDEOS not in w; w -= {NOVIDEOS}
    if w == {'none'}: return []
    if w == {'all'}: w = names
    if w - names: raise cards.CardError('Unknown kind of games: ' + ', '.join(sorted(w - names)) + '. Known: ' + ', '.join([g for g, _ in GROUPS] + [NOVIDEOS]))
    s = [g for g, _ in GROUPS if g in w]
    return [x for g in s for x in found.get(g, [])] + (previews(found, s) if v else [])
def copy(original, card, files, step=None):
    """returns (copied, already there, [(file, why it was left out)]). A file on the card is never replaced."""
    done = same = 0; out = []
    for r, s in files:
        q = os.path.join(card, r); k = lambda n: step and step(n)
        if re.search(r'[:*?"<>|\\]|[. ]$', r): out.append((r, 'FAT32 cannot store this name')); k(s); continue
        if s > MAX: out.append((r, 'larger than 4 GB, FAT32 cannot store it')); k(s); continue
        if os.path.exists(q):
            if os.path.getsize(q) == s: same += 1
            else: out.append((r, 'another file with this name is on the card already'))
            k(s); continue
        try: cards.write(os.path.join(original, r), q + TMP, step=step)
        except cards.SourceError as e:
            os.path.exists(q + TMP) and os.remove(q + TMP); out.append((r, f'could not be read from the original: {e}')); continue
        cards.replace(q + TMP, q); done += 1
    return done, same, out
def psx_bios(original, card, files, say):
    """The user's own PlayStation BIOS also goes where our RetroArch looks for it (roms_kiwilaser/bios)."""
    l = [r for r, s in files if s == 524288 and FOLDERS.get(r.split('/')[0].lower()) == 'playstation' and re.match(r'(bios|scph\d+)\.bin$', os.path.basename(r), re.I)]
    for r in [r for r in l if os.path.basename(r).lower() != 'bios.bin'] or l:
        n = os.path.basename(r).lower(); q = os.path.join(card, 'roms_kiwilaser', 'bios', 'scph1001.bin' if n == 'bios.bin' else n)
        if os.path.exists(q): continue
        try: cards.write(os.path.join(original, r), q + TMP)
        except cards.SourceError: continue      # copy() has reported it
        cards.replace(q + TMP, q); say('PlayStation BIOS: ' + os.path.basename(q))
