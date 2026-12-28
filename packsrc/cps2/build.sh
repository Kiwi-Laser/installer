#!/bin/bash
# build.sh ROMS OUT ID,ID: CPS-1 / CPS-2 recomps. TOOLS/cps2-sdk-1/sdk holds the compilers.
K=$(cd "$(dirname "$0")" && pwd); ln -s "$TOOLS/cps2-sdk-1/sdk" "$K/sdk"
# in the installer's own Ubuntu (root) missing tools may be installed without asking; on your own Linux the builder asks first
Y=; [ "$(id -u)" != 0 ] || Y=--yes
PANDORY_WRAPPED=1 exec bash "$K/build-games.sh" "$1" $Y --only "$3" --out "$2"
