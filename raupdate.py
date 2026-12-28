"""RetroArch updates: what is on a kiwilaser card (versions.lock.txt), what is newest on the internet, and the way back to the versions before. Standard library only."""
import concurrent.futures as cf, os, re, sys, urllib.request
sys.dont_write_bytecode = True
import cards, cores
LOCK = cores.RA + '/versions.lock.txt'; PREV = cores.RA + '/previous'; REPO = 'https://github.com/libretro/RetroArch.git'
RULES = 'https://raw.githubusercontent.com/libretro/libretro-super/master/rules.d/core-rules.sh'; HASH = re.compile(rb'[0-9a-f]{40}')
class UpdateError(cards.CardError): pass
def num(v): return tuple(int(x) for x in v.lstrip('v').split('.'))
def read(file):
    """'v1.22.2 <commit>' is RetroArch, 'snes9x <commit>' a core -> {name: line}"""
    out = {}
    if os.path.isfile(file):
        for l in open(file, encoding='utf-8'):
            w = l.split()
            if len(w) >= 2: out['retroarch' if re.fullmatch(r'v\d+(\.\d+)+', w[0]) else w[0]] = l.strip()
    return out
def write(file, d):
    t = file + '.kwnew'
    with open(t, 'w', encoding='utf-8', newline='\n') as f: f.writelines(l + '\n' for _, l in sorted(d.items())); f.flush(); os.fsync(f.fileno())
    cards.replace(t, file)
def get(url, most=1 << 23, first=False):
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'git/2.40'}), timeout=30) as r: return r.read(4096 if first else most)
def refs(repo, first=False): return get(repo.rstrip('/') + '/info/refs?service=git-upload-pack', first=first)
def newest_ra(): 
    v = {x.decode() for x in re.findall(rb'refs/tags/(v\d+\.\d+(?:\.\d+)?)\n', refs(REPO))}
    if not v: raise UpdateError('The newest RetroArch version could not be found.')
    return max(v, key=num)
def newest_cores(ids):
    """{core: newest commit}; a core whose address does not answer is left out"""
    if not ids: return {}
    t = get(RULES).decode('utf-8', 'replace'); url, br = (dict(re.findall(rf'^\s*libretro_(\w+)_{k}="([^"]+)"', t, re.M)) for k in ('git_url', 'git_branch'))
    def one(i):
        try:
            if i in br: m = re.search(rb'([0-9a-f]{40}) refs/heads/' + re.escape(br[i].encode()) + rb'\n', refs(url[i])); return i, m and m[1].decode()
            m = re.search(rb'([0-9a-f]{40}) HEAD', refs(url[i], True)); return i, m and m[1].decode()
        except (OSError, KeyError): return i, None
    with cf.ThreadPoolExecutor(8) as x: return {i: h for i, h in x.map(one, ids) if h}
def newer(card, ids=None, ra=newest_ra, co=newest_cores):
    """-> (RetroArch on the card, newest RetroArch, [cores with a newer version]); ids: only look at these"""
    have = read(os.path.join(card, LOCK)); there = [i for i in cores.ready(card) if i in have and (ids is None or i in ids)]; now = have.get('retroarch', 'v0').split()[0]
    try: new, h = ra(), co(there)
    except OSError as e: raise UpdateError(f'The newest versions could not be looked up. Is the internet connected? ({e})') from e
    if there and not h: raise UpdateError('The newest versions of the emulators could not be looked up.')
    return now, new, sorted(i for i in there if i in h and have[i].split()[1] != h[i])
def is_newer(now, new): return num(new) > num(now)
def put(files, lock, card, step=None):
    """files: [(place on the card, new file here)]. The replaced files move to previous/, so that one update can be undone."""
    import shutil
    p = os.path.join(card, PREV); shutil.rmtree(p, ignore_errors=True); os.makedirs(p); L = os.path.join(card, LOCK); have = read(L); old = {}
    for r, f in files:      # all new files are on the card and checked before the first old one moves
        cards.write(f, os.path.join(card, r) + '.kwnew', step=step)
    for r, _ in files:
        q = os.path.join(card, r); n = os.path.basename(r); i = n.removesuffix('_libretro.so')
        if os.path.exists(q): cards.replace(q, os.path.join(p, n))
        cards.replace(q + '.kwnew', q)
        if i in have: old[i] = have[i]
        if i in lock: have[i] = lock[i]
    write(os.path.join(p, 'versions.lock.txt'), old); write(L, have); cards.flush(card)
def can_go_back(card): return os.path.isfile(os.path.join(card, PREV, 'versions.lock.txt'))
def go_back(card, say=print):
    """swaps the last update with the versions before it (doing it twice brings the update back)"""
    if not can_go_back(card): raise UpdateError('There is no earlier RetroArch on this card to go back to.')
    p = os.path.join(card, PREV); L = os.path.join(card, LOCK); have, old = read(L), read(os.path.join(p, 'versions.lock.txt')); back = {}; n = 0
    for f in sorted(os.listdir(p)):
        if f == 'versions.lock.txt' or f.endswith('.kwnew'): continue
        q = os.path.join(card, cores.RA if f == 'retroarch' else cores.DIR, f); i = f.removesuffix('_libretro.so'); t = q + '.kwnew'
        if os.path.exists(q): cards.replace(q, t)
        cards.replace(os.path.join(p, f), q); os.path.exists(t) and cards.replace(t, os.path.join(p, f)); n += 1
        if i in have: back[i] = have[i]
        if i in old: have[i] = old[i]
    write(L, have); write(os.path.join(p, 'versions.lock.txt'), back); cards.flush(card); say(f'{n} program{"s are" if n != 1 else " is"} back at the versions before the last update. RetroArch is now {have.get("retroarch", "?").split()[0]}.'); return n
