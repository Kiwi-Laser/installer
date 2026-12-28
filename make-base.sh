#!/bin/bash
# make-base.sh: dist/installer-base/ = the kiwilaser card without the box's own files and without devlink (never released). Nothing is uploaded.
set -e
C=/opt/pandorydx/ports/cfw; O=$C/dist/installer-base; H=$C/installer
rm -rf "$O"; cp -a --reflink=auto "$C/dist/kiwilaser" "$O"
rm -rf "$O/kiwilaser/devlink" "$O/roms_kiwilaser/scripts/devlink.sh"; rm -f "$O"/roms/*.zip; mkdir -p "$O/kiwilaser_bios" "$O/roms"
sed -i 's/, devlink//' "$O/kiwilaser/firmware-version.txt"
# plain .nes, not a zip: the stock RetroArch unpacks a zip beside itself and the game was listed twice (seen on the DX 5000)
rm -f "$O"/roms_fc/*.zip; cp "$C"/files/rom/roms_fc/*.nes "$O/roms_fc/"
# the launcher that also lists roms_pandory/scripts (kiwi/both_scripts.py), and its source patch
cat "$C/kiwi/bin/kiwilaser" > "$O/kiwilaser/kiwilaser"; for X in patches licenses; do cp "$C/kiwi/launcher.patch" "$O/kiwilaser/es/$X/dxnative-boothook.patch"; done
cp "$H/card/bios.sh" "$O/kiwilaser/bios.sh"; chmod 755 "$O/kiwilaser/bios.sh"
python3 - "$O/kiwilaser/boot.sh" <<'P'
import sys
p = sys.argv[1]; s = open(p).read(); a = '[ -f es/noboot ] &&'; assert s.count(a) == 1
open(p, 'w').write(s.replace(a, 'sh bios.sh "$(pwd)/.." >> "$L" 2>&1; say "box files checked"\n' + a))
P
python3 "$H/card/psx.py" "$O/kiwilaser/es"; python3 "$H/card/ports.py" "$O/kiwilaser/es"; sh -n "$O/kiwilaser/es/mksystems.sh"
sh -n "$O/kiwilaser/bios.sh"; bash -n "$O/kiwilaser/boot.sh"
BAD=$(cd "$O"; find . \( -iname '*devlink*' -o -name authorized_keys -o -iname '*hostkey*' -o -name '*.log' \); find . -type f -print0 | xargs -0 grep -lIi 'devlink'; find . -type f -print0 | xargs -0 grep -laE 'BEGIN [A-Z ]*PRIVATE KEY' | grep -vE '\.pem$'; find . -regextype posix-extended -regex '.*/(had|hadc|hads|rade|rads)\.zip')
[ -z "$BAD" ] || { echo "NOT CLEAN:"; echo "$BAD"; exit 1; }
(cd "$O" && find . -type f -print0 | sort -z | xargs -0 sha256sum) > "$C/dist/installer-base.sha256"; du -sh "$O"; wc -l < "$C/dist/installer-base.sha256"
