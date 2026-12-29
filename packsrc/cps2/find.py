"""CPS-1 / CPS-2 recomps: which games can be made from the zips in these folders (builder/builder.py and source/games lie beside this file)."""
import importlib.util, os
BOX = ('had.zip', 'hadc.zip', 'hads.zip', 'rade.zip', 'rads.zip')      # the box's own files are encrypted, not damaged
def find(folders):
    s = importlib.util.spec_from_file_location('cps2_builder', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'builder', 'builder.py')); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    found, notes, near = {}, [], []
    for f in folders:
        have, bad, _ = m.index_roms(f); notes += [f'{os.path.basename(x)} could not be read (a damaged download?).' for x in [x for x in bad if os.path.basename(x).lower() not in BOX][:5]]
        for c, w in have.items(): found.setdefault(c, w)
    ok, key = [], 0; there = {os.path.basename(p).lower() for p, _ in found.values()}      # a set is only spoken of when its zip is there
    for g in m.all_games().values():
        miss = [n for n, c in g.files if c not in found]
        if not miss:
            z = sorted({found[c][0] for _, c in g.files})
            ok.append({'id': g.id, 'title': g.name, 'files': z, 'room': 20 * 10**6 + sum(os.path.getsize(x) for x in z), 'script': g.id, 'result': f'cps2/{g.id}/{g.id}'})
        elif all(n.endswith('.key') for n in miss): key += 1
        elif g.id + '.zip' in there: near.append((len(miss), f"{g.name} is not complete: {', '.join(miss[:3])}{' ...' if miss[3:] else ''} missing. A current MAME's {g.id}.zip has all of it."))
    if key: notes.append(f'{key} more CPS-2 games lack only their small .key file, which newer MAME sets have.')
    near.sort(); return ok, notes + [t for _, t in near[:4]] + [f'{len(near) - 4} more games are not complete.'] * (len(near) > 4)
