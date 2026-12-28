"""The installer updates itself: made-up catalogue, the real programs, real start of the second process (needs a display; Linux, or Windows Python under Wine).
selfupdate_test.py WORKFOLDER   (WORKFOLDER as for gui_test.py)"""
import hashlib, json, os, pathlib, shutil, subprocess, sys, time, zipfile
W = os.path.abspath(sys.argv[1]); H = os.environ.get('KIWILASER_APP') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, H); sys.dont_write_bytecode = True
T = W + '/self'; shutil.rmtree(T, ignore_errors=True); os.makedirs(T + '/web/files'); os.environ['LOCALAPPDATA'] = T; ok = lambda x: print('ok  ', x, flush=True)
import packs, selfupdate as S
packs.CACHE = os.path.join(T, 'Kiwilaser') if os.name == 'nt' else T + '/cache'; packs.signed = lambda *a: True; open(T + '/web/index.sig', 'w').write('x'); V = packs.VERSION
os.environ['KIWILASER_CATALOG'] = pathlib.Path(T, 'web', 'index.json').as_uri()
def publish(v, home=V, gui=None, full=V):
    n = f'files/app-{v}.zip'; z = f'{T}/web/{n}'
    with zipfile.ZipFile(z, 'w') as a:
        for f in os.listdir(H):
            if f.endswith(('.py', '.sh', '.txt')) and f != 'README.txt' and not os.path.isdir(f'{H}/{f}'):
                b = open(f'{H}/{f}', 'rb').read()
                if f == 'packs.py': b = b.replace(f'VERSION = {V}'.encode(), f'VERSION = {v}'.encode())
                if f == 'gui.py' and gui: b = gui
                a.writestr(f, b)
    b = open(z, 'rb').read(); json.dump({'installer': {'version': full, 'url': 'https://example.org'}, 'app': {'version': v, 'home': home, 'news': 'Test', 'url': n, 'sha256': hashlib.sha256(b).hexdigest(), 'size': len(b)}}, open(T + '/web/index.json', 'w')); 
publish(V); assert S.offer(packs.read_index()) is None and S.best() is None; ok('nothing newer: no question')
publish(V + 5, home=V + 1); assert S.offer(packs.read_index()) is None; publish(V + 5, home=V + 1, full=V + 5); assert S.offer(packs.read_index())[0] == 'full'; ok('needs newer files: the download page is offered instead')
publish(V + 1); k, news, e = S.offer(packs.read_index()); assert k == 'app' and news == 'Test'; assert S.get(e, lambda x: None) == V + 1 and S.best() == V + 1; ok('downloaded, checked and unpacked')
# the second process: the real window of the new version, with the large files of the old folder
probe = b'''import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import packs, gui, install, selfupdate
a = gui.App(W + "/base", W + "/cps2", W + "/ra-kit", "x", W + "/crt"); a.after(2500, a.destroy); a.mainloop(); open(OUT, "w").write(f"{packs.VERSION} {install.H == os.environ['KIWILASER_HOME']} {gui.HOME == os.environ['KIWILASER_HOME']} {selfupdate.home_version()}")'''
p = S.folder(V + 1) + '/probe.py'; open(p, 'wb').write(f'W = {W!r}; OUT = {T + "/out"!r}\n'.encode() + probe); env = dict(os.environ, KIWILASER_CATALOG='')
real = S.folder(V + 1) + '/gui.py'; os.environ['KIWILASER_CATALOG'] = ''; os.environ['KIWILASER_ART'] = os.environ.get('KIWILASER_ART') or os.path.join(H, 'art'); r = S.subprocess.Popen
S.subprocess.Popen = lambda c, **k: r([c[0], '-I', p], **{x: y for x, y in k.items()}); q = S.launch(V + 1); assert S.has(V + 1, 'tried') and not S.has(V + 1, 'ok') and S.took_over(q, V + 1) and S.has(V + 1, 'ok'); q.wait(60); S.subprocess.Popen = r
assert open(T + '/out').read() == f'{V + 1} True True {V}', open(T + '/out').read(); assert S.has(V + 1, 'ok') and S.best() == V + 1; ok('the new version runs with the files of the old folder, and is marked as working once its window was open')
h = os.environ.get('KIWILASER_HOME_VERSION'); os.environ['KIWILASER_HOME_VERSION'] = str(V - 1); assert S.best() is None; os.environ.pop('KIWILASER_HOME_VERSION'); ok('it is not used with an older unpacked installer it does not fit')
# a broken one
os.environ['KIWILASER_CATALOG'] = pathlib.Path(T, 'web', 'index.json').as_uri(); publish(V + 2, gui=b'raise SystemExit("broken")'); S.get(S.offer(packs.read_index())[2], lambda x: None); assert S.best() == V + 2; q = S.launch(V + 2); q.wait(60); assert q.returncode and S.best() == V + 2; q = S.launch(V + 2); assert not S.took_over(q, V + 2); assert S.best() == V + 1; assert S.offer(packs.read_index()) is None; ok('a version that never opened is dropped, the one before is used')
publish(V + 3); open(f'{T}/web/files/app-{V + 3}.zip', 'ab').write(b'x')
try: S.get(S.offer(packs.read_index())[2], lambda x: None); raise SystemExit('not refused')
except packs.BuildError as x: assert 'damaged' in str(x); ok('a damaged download is refused')
print('selfupdate ALL OK')
