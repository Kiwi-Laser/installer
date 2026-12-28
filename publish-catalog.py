#!/usr/bin/env python3
"""publish-catalog.py FOLDER [PACK=VERSION ...]: writes the online catalogue into FOLDER (a clone of github.com/Kiwi-Laser/catalog) from dist/installer-packs and,
for ready ports, ports.json in that folder ([{"id","title","version","file"}]). Signs it with your key. It only writes files: you commit and push.
PACK=VERSION lists a built pack under another (higher) version number. The compilers ("tools") are not listed: they come with the installer."""
import hashlib, json, os, shutil, subprocess, sys
C = '/opt/pandorydx/ports/cfw'; S = C + '/dist/installer-packs'; KEY = os.path.expanduser('~/.config/kiwilaser/catalog-key.pem')
sys.dont_write_bytecode = True; sys.path.insert(0, C + '/installer'); import packs
if len(sys.argv) < 2: sys.exit(__doc__)
as_ = {k: int(v) for k, v in (x.split('=') for x in sys.argv[2:])}
D = sys.argv[1]; os.makedirs(D + '/files', exist_ok=True)
def entry(i, path, **k):
    n = os.path.basename(path)
    if i in as_: n = n.replace(str(k['version']), str(as_[i])); k['version'] = as_[i]
    size = os.path.getsize(path)
    if size > 95 * 10**6: sys.exit(f'{n} is {size // 10**6} MB: too large for the repository; upload it as a release file and give its "url" in ports.json')
    shutil.copyfile(path, f'{D}/files/{n}')
    return {'id': i, **k, 'url': 'files/' + n, 'sha256': hashlib.file_digest(open(path, 'rb'), 'sha256').hexdigest(), 'size': size}
with open(S + '/index.json') as f: built = json.load(f)
out = [entry(p['id'], f"{S}/{p['url']}", **{k: p[k] for k in ('type', 'version', 'title', 'tools')}) for p in built['packs']]
if os.path.isfile(D + '/ports.json'):
    with open(D + '/ports.json') as f:
        for p in json.load(f): out.append(entry(p['id'], os.path.join(D, p['file']), type='port', version=p['version'], title=p['title']))
keep = {p['url'].split('/')[-1] for p in out}
for n in os.listdir(D + '/files'):
    if n not in keep: os.remove(f'{D}/files/{n}')
with open(D + '/index.json', 'w', newline='\n') as f: json.dump({'format': 1, 'installer': {'version': packs.VERSION, 'url': 'https://github.com/Kiwi-Laser/installer/releases'}, 'packs': out}, f, indent=1)
subprocess.run(['openssl', 'dgst', '-sha256', '-sign', KEY, '-out', D + '/index.sig', D + '/index.json'], check=True)
assert packs.signed(open(D + '/index.json', 'rb').read(), open(D + '/index.sig', 'rb').read(), open(C + '/installer/catalog.pub').read().strip()), 'the key does not match catalog.pub'
for p in out: print(f"  {p['id']:12} version {p['version']}  {p['size'] / 10**6:6.1f} MB  {p['title']}")
print('signed. Now: git add -A, commit, push.')
