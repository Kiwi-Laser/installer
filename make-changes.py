#!/usr/bin/env python3
"""make-changes.py: dist/installer-changes/ = one small change file for every known stock file (by its MD5) + index.json. They go inside the installer. Uploads nothing."""
import concurrent.futures as cf, glob, hashlib, io, json, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import changes
C = '/opt/pandorydx/ports/cfw'; S = C + '/firmware/work/stock'; D = C + '/dist/firmware'; O = C + '/dist/installer-changes'; NAMES = ('had', 'hadc', 'hads', 'rade', 'rads')
md5 = lambda b: hashlib.md5(b).hexdigest()
def one(a, b, n):
    old, new = open(a, 'rb').read(), open(b, 'rb').read(); m = md5(old); c = changes.make(old, new); f = f'{m}-{n}.change'
    if b''.join(changes.apply(c, io.BytesIO(old))) != new: raise SystemExit(f'{a}: the change file does not give the patched file')
    open(f'{O}/{f}', 'wb').write(c); return m, {'name': n + '.zip', 'size': len(old), 'asset': f'{m}-{n}.zip', 'patched_md5': md5(new), 'patched_size': len(new), 'change': f, 'change_md5': md5(c), 'change_size': len(c)}
def main():
    os.makedirs(O, exist_ok=True); ix = {'format': 2, 'files': {}, 'boxes': {}}; todo = {}; where = {}
    for box in sorted(os.listdir(S)):
        for n in NAMES:
            a, b = f'{S}/{box}/roms/{n}.zip', f'{D}/{box}/{n}.zip'
            if os.path.exists(a) and not os.path.exists(b): sys.exit(f'{box}/{n}.zip is not patched yet')
            if not os.path.exists(a): continue
            with open(a, 'rb') as f: m = hashlib.file_digest(f, 'md5').hexdigest()
            with open(b, 'rb') as f: p = hashlib.file_digest(f, 'md5').hexdigest()
            if todo.setdefault(m, (a, b, n, p))[3] != p: sys.exit(f'{box}/{n}: the same stock file has two different patched files')
            ix['boxes'].setdefault(box, {})[n] = m
    with cf.ProcessPoolExecutor(3) as x:
        for m, e in x.map(one, *zip(*(t[:3] for t in todo.values()))): ix['files'][m] = e
    json.dump(ix, open(O + '/index.json', 'w'), indent=1, sort_keys=True); keep = {e['change'] for e in ix['files'].values()} | {'index.json'}
    for b, l in ix['boxes'].items(): print(f"{b}: {' '.join(l)}{'' if 'had' in l and {'hadc', 'hads'} & l.keys() and {'rade', 'rads'} & l.keys() else '   INCOMPLETE'}")
    print(len(ix['files']), 'change files,', round(sum(e['change_size'] for e in ix['files'].values()) / 1e6, 1), 'MB', 'EXTRA: ' + str(set(os.listdir(O)) - keep) if set(os.listdir(O)) - keep else '')
if __name__ == '__main__': main()
