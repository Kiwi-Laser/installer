"""The installer updates itself: its programs (about 100 KB) come from the signed catalogue ("app" in its index), the large rest stays where it was unpacked.
A new version is unpacked in this PC's own folder and started from there with KIWILASER_HOME = the folder of the unpacked installer. A version that
never got its window open is not used again, so a bad one cannot lock anybody out."""
import json, os, shutil, subprocess, sys, zipfile
sys.dont_write_bytecode = True
import packs
def home(): return os.environ.get('KIWILASER_HOME') or os.path.dirname(os.path.abspath(__file__))
def home_version(): return int(os.environ.get('KIWILASER_HOME_VERSION') or packs.VERSION)
def folder(v=None): d = os.path.join(packs.CACHE, 'app'); return os.path.join(d, str(v)) if v else d
def has(v, mark): return os.path.isfile(os.path.join(folder(v), mark))
def mark(v, name): open(os.path.join(folder(v), name), 'w').close()
def best():
    """the newest unpacked version above our own that is complete and did not fail before"""
    l = [int(n) for n in (os.listdir(folder()) if os.path.isdir(folder()) else ()) if n.isdigit()]
    return max((v for v in l if v > packs.VERSION and has(v, 'ready') and (has(v, 'ok') or not has(v, 'tried'))), default=None)
def offer():
    """(kind, text, entry) after packs.scan(): 'app' = can update itself, 'full' = has to be downloaded again, or None"""
    d = packs.ONLINE; a, f = d.get('app') or {}, d.get('installer') or {}
    try:
        if a['version'] > packs.VERSION and a['home'] <= home_version() and packs.re.fullmatch('[0-9a-f]{64}', a['sha256']) and not has(a['version'], 'tried'): return 'app', str(a.get('news', '')), packs.located(a) | {'id': 'app', 'title': 'the new installer', 'kind': 'app'}
    except (KeyError, TypeError): pass
    if isinstance(f.get('version'), int) and f['version'] > max(packs.VERSION, home_version()): return 'full', str(f.get('url', '')), None
def get(e, say=print):
    """downloads and unpacks it; -> its version"""
    q = packs.fetch(e, say); d = folder(e['version']); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    with zipfile.ZipFile(q) as z:
        for i in z.infolist():
            if i.is_dir() or not packs.right_place('app/' + i.filename, ('app',)): continue
            o = os.path.join(d, *i.filename.split('/')); os.makedirs(os.path.dirname(o), exist_ok=True)
            with z.open(i) as a, open(o, 'wb') as b: shutil.copyfileobj(a, b)
    if not os.path.isfile(os.path.join(d, 'gui.py')): raise packs.BuildError('The new installer is not complete.')
    mark(e['version'], 'ready'); return e['version']
def launch(v):
    """starts that version in place of this one"""
    env = os.environ | {'KIWILASER_CACHE': packs.CACHE, 'KIWILASER_HOME': home(), 'KIWILASER_HOME_VERSION': str(home_version()), 'KIWILASER_RUNS': str(v)}; mark(v, 'tried')
    return subprocess.Popen([sys.executable, '-I', os.path.join(folder(v), 'gui.py')], env=env, cwd=home(), close_fds=True)
def opened():
    """called when the window is up: this version works"""
    v = os.environ.get('KIWILASER_RUNS', '')
    if v.isdigit() and os.path.isdir(folder(v)): mark(v, 'ok')
