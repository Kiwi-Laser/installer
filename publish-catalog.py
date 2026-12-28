#!/usr/bin/env python3
"""publish-catalog.py FOLDER [PACK=VERSION ...]: writes the online catalogue into FOLDER (a clone of github.com/Kiwi-Laser/catalog) and signs it with your key:
  packs      the recomp builders of dist/installer-packs (PACK=VERSION: under another, higher version number)
  packages   the ready ports of ports.txt (the newest full release of each, by its address on GitHub) and the parts of the card that are newer than in
             the last released installer (RELEASED below; make-parts.py gives the versions)
It only writes files: you commit and push. The compilers ("tools") are not listed: they come with the installer."""
import concurrent.futures as cf, fnmatch, hashlib, json, os, re, shutil, subprocess, sys, zipfile
C = '/opt/pandorydx/ports/cfw'; S = C + '/dist/installer-packs'; KEY = os.path.expanduser('~/.config/kiwilaser/catalog-key.pem'); DL = C + '/build/ports-dl'
RELEASED = 2026122902      # the newest part in the first installer that reads "packages" (pre-alpha 2), later: in the installer that people can download
INSTALLER = 20261228       # its number (packs.VERSION in it): installers with a lower one say that a newer one is out
HOME = 20261229            # the oldest installer whose files the current programs can work with: raise it when they need something new in base/, packs/ ...
NEWS = ''                  # one line about the new programs, shown in the window
APP = 'cards wincards fat32 changes firmware games cores packs erase raupdate updates selfupdate install wsl gui'.split()
sys.dont_write_bytecode = True; sys.path.insert(0, C + '/installer'); import packs, install as I, updates as U
if len(sys.argv) < 2: sys.exit(__doc__)
as_ = {k: int(v) for k, v in (x.split('=') for x in sys.argv[2:])}; D = sys.argv[1]; os.makedirs(D + '/files', exist_ok=True); os.makedirs(DL, exist_ok=True); keep = set()
def file(path, n):
    size = os.path.getsize(path)
    if size > 95 * 10**6: sys.exit(f'{n} is {size // 10**6} MB: too large for the repository')
    shutil.copyfile(path, f'{D}/files/{n}'); keep.add(n); return {'url': 'files/' + n, 'sha256': U.sha(path), 'size': size}
def pack(p):
    n = p['url'].split('/')[-1]; v = as_.get(p['id'], p['version']); return {k: p[k] for k in ('id', 'type', 'title', 'tools')} | {'version': v} | file(f"{S}/{p['url']}", n.replace(str(p['version']), str(v)))
# ---- ports
def when(tag, published):
    m = re.search(r'(20\d{6})(?:-(\d+))?$', tag); return int(m[1]) * 100 + int(m[2] or 1) if m else int(published[:10].replace('-', '')) * 100 + 1
def releases(repo): return json.loads(subprocess.run(['gh', 'api', f'repos/Poligraf/{repo}/releases?per_page=50'], capture_output=True, text=True, check=True).stdout)
def fetch(repo, r, a):
    q = f"{DL}/{repo}~{r['tag_name']}~{a['name']}"
    if not os.path.isfile(q): subprocess.run(['curl', '-sfL', '-o', q + '.part', a['browser_download_url']], check=True); os.replace(q + '.part', q)
    if a.get('digest') and a['digest'] != 'sha256:' + U.sha(q): sys.exit(f'{q} is damaged: delete it and try again')
    return q
def inside(q):
    """({place on the card: its entry}, {programs and settings files: SHA-256})"""
    with zipfile.ZipFile(q) as z:
        l = {}
        for i in z.infolist():
            p = i.filename.split('/'); f = '/'.join(p if p[0] in U.TOPS['port'] else p[1:])
            if not i.is_dir() and packs.right_place(f, U.TOPS['port']): l[f] = i
        return l, {f: hashlib.sha256(z.read(i)).hexdigest() for f, i in l.items() if U.is_setting(f) or z.open(i).read(4) == b'\x7fELF'}
def asset(r, name): return next((a for a in r['assets'] if fnmatch.fnmatch(a['name'], name) and not re.search(r'-(boot|crt|cleancard)\.zip$', a['name'])), None)
def port(job):
    line, for_, once = job; i, repo, name, main, title, needs = (x.strip() for x in line.split('|')); main = 'pandory/' + main; known, settings, best = {}, {}, None
    for r in releases(repo) + [x for x in OLD if asset(x, name)]:
        a = asset(r, name)
        if r['draft'] or not a: continue
        q = fetch(repo, r, a); l, h = inside(q); v = when(r['tag_name'], r['published_at'])
        if main not in h: continue      # an older package with other folders
        known[h[main]] = min(v, known.get(h[main], v))
        for f in h:
            if U.is_setting(f) and f not in once and h[f] not in settings.setdefault(f, []): settings[f].append(h[f])
        if not r['prerelease'] and r not in OLD and (not best or v > best['version']):
            names = sorted(l); best = {'id': i, 'kind': 'port', 'title': title, 'needs': needs, 'version': v, 'main': main, 'main_sha': h[main], 'room': sum((x.file_size + 65535) // 32768 * 32768 for x in l.values()), 'url': a['browser_download_url'], 'sha256': U.sha(q), 'size': os.path.getsize(q)}
    if not best: sys.exit(f'{i}: no full release with {name} and {main} in it')
    if for_: best |= {'for': for_}
    if once: best |= {'once': [f for f in names if any(f.startswith(o) if o.endswith('/') else f == o for o in once)]}
    return best | {'known': known, 'settings': settings}
OLD = [r for r in releases('pandorydx-binaries')]
lines, for_ = [], ''
for l in open(C + '/installer/ports.txt', encoding='utf-8'):
    if not l.strip() or l[0] == '#': continue
    if l[0] == '[': for_ = l.strip()[1:-1]
    elif l.split('|')[0].strip() == 'once': lines[-1][2].extend(x.strip() for x in l.split('|')[1:])
    else: lines.append((l, for_, []))
with cf.ThreadPoolExecutor(8) as x: packages = list(x.map(port, lines))
# ---- parts of the card
def part(i, kind, e):
    crt = kind == 'crt'; n = f"{i}{'-crt' if crt else ''}-{e['version']}.zip"; q = f'{C}/build/{n}'
    l = [(f, p) for f, p in I.plan(C + '/dist/installer-base', None, C + '/dist/installer-crt' if crt else None) if U.belongs(i, f)]
    with zipfile.ZipFile(q, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f, p in l:
            x = zipfile.ZipInfo(f, (2026, 1, 1, 0, 0, 0)); x.compress_type = zipfile.ZIP_DEFLATED; x.external_attr = 0o755 << 16
            with open(p, 'rb') as h: z.writestr(x, h.read())
    out = {'id': i, 'kind': 'part', 'title': U.PARTS[i][0], 'main': U.PARTS[i][2], 'room': sum(os.path.getsize(p) for _, p in l)} | {k: e[k] for k in ('version', 'main_sha', 'known', 'settings', 'lock') if k in e} | file(q, n); os.remove(q); return out
with open(C + '/installer/parts.json') as f: parts = json.load(f)
for i, k in parts.items():
    for kind, e in k.items():
        if e['version'] > RELEASED: packages.append(part(i, kind, e) | {'for': kind if len(k) > 1 else 'any'})
app = {}
if packs.VERSION > max(INSTALLER, HOME):      # programs newer than in every released installer: installers fetch them by themselves
    n = f'app-{packs.VERSION}.zip'; q = f'{C}/build/{n}'
    with zipfile.ZipFile(q, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in [a + '.py' for a in APP] + ['win-build.sh', 'pack-build.sh', 'cores.txt', 'known-games.txt']:
            with open(f'{C}/installer/{f}', 'rb') as h: z.writestr(zipfile.ZipInfo(f, (2026, 1, 1, 0, 0, 0)), h.read(), zipfile.ZIP_DEFLATED)
    app = {'app': {'version': packs.VERSION, 'home': HOME, 'news': NEWS} | file(q, n)}; os.remove(q); print(f'  the installer itself: {packs.VERSION}')
with open(S + '/index.json') as f: builders = [pack(p) for p in json.load(f)['packs']]
for n in os.listdir(D + '/files'):
    if n not in keep: os.remove(f'{D}/files/{n}')
with open(D + '/index.json', 'w', newline='\n') as f: json.dump({'format': 1} | app | {'installer': {'version': INSTALLER, 'url': 'https://github.com/Kiwi-Laser/installer/releases'}, 'packs': builders, 'packages': packages}, f, indent=1)
subprocess.run(['openssl', 'dgst', '-sha256', '-sign', KEY, '-out', D + '/index.sig', D + '/index.json'], check=True)
assert packs.signed(open(D + '/index.json', 'rb').read(), open(D + '/index.sig', 'rb').read(), open(C + '/installer/catalog.pub').read().strip()), 'the key does not match catalog.pub'
packs.WHERE[0] = packs.URL; [U.good(packs.located(p)) for p in packages]
for p in builders + packages: print(f"  {p['id']:12} {p['version']}  {p['size'] / 10**6:6.1f} MB  {p['title']}" + (f"   (recognises {len(p['known'])} versions)" if 'known' in p else '') + ('   Pandory cards' if p.get('for') == 'pandory' else ''))
print('signed. Now: git add -A, commit, push.')
