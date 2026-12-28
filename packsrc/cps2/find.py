"""CPS-1 / CPS-2 recomps: which games can be made from the zips in these folders (builder/builder.py and source/games lie beside this file)."""
import importlib.util, os
def find(folders):
    s = importlib.util.spec_from_file_location('cps2_builder', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'builder', 'builder.py')); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    found = {}
    for f in folders:
        for c, w in m.index_roms(f)[0].items(): found.setdefault(c, w)
    ok, key = [], 0
    for g in m.all_games().values():
        miss = [n for n, c in g.files if c not in found]
        if not miss:
            z = sorted({found[c][0] for _, c in g.files})
            ok.append({'id': g.id, 'title': g.name, 'files': z, 'room': 20 * 10**6 + sum(os.path.getsize(x) for x in z), 'script': g.id, 'result': f'cps2/{g.id}/{g.id}'})
        elif all(n.endswith('.key') for n in miss): key += 1
    return ok, [f'{key} more CPS-2 games lack only their small .key file, which newer MAME sets have.'] if key else []
