"""The log and the problem report: privacy, size, unexpected errors, builds in the terminal."""
import os, subprocess, sys, tempfile, threading
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True; sys.path.insert(0, H); import journal as J
ok = lambda x: print('ok  ', x); J.people = lambda: ['Jo Van', 'jovan']
for a, b in (('C:\\Users\\Jo Van\\Downloads\\KI\\kinst.zip is damaged', 'C:\\Users\\<you>\\Downloads\\KI\\kinst.zip is damaged'), ('/home/jovan/Downloads', '/home/<you>/Downloads'), ('/run/media/jovan/CC82-5C60/roms', '/run/media/<you>/CC82-5C60/roms'),
             ("'C:\\\\Users\\\\Jo Van\\\\x'", "'C:\\\\Users\\\\<you>\\\\x'"), ('C:\\Users\\JOVAN~1\\AppData\\Local\\Temp\\a', 'C:\\Users\\<you>\\AppData\\Local\\Temp\\a'), ('/mnt/c/Users/Jo Van/AppData', '/mnt/c/Users/<you>/AppData'), ('the folder C:\\Users\\Jo Van is not there', 'the folder C:\\Users\\<you> is not there'),
             ('/home/other/x', '/home/<you>/x'), ('/media/usb0/pandory/jovanovic', '/media/usb0/pandory/jovanovic'), ('/home/jovanovic', '/home/jovanovic'), ('Street Fighter III: 2 users, home/away', 'Street Fighter III: 2 users, home/away')):
    assert J.clean(a) == b, (a, J.clean(a), b); assert J.clean(J.clean(a)) == b
ok("the user's name is taken out of paths, and only there")
with tempfile.TemporaryDirectory() as T:
    J.write('before the start: no log, no error'); J.start(T + '/c', 'window', 5, 4); q = J.FILE[0]; J.write('one\n\ntwo', 'MESSAGE: '); t = open(q, encoding='utf-8').read(); assert 'Kiwilaser Installer 5 (window), files of 4' in t and t.count('MESSAGE: ') == 2 and 'Python 3.' in t and 'GB free' in t, t
    J.write('odd \ud800 text'); J.start(T + '/c', 'window', 5, 4); [J.write('x' * 1000) for _ in range(J.MOST // 1000 + 10)]; assert os.path.getsize(q) > J.MOST; J.start(T + '/c', 'window', 6, 4); n = os.path.getsize(q); assert J.KEEP // 2 < n < J.KEEP + 9999, n; J.write('last words'); ok('the log does not grow for ever')
    J.desktop = lambda: T + '/desk'; os.mkdir(T + '/desk'); open(q, 'a').write('C:\\Users\\jovan\\old line of an older version\n'); r = J.report(); t = open(r, encoding='utf-8').read(); assert r == os.path.join(T + '/desk', J.NAME) and os.path.getsize(r) < J.MOST // 8 + 2000 and 'last words' in t and 'jovan' not in t and 'attach this file' in t; ok('report: the last runs, without the name, also from lines of older versions')
    J.desktop = lambda: T + '/gone'; assert os.path.normpath(J.report()) == os.path.join(T, 'c', J.NAME); ok('no desktop: beside the log')
    th = threading.excepthook; J.hooks(); x = threading.Thread(target=lambda: 1 / 0); x.start(); x.join(); sys.stderr, e = open(os.devnull, 'w'), sys.stderr
    try: raise ValueError('nobody catches this')
    except ValueError: sys.excepthook(*sys.exc_info())
    sys.stderr = e; t = open(q, encoding='utf-8').read(); assert 'ZeroDivisionError' in t and 'nobody catches this' in t; ok('errors nobody catches are in the log')
    J.FILE[0] = '/dev/full' if os.path.exists('/dev/full') else ''; J.write('disk full'); J.FILE[0] = q; ok('a full disk does not stop the work')
    a = J.address(); assert a.startswith(J.ISSUES + '/new?body=') and len(a) < 800 and 'jovan' not in a; ok('nothing about the PC is in the address')
    if os.name != 'nt':
        code = f"import sys; sys.path.insert(0, {H!r}); import install as I, journal as J; J.start({T + '/t'!r}, 'terminal', 1, 1); I.print('said'); r = I.shown(['bash', '-c', 'printf \"Install them? \"; read A; echo \"got $A\"; echo oops >&2; exit 3']); I.print('code', r)"
        o = subprocess.run([sys.executable, '-B', '-c', code], input='yes\n', capture_output=True, text=True, timeout=30); t = open(T + '/t/installer.log').read(); assert o.stdout == 'said\nInstall them? got yes\noops\ncode 3\n', (o.stdout, o.stderr); assert '| Install them? got yes' in t and '| oops' in t and 'code 3' in t; ok('a build in the terminal: seen at once, can ask, and is in the log')
print('journal ALL OK')
