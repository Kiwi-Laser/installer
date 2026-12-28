import functools, http.server, json, os, shutil, sys, tempfile, threading
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(H)); import firmware as F
C = '/opt/pandorydx/ports/cfw'; U = C + '/dist/installer-changes'; hits = []
class Q(http.server.SimpleHTTPRequestHandler):
    def do_GET(s): hits.append(s.path); super().do_GET()
    def log_message(s, *a): pass
def serve(d):
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=d)); threading.Thread(target=s.serve_forever, daemon=True).start(); return s, f'http://127.0.0.1:{s.server_port}'
def fails(word, f):
    try: f()
    except F.FirmwareError as e: assert word in str(e), e; return
    raise AssertionError('no error: ' + word)
s, base = serve(U)
with tempfile.TemporaryDirectory(dir=C + '/build') as T:
    ix = F.get_index(base); cache = T + '/cache'
    for box in ix['boxes']:                                    # every known box gives exactly the file patch-firmware.py made
        if not {'hadc', 'hads'} & ix['boxes'][box].keys(): fails('not an original', lambda: F.identify(f'{C}/firmware/work/stock/{box}', ix)); print('refused, as it should be:', box); continue
        got = F.identify(f'{C}/firmware/work/stock/{box}', ix); assert {n[:-4] for n in got} == set(ix['boxes'][box])
        for n, e in got.items(): assert open(F.fetch(e, base, cache), 'rb').read() == open(f'{C}/dist/firmware/{box}/{n}', 'rb').read()
        print('ok', box, *got)
    e = got['had.zip']; k = len(hits); F.fetch(e, base, cache); assert len(hits) == k                      # cached: no download
    with open(f"{cache}/{e['asset']}", 'r+b') as f: f.seek(5000); f.write(b'x')
    F.fetch(e, base, cache); assert len(hits) == k + 1 and F.md5(f"{cache}/{e['asset']}") == e['patched_md5']   # damaged cache: again
    card = T + '/card'; shutil.copytree(f'{C}/firmware/work/stock/own-dx5000', card)
    with open(card + '/roms/hadc.zip', 'r+b') as f: f.seek(9); f.write(b'\x01\x02')
    fails('not known yet', lambda: F.identify(card, ix))
    shutil.copy(C + '/dist/firmware/own-dx5000/hadc.zip', card + '/roms/hadc.zip'); fails('already patched', lambda: F.identify(card, ix))
    os.remove(card + '/roms/hadc.zip'); fails('not an original', lambda: F.identify(card, ix))
    bad = T + '/bad'; os.mkdir(bad)
    c = open(f"{U}/{e['change']}", 'rb').read()
    for data in (c[:-7], bytes(len(c)), c + b'x', c[:99] + b'x' + c[100:]):
        open(f"{bad}/{e['change']}", 'wb').write(data); b2 = serve(bad); fails('damaged', lambda: F.fetch(e, b2[1], T + '/c2')); assert not os.listdir(T + '/c2')
    old = open(e['source'], 'rb').read()                       # a bad spot on the original card, seen only while its file is read again
    for data in (old[:5000] + bytes(64) + old[5064:], old[:9 * 10 ** 7], b''):
        open(T + '/src', 'wb').write(data); fails('could not be read correctly', lambda: F.fetch(e | {'source': T + '/src'}, base, T + '/c4')); assert not os.listdir(T + '/c4')
    try: F.fetch(e | {'source': T + '/gone'}, base, T + '/c4'); raise AssertionError
    except FileNotFoundError: assert not os.listdir(T + '/c4')
    du = shutil.disk_usage; shutil.disk_usage = lambda p: du(p)._replace(free=10 ** 8); fails('free space', lambda: F.fetch(e, base, T + '/c4')); shutil.disk_usage = du
    s.shutdown(); s.server_close(); fails('could not be read', lambda: F.fetch(e, base, T + '/c3'))
print('ALL OK')
