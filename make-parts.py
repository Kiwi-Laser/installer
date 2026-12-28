#!/usr/bin/env python3
"""make-parts.py [BASE CRT VERSION]: gives the parts of dist/installer-base (and -crt) their versions, in parts.json. A part whose files changed gets a
new version (today, 01, 02 ...); the programs and settings files of the versions before stay listed, so an older card is recognised.
With arguments: learns an older base (for its programs and settings only)."""
import hashlib, json, os, sys, time
C = '/opt/pandorydx/ports/cfw'; H = C + '/installer'; sys.dont_write_bytecode = True; sys.path.insert(0, H); import install as I, updates as U
F = H + '/parts.json'; d = json.load(open(F)) if os.path.isfile(F) else {}; old = len(sys.argv) == 4
base, crt = (sys.argv[1], sys.argv[2]) if old else (C + '/dist/installer-base', C + '/dist/installer-crt'); left = None
for kind in ('normal', 'crt'):
    if kind == 'crt' and not os.path.isdir(crt): continue
    plan = I.plan(base, None, crt if kind == 'crt' else None); left = [f for f, _ in plan if not any(U.belongs(i, f) for i in U.PARTS)]
    for i, (_, _, main) in U.PARTS.items():
        files = [(f, q, U.sha(q)) for f, q in plan if U.belongs(i, f)]; m = next((h for f, _, h in files if f == main), None)
        if not m: print('no', i, 'in', base); continue
        digest = hashlib.sha256(''.join(f'{h} {f}\n' for f, _, h in files if not f.endswith('firmware-version.txt')).encode()).hexdigest()
        if kind == 'crt' and digest in d[i]['normal']['digests']: continue      # the same on every card
        e = d.setdefault(i, {}).setdefault(kind, {'version': 0, 'digests': {}, 'known': {}, 'settings': {}})
        if old: v = e['digests'].setdefault(digest, int(sys.argv[3]))
        else:
            if digest not in e['digests']: e['digests'][digest] = max(int(time.strftime('%Y%m%d')) * 100 + 1, *[x + 1 for x in e['digests'].values()] or [0]); print(f"{i:10} {kind:6} new version {e['digests'][digest]}")
            v = e['digests'][digest]; e |= {'version': v, 'main_sha': m}; d[i][kind] = e
            if i == 'retroarch': e['lock'] = U.raupdate.read(dict(plan)[U.raupdate.LOCK])['retroarch']
        e['known'][m] = min(v, e['known'].get(m, v))      # the same program with other scripts: the oldest one counts, so the update is offered
        for f, _, h in files:
            if U.is_setting(f) and h not in e['settings'].setdefault(f, []): e['settings'][f].append(h)
json.dump(d, open(F, 'w'), indent=1); print('in no part (cores, folders, first game):', sorted({'/'.join(f.split('/')[:3]) for f in left if not f.endswith('.so')}))
