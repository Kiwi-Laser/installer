#!/bin/bash
# Runs inside the installer's own small Ubuntu (wsl.py). Everything is built in /root (the Windows drive is many times slower) and only the result is copied to Windows.
#   win-build.sh tools | pack PACK.tar.gz OUT ROMS ID,ID [TOOL=FILE ...] | retroarch KIT.tar.gz OUT [builder options]
set -u
export HOME=/root LANG=C.UTF-8 DEBIAN_FRONTEND=noninteractive PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
WHAT="$1"; shift
if [ "$WHAT" = tools ]; then
    apt-get update && apt-get install -y --no-install-recommends build-essential cmake ninja-build python3 libsdl2-dev zlib1g-dev ccache git ca-certificates zip unzip perl autoconf automake libtool pkg-config file patch rsync xz-utils bzip2 curl && apt-get clean && touch /root/tools-ok
    exit
fi
if [ "$WHAT" = pack ]; then
    PACK="$1"; OUT="$2"; ROMS="$3"; IDS="$4"; shift 4; B=/root/out; trap 'rm -rf "$B" /root/work' EXIT; rm -rf "$B" /root/work; mkdir -p "$B" /root/work "$OUT"
    KW_WORK=/root/work bash "$(dirname "$0")/pack-build.sh" "$PACK" "$B" "$ROMS" "$IDS" "$@"; R=$?
    echo "Copying the result to Windows ..."; cp -r "$B/." "$OUT/" || exit 1
    exit $R
fi
KIT="$1"; OUT="$2"; shift 2; K=/root/kit; B=/root/out
trap 'rm -rf "$K" "$B" /root/work' EXIT
rm -rf "$K" "$B" /root/work; mkdir -p "$K" "$B" /root/work "$OUT"
echo "Unpacking the builder ..."; tar -xzf "$KIT" -C "$K" || exit 1
case "$WHAT" in
retroarch) WORK=/root/work OUT="$B" PANDORYDX_ROOT="$K/sdk" bash "$K/builder/pandorydx-build.sh" "$@"; R=$? ;;
*) echo "unknown: $WHAT"; exit 2 ;;
esac
echo "Copying the result to Windows ..."; cp -r "$B/." "$OUT/" || exit 1
exit $R
