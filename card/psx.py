"""psx.py ES-FOLDER: the box's own PlayStation folder (romsp) in the PlayStation list. BIOS files and the tracks of a .cue are not games."""
import sys
E = sys.argv[1]
def change(f, *ab):
    p = f'{E}/{f}'; s = open(p, encoding='utf-8').read()
    for a, b in ab: assert s.count(a) == 1, (f, a, s.count(a)); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8', newline='\n').write(s)
L = [l for l in open(E + '/systems.txt', encoding='utf-8').read().split('\n') if l.startswith('psx ')]; assert len(L) == 1
BIOS = ','.join(['bios.bin'] + [f'scph{n}.bin' for n in (1000, 1001, 1002, 3000, 5000, 5500, 5501, 5502, 7000, 7001, 7002, 7003, 7501, 7502, 101, 102)] + ['psxonpsp660.bin'])
change('systems.txt', (L[0], L[0] + '\npsx_box       ; PlayStation               ; romsp                          ; .cue .bin .img .mdf .pbp .toc .cbn .m3u .chd .iso ; retroarch pcsx_rearmed                                       ; platform=psx theme=psx into=psx videos=yes skip=' + BIOS))
TRACKS = r'''# romsp: a .cue names its tracks (.bin); only the .cue is a game
TRACKS=""
for F in "$CARD"/romsp/*.cue "$CARD"/romsp/*.CUE; do [ -f "$F" ] || continue
    while IFS= read -r L || [ -n "$L" ]; do case "$L" in *[Ff][Ii][Ll][Ee]*'"'*'"'*) L="${L#*'"'}"; TRACKS="$TRACKS,${L%%'"'*}" ;; esac; done < "$F"
done
'''
W = '# Written for old BusyBox awk too:'
change('mksystems.sh', (W, TRACKS + W), ('-v hide="$HIDE" ', '-v hide="$HIDE" -v tracks="$TRACKS" '),
    ('    if (substr(dir, 1, 3) == "es/")', '    if (dir == "romsp" && tracks != "") skip = skip tracks\n    if (substr(dir, 1, 3) == "es/")'))
P = 'PlayStation                 psx                pcsx_rearmed'
change('README.txt', (P, P + '   (games in the folder romsp are in this list too)'))
