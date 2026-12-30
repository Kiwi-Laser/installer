#!/bin/bash
# build.sh ROMS OUT ID,ID: NBA Jam and its followers: the finished program (port/), and for each game the module that is its program translated from the user's own
# ROMs (source/ports/pandory/build_module.sh). TOOLS/cps2-sdk-1/sdk holds the compiler. The modules come from the user's ROMs: they are for the user only.
set -u
K=$(cd "$(dirname "$0")" && pwd); ROMS=$(cd "$1" && pwd) || exit 1; OUT=$2; S=$TOOLS/cps2-sdk-1/sdk; R=1
mkdir "$K/roms" "$K/logs"; python3 -B "$K/find/find.py" "$ROMS" "$K/roms" "$3" || exit 1
for ID in ${3//,/ }; do
    G=${ID%-recomp}; T=$(date +%s); echo "$G: translating the game's program and checking it against the original (2 to 5 minutes) ..."
    if bash "$K/source/ports/pandory/build_module.sh" --roms "$K/roms/$G" --gcc "$S/gcc13" --sdk "$S/pandorydx" --game "$G" --out "$K/work" > "$K/logs/$G.log" 2>&1 && [ -f "$K/work/recomp/$G.so" ]; then
        mkdir -p "$OUT/pandory" "$OUT/roms_pandory/scripts"; [ -d "$OUT/pandory/nbajam" ] || cp -r "$K/port/pandory/nbajam" "$OUT/pandory/"
        mkdir -p "$OUT/pandory/nbajam/recomp"; cp "$K/work/recomp/$G.so" "$OUT/pandory/nbajam/recomp/"; cp "$K/roms/$G/$G.zip" "$OUT/pandory/nbajam/roms/"
        # each game has its own entry in the menu and starts at once
        L=$OUT/roms_pandory/scripts/$G.sh; sed "s|^BIN_NAME=\"NBAJamRecomp\"\$|&; [ \$# -gt 0 ] \\|\\| set -- --game $G|" "$K/port/roms_pandory/scripts/nbajam.sh" > "$L"; chmod 755 "$L"
        grep -q -- "--game $G" "$L" || { echo "$G: the launcher could not be made"; rm -f "$L"; continue; }
        echo "$G: done in $(($(date +%s) - T)) s"; R=0
    else
        mkdir -p "$OUT/logs"; cp "$K/logs/$G.log" "$OUT/logs/nbajam-$G.log"; echo "$G: NOT built. The last lines of its log:"; tail -n 5 "$K/logs/$G.log"
    fi
done
exit $R
