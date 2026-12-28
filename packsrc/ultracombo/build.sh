#!/bin/bash
# build.sh ROMS OUT ID,ID: Killer Instinct 1 and 2 (UltraCombo), with its own builder (source, package, pgo); TOOLS/linaro-1/sdk holds the compiler.
# The game files made come from the user's ROMs.
set -u
K=$(cd "$(dirname "$0")" && pwd); ROMS=$(cd "$1" && pwd) || exit 1; OUT=$2
ln -s "$TOOLS/linaro-1/sdk" "$K/sdk"; mkdir "$K/roms"
# real files under their own names: the builder looks for kinst.chd and kinst2.chd and does not follow links
find -L "$ROMS" -maxdepth 4 -type f \( -iname '*kinst*.chd' -o -iname '*.zip' \) -print0 | while IFS= read -r -d '' F; do
    N=$(basename "$F"); N=${N#[0-9][0-9][0-9][0-9]-}
    case "$N" in *.[cC][hH][dD]) cp -L "$F" "$K/roms/$N" ;; *) ! unzip -Z1 "$F" 2>/dev/null | grep -qxE 'ki-l15d\.u98|ki2-l14\.u98' || cp -L "$F" "$K/roms/$N" ;; esac
done
bash "$K/source/ports/pandory/builder/build-games.sh" "$K" "$K/roms"; R=$?
[ ! -d "$K/output" ] || cp -r "$K/output/." "$OUT/" || R=1
exit $R
