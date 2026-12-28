"""Downloads that go wrong: a connection that breaks, a server that is not there, and Stop in the middle."""
import hashlib, http.server, os, sys, tempfile, threading, time
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True; sys.path.insert(0, H); import packs
DATA = os.urandom(6 << 20); ok = lambda x: print('ok  ', x)
class Q(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def do_GET(s):
        s.send_response(200 if 'gone' not in s.path else 404); s.send_header('Content-Length', str(len(DATA))); s.end_headers()
        if 'half' in s.path: s.wfile.write(DATA[:len(DATA) // 2]); s.wfile.flush(); s.connection.close(); return
        try:
            for i in range(0, len(DATA), 1 << 18): s.wfile.write(DATA[i:i + (1 << 18)]); 'slow' in s.path and time.sleep(0.05)
        except OSError: pass
s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Q); threading.Thread(target=s.serve_forever, daemon=True).start(); e = lambda p: {'id': 'x', 'kind': 'port', 'title': 'Thing', 'from': f'http://127.0.0.1:{s.server_port}/{p}', 'size': len(DATA), 'sha256': hashlib.sha256(DATA).hexdigest()}
class Stopped(Exception): pass
class Say:
    n = 0; seen = []
    def __init__(s, stop=1 << 30): s.stop = stop; s.seen = []
    def __call__(s, t): pass
    def detail(s, t): s.seen.append(t); s.n += 1; exec('raise Stopped') if s.n >= s.stop else None
with tempfile.TemporaryDirectory() as T:
    packs.CACHE = T
    for p in ('half', 'gone'):
        try: packs.fetch(e(p), Say()); raise SystemExit('no error')
        except packs.BuildError as x: assert 'Thing' in str(x); print('ok   clear message:', str(x)[:110])
    a = Say(3); t = time.time()
    try: packs.fetch(e('slow'), a); raise SystemExit('not stopped')
    except Stopped: assert time.time() - t < 1; ok(f'Stop works during a download (after {time.time() - t:.1f} s of about 1.2)')
    open(f'{T}/packs/x-0123456789abcdef.zip', 'w').write('old'); open(f'{T}/packs/xy-0123456789abcdef.zip', 'w').write('other'); a = Say(); q = packs.fetch(e('fine'), a); assert open(q, 'rb').read() == DATA and a.seen[-1].startswith('6 of 7 MB'); ok('progress is shown: ' + a.seen[0] + ' ... ' + a.seen[-1])
    assert sorted(os.listdir(T + '/packs')) == sorted([os.path.basename(q), 'xy-0123456789abcdef.zip']); ok('the older download of the same thing is cleared away, others stay')
    for u in ('http://127.0.0.1:9/index.json', f'http://127.0.0.1:{s.server_port}/half.json'): said = []; assert packs.read_index(said.append, u) is None and said
    ok('a list that cannot be read is no error')
print('download ALL OK')
