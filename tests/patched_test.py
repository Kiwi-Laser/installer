"""A first card that Pandory patched: the untouched files come from pandory_backups/ (folders, no real card)."""
import os, pathlib, shutil, sys, tempfile
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True; sys.path.insert(0, H); import firmware as F
C = '/opt/pandorydx/ports/cfw'; ix = F.get_index(pathlib.Path(C + '/dist/installer-changes').as_uri()); S = C + '/firmware/work/stock/'; Z = ('had.zip', 'hadc.zip', 'rade.zip')
def no(o, p, w):
    try: F.identify(o, ix, p)
    except F.FirmwareError as e: assert w in str(e), e; print('ok   refused:', str(e).split(chr(10))[0]); return
    raise SystemExit('not refused')
with tempfile.TemporaryDirectory(dir=C + '/build') as T:
    os.makedirs(T + '/roms'); os.makedirs(T + '/pandory_backups')
    for z in Z: os.symlink(f'{S}own-dx5000/roms/{z}', f'{T}/pandory_backups/{z}'); os.symlink(f'{S}saga516/roms/{z}', f'{T}/roms/{z}')      # saga516 = files Pandory patched
    no(T, False, 'Answer Yes'); got = F.identify(T, ix, True); assert set(got) == set(Z) and all('pandory_backups' in e['source'] for e in got.values()); print('ok   taken from the backups')
    shutil.rmtree(T + '/pandory_backups'); no(T, True, 'has no pandory_backups')
print('patched ALL OK')
