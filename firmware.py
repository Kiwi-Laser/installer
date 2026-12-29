"""Finds the patched had/hadc/hads/rade/rads for the files on an original card: MD5 -> index.json -> change file -> MD5 check. Standard library only."""
import hashlib, json, os, pathlib, re, shutil, sys, urllib.request
sys.dont_write_bytecode = True
import changes
NAMES = ('had.zip', 'hadc.zip', 'hads.zip', 'rade.zip', 'rads.zip'); HEX = re.compile(r'[0-9a-f]{32}\Z')
class FirmwareError(Exception): pass
def md5(path, step=None):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        while b := f.read(1 << 20):
            h.update(b)
            if step: step(len(b))
    return h.hexdigest()
MORE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'more-changes')      # boxes that became known after the installer was unpacked: they came with the small update
BACKUPS = 'pandory_backups'      # where Pandory keeps the untouched files of a card it patched
def stock_files(card, patched=False):
    """name -> path of the untouched packs on the original card; upper or lower case, only read. patched: Pandory changed this card, take its backups."""
    for d in os.listdir(card):
        if d.lower() == (BACKUPS if patched else 'roms') and os.path.isdir(os.path.join(card, d)):
            r = os.path.join(card, d); found = {f.lower(): os.path.join(r, f) for f in os.listdir(r) if f.lower() in NAMES}
            if 'had.zip' in found and ('hadc.zip' in found or 'hads.zip' in found): return found
    if patched: raise FirmwareError(f'This card has no {BACKUPS} folder with had.zip and hadc.zip (or hads.zip). If Pandory never patched it, answer No to that question.')
    raise FirmwareError('This is not an original Pandora card this installer knows: no roms folder with had.zip and hadc.zip (or hads.zip).')
def get_index(base):
    ix = read_index(base)
    if os.path.isdir(MORE):
        u = pathlib.Path(MORE).as_uri(); x = read_index(u); ix['files'] = {m: e | {'base': u} for m, e in x['files'].items()} | ix['files']; ix['boxes'] = x.get('boxes', {}) | ix.get('boxes', {})
    return ix
def read_index(base):
    with urllib.request.urlopen(base.rstrip('/') + '/index.json', timeout=30) as r: ix = json.loads(r.read(1 << 20))
    if ix.get('format') != 2: raise FirmwareError('A newer installer is needed.')
    for m, e in ix['files'].items():
        if not HEX.match(m) or not HEX.match(e['patched_md5']) or e['name'] not in NAMES or e['asset'] != f"{m}-{e['name']}" or e['change'] != f"{m}-{e['name'][:-4]}.change" or not HEX.match(e['change_md5']): raise FirmwareError('The list of known firmware is damaged.')
    return ix
def identify(card, ix, patched=False):
    """name -> index entry. All or nothing: an unknown file stops the install."""
    out, unknown = {}, []
    # also when the files are known: a box in the list ("saga516") was recorded from a card that Pandory had patched
    if not patched:
        try: stock_files(card, True)
        except FirmwareError: pass
        else: raise FirmwareError(f'This card was patched by Pandory (it has a {BACKUPS} folder). Answer Yes to that question.')
    done = {e['patched_md5'] for e in ix['files'].values()}
    for n, p in sorted(stock_files(card, patched).items()):
        m = md5(p); e = ix['files'].get(m)
        if m in done: raise FirmwareError(f'{n} on this card is already patched for kiwilaser. Use the untouched original card.')
        if not e or e['name'] != n: unknown.append(f'{n}  {m}  {os.path.getsize(p)} bytes')
        else: out[n] = e | {'source': p}
    if unknown: raise FirmwareError('This firmware is not known yet. Nothing was changed. Please send these lines:\n  ' + '\n  '.join(unknown))
    return out
def fetch(e, base, cache, step=None):
    """the kiwilaser file, made in the cache folder from the user's own file (e['source'], only read) and the small change file. Its MD5 must be the known one."""
    os.makedirs(cache, exist_ok=True); q = os.path.join(cache, e['asset'])
    if os.path.exists(q) and os.path.getsize(q) == e['patched_size'] and md5(q) == e['patched_md5']: return q
    try:
        with urllib.request.urlopen(e.get('base', base).rstrip('/') + '/' + e['change'], timeout=60) as r: c = r.read(e['change_size'] + 1)
    except OSError as x: raise FirmwareError(f"The changes for {e['name']} could not be read: {x}") from x
    bad = f"The changes for {e['name']} are damaged. Please download the installer again."
    if hashlib.md5(c).hexdigest() != e['change_md5']: raise FirmwareError(bad)
    if shutil.disk_usage(cache).free < e['patched_size'] + 10 ** 8: raise FirmwareError(f'This PC needs {e["patched_size"] // 10 ** 6 + 100} MB of free space in {cache}.')
    t = q + '.part'; h = hashlib.md5()
    try:
        with open(e['source'], 'rb') as old, open(t, 'wb') as f:
            for b in changes.apply(c, old):
                f.write(b); h.update(b)
                if step: step(len(b))
        if h.hexdigest() != e['patched_md5']: raise FirmwareError(f"{e['name']} on the original card could not be read correctly. Please try again.")
        os.replace(t, q)
    except changes.Damaged: raise FirmwareError(f"{e['name']} on the original card could not be read correctly. Please try again.") from None
    finally:
        if os.path.exists(t): os.remove(t)
    return q
