# terminal_test.py yes|no (the answer to the CRT question).   A real terminal: Enter is pressed early (during the work), then the questions are answered
import os, pty, select, sys, time
D='/opt/pandorydx/ports/cfw/'; os.environ['KIWILASER_CATALOG'] = ''; pid, fd = pty.fork()
if pid == 0:
    os.chdir(D + 'installer'); os.execvp('python3', ['python3', '-B', '-c', '''
import sys, time, builtins; sys.path.insert(0, "."); real = builtins.input
import install as I, games, cards, erase
n = "/opt/pandorydx/ports/cfw/build/fakestick"; erase.disks = lambda j=None: []
cards.listing = lambda: [{"dev": "x", "disk": "x", "mount": n, "fs": "vfat", "fsver": "FAT32", "label": "PRETEND", "size": 61524131840, "model": "", "removable": True}]
s = games.scan
def slow(*a, **k): time.sleep(2); return s(*a, **k)
games.scan = slow; I.install = lambda o, n, *a, copy=(), ra=None, crt=None, patched=None, **k: print("WOULD WRITE", len(copy), "files,", len(ra), "cores", "CRT" if crt else "normal")
D = "/opt/pandorydx/ports/cfw/dist/"; sys.argv = ["x", "--kit", D + "installer-packs", "--cache", "/opt/pandorydx/ports/cfw/build/icache", "--crt-files", D + "installer-crt", "--base", D + "installer-base", "--url", "file://" + D + "installer-changes", "--original", "/opt/pandorydx/ports/cfw/build/qroms"]; I.add_cps2 = lambda k, f, ids, *a, **q: print("WOULD BUILD", ids); sys.exit(I.main())'''])
out = b''; ans = [b'no\n', b'perhaps\n', sys.argv[1].encode() + b'\n', b'\n', b'yes\n', b'no\n', b'no\n', b'no\n', b'2\n', b'maybe\n', b'yes\n', b'9\n', b'2\n', b'\n', b'y\n']; N = len(ans); early = False; end = time.time() + 60; seen = 0
while time.time() < end:
    if select.select([fd], [], [], 0.3)[0]:
        try: b = os.read(fd, 4096)
        except OSError: break
        out += b; continue
    if len(ans) == N - 3 and not early: early = True; time.sleep(0.7); os.write(fd, b'\n\n'); continue
    if len(out) > seen and out.rstrip().endswith((b'(yes/no)', b'1):', b'yes:', b'all, no)', b'arcade games)')) and ans: seen = len(out); os.write(fd, ans.pop(0))
print(out.decode().replace('\r', '')); assert 'Arcade: 2 files' in out.decode() and b"WOULD BUILD ['ffight']" in out and b'WOULD WRITE 4 files, 14 cores ' + {'yes': b'CRT', 'no': b'normal'}[sys.argv[1]] in out and out.count(b'Please type yes or no') == 3; print('terminal test OK')
