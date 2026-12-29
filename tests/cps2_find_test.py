"""What the CPS finder says (the real list of games, stand-in files: nothing is complete)."""
import importlib.util, os, sys, tempfile, zipfile
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); C = '/opt/pandorydx/ports/cfw/dist/installer-cps2'
with tempfile.TemporaryDirectory() as T:
    f = T + '/find'; os.makedirs(f + '/source'); os.symlink(H + '/packsrc/cps2/find.py', f + '/find.py'); os.symlink(C + '/builder', f + '/builder'); os.symlink(C + '/source/games', f + '/source/games')
    os.remove(f + '/find.py'); __import__('shutil').copy(H + '/packsrc/cps2/find.py', f); s = importlib.util.spec_from_file_location('f', f + '/find.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    r = T + '/roms'; os.makedirs(r); assert m.find([r]) == ([], []); [open(f'{r}/{n}', 'wb').write(b'PK\3\4no') for n in ('had.zip', 'ghouls.zip')]
    with zipfile.ZipFile(r + '/ffight.zip', 'w') as z: z.writestr('ff-1.bin', b'x')
    ok, n = m.find([r]); t = '\n'.join(n); assert not ok and 'ghouls.zip could not be read' in t and 'had.zip' not in t and 'Final Fight is not complete: ' in t and "A current MAME's ffight.zip" in t and t.count('not complete') == 1, t; print(t); print('cps2_find ALL OK')
