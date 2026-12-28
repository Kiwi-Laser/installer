"""RetroArch and its cores: which of the ready-made ones go on the card, and building the newest ones on this PC."""
import os, re, shutil, subprocess, sys
sys.dont_write_bytecode = True
import cards, games, packs
RA = 'kiwilaser/retroarch'; DIR = RA + '/userdata/retroarch/cores'
FIRST = ('mame2003', 'fbalpha2012', 'snes9x2002')     # the menu's first choice for the box's own arcade and SNES games
TOOLS = ('git', 'make', 'gcc', 'g++', 'cmake', 'zip', 'unzip', 'python3', 'perl')
class BuildError(Exception): pass
def known(file=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cores.txt')):
    """[(group, id, title, usual)] in the order of the file"""
    out = []; group = ''
    for l in open(file, encoding='utf-8'):
        l = l.strip()
        if l.startswith('## '): group = l[3:]
        elif l and not l.startswith('#'):
            i, t, u = [x.strip() for x in l.split('|')]; out.append((group, i, t, u == 'y' or i in FIRST))
    return out
def ready(base): return {f[:-len('_libretro.so')]: os.path.getsize(os.path.join(base, DIR, f)) for f in os.listdir(os.path.join(base, DIR)) if f.endswith('_libretro.so')}
def pick(text, base):
    """'all', 'usual', 'none' or 'snes9x,fceumm' -> ids"""
    have = ready(base); l = [i for _, i, _, _ in known() if i in have]
    if text == 'all': return l
    if text == 'none': return []
    if text == 'usual': return [i for _, i, _, u in known() if u and i in have]
    w = {x.strip() for x in text.split(',') if x.strip()}; bad = sorted(w - set(l))
    if bad: raise cards.CardError('Unknown emulators: ' + ', '.join(bad))
    return [i for i in l if i in w]
def choose(text, l, usual):
    """'' -> the usual ones, '1 3-5' or 'all' -> those, '+ 7' -> the usual ones and those"""
    t = text.strip()
    if not t: return list(usual)
    w = set(packs.choose(t.lstrip('+'), l)) | (set(usual) if t.startswith('+') else set()); return [i for i, _ in l if i in w]
def wanted(rel, ids):
    """is this file of the base card needed with these cores? Everything that is not a core is."""
    if ids is None or os.path.dirname(rel) != DIR: return True
    m = re.fullmatch(r'(.+)_libretro\.(so|info)', os.path.basename(rel)); return not m or m[1] in ids
def missing_tools(): return [t for t in TOOLS if not shutil.which(t)]
MARK = b'Kiwilaser CRT patch'      # only the CRT version of RetroArch has this text inside; the card's scripts look for it too
def is_crt(p):
    with open(p, 'rb') as f: return MARK in f.read()
def build(kit, ids, work, run=subprocess.run, ra=True, crt=False):
    """builds the newest RetroArch (crt: its CRT version) and these cores; -> [(file on the card, file here)]. What fails is simply not in the list."""
    s = os.path.join(kit, 'builder', 'pandorydx-build.sh')
    if not os.path.isfile(os.path.join(kit, 'kit.tar.gz') if cards.WIN else s): raise BuildError(f'The RetroArch builder is missing: {kit}')
    if cards.WIN and run is subprocess.run: import wsl; run = wsl.runner()
    if not cards.WIN and missing_tools(): raise BuildError('These programs are needed to build RetroArch and are not installed: ' + ', '.join(missing_tools()))
    w, o = os.path.join(work, 'work'), os.path.join(work, 'out'); shutil.rmtree(o, ignore_errors=True); shutil.rmtree(w, ignore_errors=True); os.makedirs(w); os.makedirs(o)
    a = ['--cores', ' '.join(ids)] + ([] if ra else ['--cores-only']) if ids else ['--ra-only']
    if crt and ra: a.append('--crt')
    run(['bash', s, '--no-package'] + a, env=os.environ | {'WORK': w, 'OUT': o, 'PANDORYDX_ROOT': os.path.join(kit, 'sdk')})
    l = [(f'{RA}/retroarch', os.path.join(o, 'retroarch'))] * ra + [(f'{DIR}/{i}_libretro.so', os.path.join(o, 'cores', i + '_libretro.so')) for i in ids]
    shutil.rmtree(w, ignore_errors=True); return [(r, p) for r, p in l if os.path.isfile(p) and arm(p) and (not r.endswith('/retroarch') or is_crt(p) == crt)]      # never the wrong kind for the card's screen
def arm(p):
    with open(p, 'rb') as f: b = f.read(20)
    return b[:5] == b'\x7fELF\x01' and b[18:20] == b'\x28\0'
def put(l, card, step=None):
    for r, p in l: q = os.path.join(card, r); cards.write(p, q + games.TMP, step=step); cards.replace(q + games.TMP, q)
