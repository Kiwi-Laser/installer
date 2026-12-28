"""ports.py ES-FOLDER: ports made for the old folder names (pandory/, roms_pandory/scripts/) are in the Ports list too, unchanged."""
import sys
E = sys.argv[1]
def change(f, *ab):
    p = f'{E}/{f}'; s = open(p, encoding='utf-8').read()
    for a, b in ab: assert s.count(a) == 1, (f, a, s.count(a)); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8', newline='\n').write(s)
L = [l for l in open(E + '/systems.txt', encoding='utf-8').read().split('\n') if l.startswith('ports ')]; assert len(L) == 1
# not games: the old front end, the old RetroArch switches and the tools kiwilaser has itself
SKIP = 'EmulationStation.sh,ES_Copy_GameTxt.sh,usb_audio_default.sh,zzzredirect.sh,zzzredirect_off.sh,retroarch.sh'
change('systems.txt', (L[0], L[0] + '\nports_pandory ; Ports and standalone games ; roms_pandory/scripts     ; .sh                                     ; cmd sh %ROM%                                                  ; into=ports videos=yes theme=ports skip=' + SKIP))
change('mksystems.sh', ('''HDR="$(grep -H '^#ES-' "$SCR"/*.sh 2>/dev/null)"''', '''HDR="$(grep -H '^#ES-' "$SCR"/*.sh "$CARD"/roms_pandory/scripts/*.sh 2>/dev/null)"'''),
    ('if (dir == "roms_kiwilaser/scripts" && hide != "")', 'if ((dir == "roms_kiwilaser/scripts" || dir == "roms_pandory/scripts") && hide != "")'))
# a port added to the old folder is noticed at the next start as well
change('es.sh', ('for D in roms_kiwilaser/scripts ', 'for D in roms_kiwilaser/scripts roms_pandory/scripts '),
    ('ls "$CARD/roms_kiwilaser/scripts" 2>&1; grep -H \'^#ES-\' "$CARD"/roms_kiwilaser/scripts/*.sh 2>&1', 'ls "$CARD/roms_kiwilaser/scripts" "$CARD/roms_pandory/scripts" 2>&1; grep -H \'^#ES-\' "$CARD"/roms_kiwilaser/scripts/*.sh "$CARD"/roms_pandory/scripts/*.sh 2>&1'))
