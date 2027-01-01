#!/usr/bin/env python3
"""publish-catalog.py FOLDER [--stable ID[=RELEASE] ...] [PACK=VERSION ...]: writes the store into FOLDER (a clone of github.com/Kiwi-Laser/catalog): the
signed list for the installer and README.md, the page people see.
  packs      the recomp builders of dist/installer-packs (PACK=VERSION: under another, higher version number)
  packages   the ready ports of ports.txt, each in the release named there: releases under Poligraf are testing versions, the store has only the stable ones.
             --stable openjazz puts its newest release into the store, --stable openjazz=pandorydx-20261222-3 this one (written into ports.txt).
             The store has its own copy of every zip: a release of the store's repository, named <id>-<version>. Which ones are still to be made is
             written to build/store-releases/ (list.txt and the text of each); store.sh makes them.
             And parts of the card (start = the launcher, menu, retroarch, mame ...) that are newer than in the published full installer: also only after
             --stable start (remembered in store-parts.json; make-parts.py gives the versions, make-home.py says what the published installer has)
It only writes files: store.sh shows what is new, asks, and publishes. The compilers ("tools") are not listed: they come with the installer."""
import concurrent.futures as cf, fnmatch, hashlib, json, os, re, shutil, subprocess, sys, zipfile
C = '/opt/pandorydx/ports/cfw'; S = C + '/dist/installer-packs'; KEY = os.path.expanduser('~/.config/kiwilaser/catalog-key.pem'); DL = C + '/build/ports-dl'; NEWREL = os.environ.get('KIWILASER_NEWREL') or C + '/build/store-releases'
STORE = 'Kiwi-Laser/catalog'
INSTALLER = 20270103       # its number (packs.VERSION in it): installers with a lower one say that a newer one is out
HOME = 20270102            # the oldest installer whose files the current programs can work with: raise it when they need something new in base/, packs/ ... Left at 20270102 on purpose (2027-01-03): owners of older installers get the menu, MAME and RetroArch of 2027-01-01 from the store
# home-parts.json: 'start' is left at 2027010101 on purpose (2027-01-02), so that owners of older installers get the card slot fix from the store too
TITLES = {'start': 'Kiwilaser start-up: starts from the card slot too (install the menu with it)'}      # shown in the store instead of the name in updates.py
NEWS = 'more boxes are known, and a button to report problems'                  # one line about the new programs, shown in the window
APP = 'journal cards wincards fat32 changes firmware games cores packs erase raupdate updates selfupdate install wsl gui'.split()
sys.dont_write_bytecode = True; sys.path.insert(0, C + '/installer'); import packs, install as I, updates as U
if len(sys.argv) < 2: sys.exit(__doc__)
args = sys.argv[2:]; stable = {}
while '--stable' in args: n = args.index('--stable'); k, _, v = args[n + 1].partition('='); stable[k] = v; del args[n:n + 2]
as_ = {k: int(v) for k, v in (x.split('=') for x in args)}; D = sys.argv[1]; os.makedirs(D + '/files', exist_ok=True); os.makedirs(DL, exist_ok=True); keep = set()
def file(path, n):
    size = os.path.getsize(path)
    if size > 95 * 10**6: sys.exit(f'{n} is {size // 10**6} MB: too large for the repository')
    shutil.copyfile(path, f'{D}/files/{n}'); keep.add(n); return {'url': 'files/' + n, 'sha256': U.sha(path), 'size': size}
def pack(p):
    n = p['url'].split('/')[-1]; v = as_.get(p['id'], p['version']); return {k: p[k] for k in ('id', 'type', 'title', 'tools', 'games', 'needs', 'about', 'source') if k in p} | {'version': v} | file(f"{S}/{p['url']}", n.replace(str(p['version']), str(v)))
# ---- ports
DATED = re.compile(r'(20\d{6})(?:-(\d+))?$')
def when(r, all_):
    """its number: the date in the tag; tags that end in something else (-v82): the day it came out, counted 1, 2 ... when several came out that day"""
    m = DATED.search(r['tag_name'])
    if m: return int(m[1]) * 100 + int(m[2] or 1)
    day = r['published_at'][:10]; return int(day.replace('-', '')) * 100 + sum(1 for x in all_ if not x['draft'] and not DATED.search(x['tag_name']) and x['published_at'][:10] == day and x['published_at'] <= r['published_at'])
def releases(repo): return json.loads('[' + subprocess.run(['gh', 'api', '--paginate', f"repos/{repo if '/' in repo else 'Poligraf/' + repo}/releases?per_page=100", '--jq', '.[]'], capture_output=True, text=True, check=True).stdout.strip().replace('}\n{', '},{') + ']')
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
def asset(r, name): return next((a for a in r['assets'] if a['name'] == name or fnmatch.fnmatch(a['name'], name) and not re.search(r'-(boot|crt|cleancard)\.zip$', a['name'])), None)
def port(e):
    """the entry of the store for a line of ports.txt, or None when no release of it is called stable yet; e['testing'] = a newer release that is not in the store"""
    i, repo, name, title, needs, once = (e[k] for k in ('id', 'repo', 'zip', 'title', 'needs', 'once')); main = 'pandory/' + e['main']; known, settings, l = {}, {}, []
    mine = releases(repo)
    for r in mine + [x for x in OLD if asset(x, name)]:
        a = asset(r, name)
        if r['draft'] or not a: continue
        q = fetch(repo, r, a); have, h = inside(q); v = when(r, OLD if r in OLD else mine)
        if main not in h: continue      # an older package with other folders
        known[h[main]] = min(v, known.get(h[main], v))
        for f in h:
            if U.is_setting(f) and f not in once and h[f] not in settings.setdefault(f, []): settings[f].append(h[f])
        if r not in OLD: l.append((v, r, a, q, have, h))
    l.sort(key=lambda x: x[0])
    if i in stable: e['tag'] = stable[i] or (l[-1][1]['tag_name'] if l else '')
    pick = next((x for x in l if x[1]['tag_name'] == e['tag']), None)
    if e['tag'] and not pick: sys.exit(f"{i}: no release {e['tag']} with {name} and {main} in it (github.com/Poligraf/{repo}/releases)")
    e['testing'] = l[-1][1]['tag_name'] if l and (not pick or l[-1][0] > pick[0]) else ''
    if not pick: return None
    v, r, a, q, have, h = pick; names = sorted(have); e['day'] = U.day(v); e['file'] = q; e['rel'] = f'{i}-{v}'; e['name'] = a['name']; e['names'] = names
    out = {'id': i, 'kind': 'port', 'title': title, 'needs': needs, 'section': e['section'], 'version': v, 'main': main, 'main_sha': h[main], 'room': sum((x.file_size + 65535) // 32768 * 32768 for x in have.values()), 'url': f"https://github.com/{STORE}/releases/download/{e['rel']}/{a['name']}", 'sha256': U.sha(q), 'size': os.path.getsize(q)}
    if e['for']: out |= {'for': e['for']}
    if once: out |= {'once': [f for f in names if any(f.startswith(o) if o.endswith('/') else f == o for o in once)]}
    return out | {'known': known, 'settings': settings}
OLD = [r for r in releases('pandorydx-binaries')]; LIST = os.environ.get('KIWILASER_PORTS') or C + '/installer/ports.txt'; PANDORY = 'For cards that run Pandory: menu, RetroArch, emulators'
lines, group = [], ''
with open(LIST, encoding='utf-8') as f: text = f.read()
for l in text.splitlines():
    if not l.strip() or l[0] == '#': continue
    if l[0] == '[': group = l.strip()[1:-1]; continue
    x = [c.strip() for c in l.split('|')]
    if x[0] == 'once': lines[-1]['once'].extend(x[1:]); continue
    lines.append(dict(zip(('id', 'repo', 'zip', 'main', 'title', 'needs', 'about', 'tag'), x, strict=True)) | {'once': [], 'for': 'pandory' if group == 'pandory' else '', 'section': PANDORY if group == 'pandory' else group})
if set(stable) - {e['id'] for e in lines} - set(U.PARTS): sys.exit('neither in ports.txt nor a part of the card: ' + ', '.join(set(stable) - {e['id'] for e in lines} - set(U.PARTS)))
waiting = []
with cf.ThreadPoolExecutor(8) as x: packages = [p for p in x.map(port, lines) if p]
# the normal and the CRT version of one program: one can take the place of the other (updates.look, put)
for a in packages:
    b = next((b for b in packages if b is not a and b['main'] == a['main']), None)
    if b: a['instead'] = b['id']; e, o = (next(l for l in lines if l['id'] == x['id']) for x in (a, b)); a['drop'] = sorted(set(o['names']) - set(e['names']))
for a, b in [(a, next(b for b in packages if b['id'] == a['instead'])) for a in packages if 'instead' in a and a['id'] < a['instead']]: both = {f: sorted({*a['settings'].get(f, []), *b['settings'].get(f, [])}) for f in sorted({*a['settings'], *b['settings']})}; a['settings'] = b['settings'] = both
if set(stable) - set(U.PARTS):      # remember them
    tags = {e['id']: e['tag'] for e in lines if e['id'] in stable}
    text = '\n'.join(' | '.join([*(c.strip() for c in l.split('|')[:-1]), tags[l.split('|')[0].strip()]]) if l.split('|')[0].strip() in tags else l for l in text.split('\n'))
    with open(LIST, 'w', encoding='utf-8') as f: f.write(text)
# ---- parts of the card
def part(i, kind, e):
    crt = kind == 'crt'; n = f"{i}{'-crt' if crt else ''}-{e['version']}.zip"; q = f'{C}/build/{n}'
    l = [(f, p) for f, p in I.plan(C + '/dist/installer-base', None, C + '/dist/installer-crt' if crt else None) if U.belongs(i, f)]
    with zipfile.ZipFile(q, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f, p in l:
            x = zipfile.ZipInfo(f, (2026, 1, 1, 0, 0, 0)); x.compress_type = zipfile.ZIP_DEFLATED; x.external_attr = 0o755 << 16
            with open(p, 'rb') as h: z.writestr(x, h.read())
    out = {'id': i, 'kind': 'part', 'title': TITLES.get(i, U.PARTS[i][0]), 'main': U.PARTS[i][2], 'room': sum(os.path.getsize(p) for _, p in l)} | {k: e[k] for k in ('version', 'main_sha', 'known', 'settings', 'lock') if k in e} | file(q, n); os.remove(q); return out
with open(C + '/installer/parts.json') as f: parts = json.load(f)
with open(C + '/installer/home-parts.json') as f: home = json.load(f)
SP = os.environ.get('KIWILASER_STOREPARTS') or C + '/installer/store-parts.json'
with open(SP) as f: cleared = json.load(f)
# .unpublished: a newer full installer is built here, but its release is not public yet. Until that file is gone, everything about the installer and the
# card stays in the store as it is there now (entries and files unchanged); only ports and recomps can be brought up to date.
frozen = None
if os.path.isfile(C + '/installer/.unpublished'):
    with open(D + '/index.json') as f: frozen = json.load(f)
    if set(stable) & set(parts): sys.exit('a new installer is waiting to be published (installer/.unpublished): parts of the card cannot go into the store now')
    for i in frozen['packages']:
        if i['kind'] == 'part' and i['id'] in U.PARTS: packages.append(i); keep.add(i['url'].split('/')[-1])
    INSTALLER = frozen['installer']['version']; print(f'  the installer and the card stay as they are in the store ({INSTALLER}): installer/.unpublished')
for i in set(stable) & set(parts):
    if stable[i]: sys.exit(f'{i}: a part of the card goes into the store as it is now, without a release name')
    cleared[i] = max(e['version'] for e in parts[i].values())
for i, k in ({} if frozen else parts).items():
    for kind, e in k.items():
        if e['version'] <= home.get(i, {}).get(kind, 0): continue
        if cleared.get(i, 0) >= e['version']: packages.append(part(i, kind, e) | {'for': kind if len(k) > 1 else 'any'})
        else: waiting.append(f"{i} {U.day(e['version'])}")
if set(stable) & set(parts):
    with open(SP, 'w') as f: json.dump(cleared, f, indent=1)
app = {'app': frozen['app']} if frozen and 'app' in frozen else {}
if app: keep.add(app['app']['url'].split('/')[-1])
if not frozen and packs.VERSION > max(INSTALLER, HOME):      # programs newer than in every released installer: installers fetch them by themselves
    n = f'app-{packs.VERSION}.zip'; q = f'{C}/build/{n}'
    with zipfile.ZipFile(q, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in [a + '.py' for a in APP] + ['win-build.sh', 'pack-build.sh', 'cores.txt', 'known-games.txt']:
            with open(f'{C}/installer/{f}', 'rb') as h: z.writestr(zipfile.ZipInfo(f, (2026, 1, 1, 0, 0, 0)), h.read(), zipfile.ZIP_DEFLATED)
        # boxes the published full installer does not know yet (firmware.MORE)
        with open(f'{C}/installer/home-changes.txt') as h: old = {l.strip() for l in h if l[0] != '#'}
        with open(f'{C}/dist/installer-changes/index.json') as h: ix = json.load(h)
        more = {m: e for m, e in sorted(ix['files'].items()) if m not in old}
        if more:
            z.writestr(zipfile.ZipInfo('more-changes/index.json', (2026, 1, 1, 0, 0, 0)), json.dumps({'format': ix['format'], 'files': more, 'boxes': {b: l for b, l in sorted(ix['boxes'].items()) if set(l.values()) & set(more)}}, indent=1), zipfile.ZIP_DEFLATED)
            for e in more.values():
                with open(f"{C}/dist/installer-changes/{e['change']}", 'rb') as h: z.writestr(zipfile.ZipInfo('more-changes/' + e['change'], (2026, 1, 1, 0, 0, 0)), h.read(), zipfile.ZIP_DEFLATED)
            print(f'  new stock files in the update: {len(more)}')
    app = {'app': {'version': packs.VERSION, 'home': HOME, 'news': NEWS} | file(q, n)}; os.remove(q); print(f'  the installer itself: {packs.VERSION}')
with open(S + '/index.json') as f: builders = [pack(p) for p in json.load(f)['packs']]
before, had = {}, None
if os.path.isfile(D + '/index.json'):
    with open(D + '/index.json') as f: d = json.load(f); had = d.get('app', {}).get('version'); before = {(p['id'], p.get('for')): p['version'] for p in d['packs'] + d['packages']}
for n in os.listdir(D + '/files'):
    if n not in keep: os.remove(f'{D}/files/{n}')
with open(D + '/index.json', 'w', newline='\n') as f: json.dump({'format': 1} | app | {'installer': {'version': INSTALLER, 'url': 'https://github.com/Kiwi-Laser/installer/releases'}, 'packs': builders, 'packages': packages}, f, indent=1)
subprocess.run(['openssl', 'dgst', '-sha256', '-sign', KEY, '-out', D + '/index.sig', D + '/index.json'], check=True)
assert packs.signed(open(D + '/index.json', 'rb').read(), open(D + '/index.sig', 'rb').read(), open(C + '/installer/catalog.pub').read().strip()), 'the key does not match catalog.pub'
packs.WHERE[0] = packs.URL; [U.good(packs.located(p)) for p in packages]
for p in builders + packages: print(f"  {p['id']:12} {p['version']}  {p['size'] / 10**6:6.1f} MB  {p['title']}" + (f"   (recognises {len(p['known'])} versions)" if 'known' in p else '') + ('   Pandory cards' if p.get('for') == 'pandory' else ''))
# ---- the page
def cell(t): return t.replace('|', '\\|')
def table(l): return '| Package | What it is | What you add | Version | Download | Source |\n|---|---|---|---|---|---|\n' + ''.join(f"| **{cell(e['title'])}** | {cell(e['about'])} | {cell(e['needs']) or 'nothing'} | {e['day']} | [{p['url'].split('/')[-1]}]({p['url']}) | [source](https://github.com/Poligraf/{e['repo']}/tree/{e['tag']}) |\n" for e in l for p in packages if p['id'] == e['id'] and p['kind'] == 'port')
here = [e for e in lines if e['tag']]; groups = [g for g in dict.fromkeys(e['section'] for e in here) if g != PANDORY]; anchor = lambda g: re.sub(r'[^a-z0-9]+', '-', g.lower()).strip('-')
recomps = '| Recomp | What it is | What you add | Version | Source |\n|---|---|---|---|---|\n' + ''.join(f"| **{cell(p['title'])}** | {cell(p.get('about', ''))} | {cell(p.get('needs', ''))} | {U.day(p['version'])} | {p.get('source', '')} |\n" for p in builders)
with open(C + '/installer/store-page.md', encoding='utf-8') as f: page = f.read()
page = page.replace('{jump}', ' · '.join(f'[{g}](#{anchor(g)})' for g in groups + ['Recomps', 'Pandory cards'])).replace('{ports}', '\n'.join(f'## {g}\n\n{table([e for e in here if e["section"] == g])}' for g in groups)).replace('{recomps}', recomps).replace('{pandory}', table([e for e in here if e['section'] == PANDORY]))
with open(D + '/README.md', 'w', encoding='utf-8', newline='\n') as f: f.write(page)
# ---- what is new
after = {(p['id'], p.get('for')): p['version'] for p in builders + packages}; name = lambda k: k[0] + (f' ({k[1]})' if k[1] else '')
news = [f'{name(k)}: {U.day(before[k]) + " -> " if k in before else "new, "}{U.day(v)}' for k, v in after.items() if before.get(k) != v] + [f'{name(k)}: taken out' for k in before if k not in after]
if app and not frozen and packs.VERSION != had: news.insert(0, f'the installer itself: {U.day(packs.VERSION)}, offered to everybody who has {U.day(HOME)} or newer: "{NEWS}"')
# ---- the store's own releases that are not there yet
have = {r['tag_name']: {a['name']: a.get('digest') for a in r['assets']} for r in releases(STORE) if not r['draft']}; shutil.rmtree(NEWREL, ignore_errors=True); os.makedirs(NEWREL); todo = []
for e in lines:
    p = next((p for p in packages if p['id'] == e['id'] and p['kind'] == 'port'), None)
    if not p: continue
    if e['name'] in have.get(e['rel'], {}):
        if have[e['rel']][e['name']] not in (None, 'sha256:' + p['sha256']): sys.exit(f"{e['rel']} in the store has another {e['name']} than Poligraf's release {e['tag']}: a published file must not change")
        continue
    with open(f"{NEWREL}/{e['rel']}.md", 'w', encoding='utf-8') as f: f.write(f"{e['title']}: {e['about'][0].lower() + e['about'][1:] if e['about'][1:2].islower() else e['about']}.\n\n**You add:** {e['needs'] or 'nothing, it is complete'}\n\n**Install:** with the [Kiwilaser Installer](https://github.com/Kiwi-Laser/installer) (Store), or by hand: unpack the zip and copy its folders `pandory` and `roms_pandory` onto the top level of the card.{' For cards that run Pandory; a kiwilaser card has its own copy.' if e['for'] else ''}\n\nThe same file as the tested release [{e['tag']}](https://github.com/Poligraf/{e['repo']}/releases/tag/{e['tag']}); the source is there too.\n\nSHA-256: `{p['sha256']}`\n")
    todo.append('\t'.join([e['rel'], f"{e['title']} {e['day']}", e['file'], e['name'], 'old' if e['rel'] in have else 'new']))
with open(NEWREL + '/list.txt', 'w', encoding='utf-8') as f: f.write(''.join(t + '\n' for t in todo))
print(f'\nReleases to make in the store: {len(todo)}' + ''.join('\n  ' + t.split('\t')[1] for t in todo))
print('\nChanges in the store: ' + ('; '.join(news) or 'none')); t = [f"{e['id']} {e['testing']}" for e in lines if e.get('testing')]; print('Newer testing versions, NOT in the store: ' + (', '.join(t) or 'none')); print('Newer parts of the card, NOT in the store: ' + (', '.join(sorted(set(waiting))) or 'none'))
print('Signed. store.sh publishes it.')
