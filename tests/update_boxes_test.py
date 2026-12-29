"""The published installer with the small update: it knows the boxes that were added later, and makes the right files for them.   update_boxes_test.py PUBLISHED_APP_FOLDER APP.zip"""
import json, os, pathlib, subprocess, sys, tempfile, zipfile
P, Z = (os.path.abspath(x) for x in sys.argv[1:3]); C = '/opt/pandorydx/ports/cfw' if os.name != 'nt' else 'Z:/opt/pandorydx/ports/cfw'
CODE = '''import json, os, sys; sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1]); import firmware as F
C, out = sys.argv[3], {}; ix = F.get_index(sys.argv[2])
for b in sorted(os.listdir(C + '/firmware/work/stock')):
    try: l = F.identify(f'{C}/firmware/work/stock/{b}', ix)
    except F.FirmwareError as e: out[b] = str(e).split('.')[0]; continue
    if len(sys.argv) > 4 and b in sys.argv[5].split(','):
        for n, e in l.items(): assert F.md5(F.fetch(e, sys.argv[2], sys.argv[4])) == F.md5(f'{C}/dist/firmware/{b}/{n}'), (b, n)
    out[b] = 'known'
print(json.dumps(out))'''
with tempfile.TemporaryDirectory(dir=None if os.name == 'nt' else C + '/build') as T:
    url = pathlib.Path(P, 'changes').as_uri(); new = T + '/new'
    with zipfile.ZipFile(Z) as z: z.extractall(new); more = json.loads(z.read('more-changes/index.json'))
    run = lambda *a: json.loads(subprocess.run([sys.executable, '-c', CODE, *a], capture_output=True, text=True, check=True).stdout.splitlines()[-1])
    a = run(P, url, C); late = sorted(b for b, v in a.items() if v == 'This firmware is not known yet'); print('published installer does not know:', ', '.join(late)); assert late and set(late) == set(more['boxes'])
    b = run(new, url, C, T + '/cache', ','.join(late)); assert all(b[x] == 'known' for x in late) and all(b[x] == v for x, v in a.items() if x not in late), b; print('ok   with the small update they are known, and their files come out right:', len(more['files']), 'new stock files')
print('update boxes ALL OK')
