"""make-known.py ORIGINAL...: writes known-games.txt (zip name, size, system) by really looking into every zip. Only names and sizes, no game data. The cards are only read."""
import os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import games
t = games.known()
for o in sys.argv[1:]:
    for g, l in games.scan(o, print, table={}).items():
        if g not in dict(games.GROUPS): continue
        for r, s in l:
            if r.lower().startswith('roms' + os.sep) and r.count(os.sep) == 1 and r.lower().endswith('.zip'): t[os.path.basename(r), s] = g
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'known-games.txt'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('# games the installer need not open to know their system: size and name of the zip. Made by make-known.py\n')
    for g, _ in games.GROUPS: f.write(f'[{g}]\n'); f.writelines(f'{s} {n}\n' for (n, s), k in sorted(t.items()) if k == g)
