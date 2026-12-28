#!/bin/bash
# pack-build.sh PACK.tar.gz OUT ROMS ID,ID [TOOL=FILE.tar.gz ...]: unpacks a builder pack and its tools and runs the pack's build.sh (CATALOG.md).
# KW_WORK: where to unpack (default OUT).
set -u
PACK=$1; OUT=$2; ROMS=$3; IDS=$4; shift 4
mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd); ROMS=$(cd "$ROMS" && pwd) || exit 1
W=$(mktemp -d "${KW_WORK:-$OUT}/pack-work.XXXXXX") || exit 1; trap 'rm -rf "$W"' EXIT; trap 'exit 1' INT TERM HUP
echo "Unpacking the builder ..."; mkdir "$W/pack" "$W/tools"
tar -xzf "$PACK" -C "$W/pack" || exit 1
for T in "$@"; do mkdir "$W/tools/${T%%=*}" && tar -xzf "${T#*=}" -C "$W/tools/${T%%=*}" || exit 1; done
TOOLS="$W/tools" bash "$W/pack/build.sh" "$ROMS" "$OUT" "$IDS"
