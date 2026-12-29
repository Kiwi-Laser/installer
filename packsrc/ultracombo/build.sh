#!/bin/bash
# build.sh ROMS OUT ID,ID: Killer Instinct 1 and 2 (UltraCombo), with its own builder (source, package, pgo); TOOLS/linaro-1/sdk holds the compiler.
# The game files made come from the user's ROMs.
set -u
K=$(cd "$(dirname "$0")" && pwd); ROMS=$(cd "$1" && pwd) || exit 1; OUT=$2
ln -s "$TOOLS/linaro-1/sdk" "$K/sdk"; mkdir "$K/roms"
# the builder looks for kinst.zip + kinst.chd and kinst2.zip + kinst2.chd; the user's files may have other names or be unpacked
python3 -B "$K/find/find.py" "$ROMS" "$K/roms" "$3" || exit 1
bash "$K/source/ports/pandory/builder/build-games.sh" "$K" "$K/roms"; R=$?
[ ! -d "$K/output" ] || cp -r "$K/output/." "$OUT/" || R=1
exit $R
