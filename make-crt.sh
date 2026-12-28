#!/bin/bash
# make-crt.sh: dist/installer-crt/ = the files that take the place of the normal ones when the user has a CRT machine: MAME 2010 and RetroArch in their
# CRT versions. Made from the released packages (same names and folders as the base card) and kiwi/bin/{mame_crt,retroarch_crt}. After make-base.sh.
set -e
C=/opt/pandorydx/ports/cfw; P=/opt/pandorydx/ports; O=$C/dist/installer-crt; B=$C/dist/installer-base; T=$C/build/crt-tmp
rm -rf "$O" "$T"; mkdir -p "$T"; unzip -q "$P/mame0139-crt/dist/mame_crt.zip" -d "$T"; unzip -q "$P/retroarch/dist/retroarch-crt-20261228-2/retroarch-crt.zip" -d "$T" -x '*/userdata/*'
python3 "$C/kiwi/rename.py" "$T/mame_crt" "$T/retroarch"
mkdir -p "$O"/kiwilaser/{mame,retroarch} "$O/roms_kiwilaser/scripts"; M="$T/mame_crt/kiwilaser/mame_crt"; R="$T/retroarch/kiwilaser/retroarch"
echo crt > "$O/kiwilaser/screen.txt"      # the card remembers it: launch.sh and the RetroArch update look here
cp "$C/kiwi/bin/mame_crt" "$O/kiwilaser/mame/mame"; cp "$C/kiwi/bin/retroarch_crt" "$O/kiwilaser/retroarch/retroarch"; cp "$M/mame.ini" "$O/kiwilaser/mame/"; cp "$R/debug_run.sh" "$R/debug" "$O/kiwilaser/retroarch/"
cp "$T"/retroarch/roms_kiwilaser/scripts/{retroarch,zzzredirect,zzzredirect_off}.sh "$O/roms_kiwilaser/scripts/"
python3 - "$B" "$O" "$M" "$R" "$T" <<'PY'
import sys
B, O, M, R, T = sys.argv[1:]; rd = lambda p: open(p, encoding='utf-8').read()
def wr(p, s): open(f'{O}/{p}', 'w', encoding='utf-8', newline='\n').write(s)
def one(s, a, b): assert s.count(a) == 1, (s.count(a), a); return s.replace(a, b)
kiwi = lambda s: s.replace('mame_crt', 'mame').replace('roms/mame2010', 'mame2010')      # the same folder and script name as the normal MAME: the menu needs no change
s = kiwi(rd(f'{T}/mame_crt/roms_kiwilaser/scripts/mame_crt.sh')); wr('roms_kiwilaser/scripts/mame.sh', one(s, '#!/bin/sh\n', '#!/bin/sh\n#ES-NAME: MAME 2010 (game list)\n'))
s = kiwi(rd(M + '/README.txt')); wr('kiwilaser/mame/README.txt', one(s, ' It can be installed next to the normal one.', ''))
s = rd(f'{T}/retroarch/roms_kiwilaser/scripts/crt_report.sh'); wr('roms_kiwilaser/scripts/crt_report.sh', one(s, '#!/bin/sh\n', '#!/bin/sh\n#ES-NAME: CRT REPORT (a picture looks wrong)\n'))
s = rd(R + '/README.txt'); i, j = s.index('INSTALL (once)'), s.index('GOOD TO KNOW'); s = s[:i] + s[j:]
i = s.index('  - Back to the normal version:'); j = s.index('\n\n', i); s = s[:i] + '  - Back to the normal version: make the card again with the installer and answer "No" to the CRT question.' + s[j:]
i = s.index('  3. Start "crt_report".'); j = s.index('  4. ', i); s = s[:i] + '  3. Start "CRT REPORT" in the Ports list. It shows nothing; after a few seconds you are back in the menu, and it is done.\n' + s[j:]
wr('kiwilaser/retroarch/README.txt', s)
# the program and the scripts that look for it must use the same text
mark, old = b'Kiwilaser CRT patch', b'Pandory CRT patch'
for f in ('kiwilaser/retroarch/retroarch', 'roms_kiwilaser/scripts/zzzredirect.sh', 'roms_kiwilaser/scripts/zzzredirect_off.sh', 'roms_kiwilaser/scripts/crt_report.sh'): b = open(f'{O}/{f}', 'rb').read(); assert mark in b and old not in b, f
assert mark not in open(B + '/kiwilaser/retroarch/retroarch', 'rb').read()
PY
python3 "$C/kiwi/ra_aspect.py" "$O"      # corrections from tests on the box
chmod 755 "$O"/roms_kiwilaser/scripts/*.sh "$O/kiwilaser/mame/mame" "$O/kiwilaser/retroarch/retroarch" "$O/kiwilaser/retroarch/debug_run.sh"; for S in "$O"/roms_kiwilaser/scripts/*.sh "$O/kiwilaser/retroarch/debug_run.sh"; do sh -n "$S"; done
[ "$(diff "$B/kiwilaser/mame/mame.ini" "$O/kiwilaser/mame/mame.ini" | grep -c '^[<>]')" = 2 ] || { echo "mame.ini: more than multithreading differs"; exit 1; }
BAD=$(cd "$O"; grep -rIi pandory . | grep -viE 'team ?pandory|github\.com/|/opt/pandorydx' || true; find . -name '*.log'); [ -z "$BAD" ] || { echo "NOT CLEAN:"; echo "$BAD" | cut -c1-200; exit 1; }
rm -rf "$T"; (cd "$O" && find . -type f -print0 | sort -z | xargs -0 sha256sum) > "$C/dist/installer-crt.sha256"; du -sh "$O"; cut -c67- "$C/dist/installer-crt.sha256"
