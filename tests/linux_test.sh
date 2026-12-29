#!/bin/bash
# linux_test.sh: the finished Linux package, unpacked in a path with a space and started the way people start it (no card is written).
C=/opt/pandorydx/ports/cfw; T=$(mktemp -d "$C/build/lx test.XXXXXX"); trap 'rm -rf "$T"' EXIT; fail() { echo "FAIL: $*"; exit 1; }
tar -xzf "$C/dist/installer-linux/Kiwilaser-Installer-Linux.tar.gz" -C "$T" || exit 1; cd "$T/kiwilaser-installer" || exit 1; export KIWILASER_CATALOG= KIWILASER_CACHE="$T/cache"
O=$(./kiwilaser-installer --help 2>&1); echo "$O" | grep -q -- '--store CARD' || fail "help: $O"
O=$(printf '8\n\n' | ./kiwilaser-installer 2>&1); echo "$O" | grep -q '2. Store' && echo "$O" | grep -q 'number from 1 to 7' && echo "$O" | grep -q 'ALPHA' && echo "$O" | grep -q 'Stopped' || fail "menu: $O"
O=$(cd / && "$T/kiwilaser-installer/kiwilaser-installer" --store "$T" 2>&1); echo "$O" | grep -q 'neither a kiwilaser card' || fail "store on a folder that is no card: $O"
mkdir -p "$T/home/Desk top" "$T/home/.config"; echo 'XDG_DESKTOP_DIR="$HOME/Desk top"' > "$T/home/.config/user-dirs.dirs"; O=$(printf '7\n' | HOME="$T/home" XDG_CONFIG_HOME= ./kiwilaser-installer 2>&1); R="$T/home/Desk top/kiwilaser-report.txt"
grep -q 'neither a kiwilaser card' "$R" && grep -q 'OPTIONS: --store' "$R" && echo "$O" | grep -q 'Nothing was sent' && ! grep -q "home/$(id -un)" "$R" || fail "report: $O"
ln -s "$T/kiwilaser-installer/kiwilaser-installer" "$T/link"; "$T/link" --help >/dev/null 2>&1 || fail "started through a link"
find . -name __pycache__ | grep -q . && fail "left files behind"; echo "linux ALL OK"
