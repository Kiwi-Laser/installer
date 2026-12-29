# terminal_test.py yes|no (the answer to the CRT question) | store.   A real terminal: Enter is pressed early (during the work), then the questions are answered
import os, pty, select, sys, time
D='/opt/pandorydx/ports/cfw/'; os.environ['KIWILASER_CATALOG'] = ''; STORE = sys.argv[1] == 'store'; os.makedirs(D + 'build/empty', exist_ok=True); os.environ['T_STORE'] = 'x' * STORE; pid, fd = pty.fork()
if pid == 0:
    os.chdir(D + 'installer'); os.execvp('python3', ['python3', '-B', '-c', '''
import sys, time, builtins; sys.path.insert(0, "."); real = builtins.input
import install as I, games, cards, erase, os, updates, packs
n = "/opt/pandorydx/ports/cfw/build/fakestick"; erase.disks = lambda j=None: []
cards.listing = lambda: [{"dev": "x", "disk": "x", "mount": n, "fs": "vfat", "fsver": "FAT32", "label": "PRETEND", "size": 61524131840, "model": "", "removable": True}]
s = games.scan
def slow(*a, **k): time.sleep(2); return s(*a, **k)
games.scan = slow; I.install = lambda o, n, *a, copy=(), ra=None, crt=None, patched=None, **k: print("WOULD WRITE", len(copy), "files,", len(ra), "cores", "CRT" if crt else "normal")
D = "/opt/pandorydx/ports/cfw/dist/"; sys.argv = ["x", "--kit", D + "installer-packs", "--cache", "/opt/pandorydx/ports/cfw/build/icache", "--crt-files", D + "installer-crt", "--base", D + "installer-base", "--url", "file://" + D + "installer-changes", "--original", "/opt/pandorydx/ports/cfw/build/qroms"]
if os.environ["T_STORE"]:
    n = "/opt/pandorydx/ports/cfw/build/fakecard"; os.makedirs(n + "/kiwilaser_bios", exist_ok=True); open(n + "/kiwilaser_bios/md5.txt", "w").close(); del sys.argv[-2:]; sys.argv += ["--store", n]
    toy = {"id": "toy", "kind": "port", "title": "Toy", "needs": "toy.rom", "version": 2026010101, "main": "pandory/toy/toy", "main_sha": "0" * 64, "known": {}, "settings": {}, "once": [], "room": 9, "section": "Ports"}
    updates.offers = lambda *a, **k: {"toy": toy} if packs.scan(D + "installer-packs") is None else {}; updates.install = lambda l, *a, **k: print("WOULD INSTALL", [e["id"] for e in l]) or [e["id"] for e in l]
I.add_cps2 = lambda k, f, ids, *a, **q: print("WOULD BUILD", ids); sys.exit(I.main())'''])
out = b''; ans = [b'2\n', b'1\n', b'maybe\n', b'yes\n', b'/nowhere\n', b'/opt/pandorydx/ports/cfw/build/empty\n', b'/opt/pandorydx/ports/cfw/build/qroms\n', b'9\n', b'all\n'] if STORE else [b'no\n', b'perhaps\n', sys.argv[1].encode() + b'\n', b'\n', b'yes\n', b'no\n', b'no\n', b'no\n', b'2\n', b'maybe\n', b'y\n']; N = len(ans); early = False; end = time.time() + 60; seen = 0
while time.time() < end:
    if select.select([fd], [], [], 0.3)[0]:
        try: b = os.read(fd, 4096)
        except OSError: break
        out += b; continue
    if not STORE and len(ans) == N - 3 and not early: early = True; time.sleep(0.7); os.write(fd, b'\n\n'); continue
    if len(out) > seen and out.rstrip().endswith((b'(yes/no)', b'1):', b'yes:', b'all, no)', b'arcade games)', b'for none)', b'no recomps):')) and ans: seen = len(out); os.write(fd, ans.pop(0))
t = out.decode().replace('\r', ''); print(t)
if STORE: assert "WOULD INSTALL ['toy']" in t and 'needs toy.rom' in t and 'There are no zip files in it.' in t and 'That is not a folder: /nowhere' in t and '"9" is not one of the numbers' in t and "WOULD BUILD ['dino', 'ffight']" in t and 'damaged' not in t and 'not complete' not in t
else: assert 'Arcade: 2 files' in t and 'WOULD BUILD' not in t and 'Make them?' not in t and 'WOULD WRITE 4 files, 14 cores ' + {'yes': 'CRT', 'no': 'normal'}[sys.argv[1]] in t and t.count('Please type yes or no') >= 3 and '"Store" in the menu' in t and 'ALPHA versions, not tested on a real CRT' in t
print('terminal test OK')
