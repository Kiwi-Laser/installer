#!/bin/sh
# make-exe.sh OUT.exe: the small start program with its icon (zig from build/win/zigenv)
set -e
H=$(cd "$(dirname "$0")" && pwd); W=/opt/pandorydx/ports/cfw/build/win; T=$(mktemp -d "$W/exe.XXXX"); trap 'rm -rf "$T"' EXIT
bash "$H/make-art.sh" "$T"
printf '1 ICON "icon.ico"\n1 VERSIONINFO\nFILEVERSION 1,0,0,0\nPRODUCTVERSION 1,0,0,0\nBEGIN\nBLOCK "StringFileInfo"\nBEGIN\nBLOCK "040904b0"\nBEGIN\nVALUE "FileDescription", "Kiwilaser Installer"\nVALUE "ProductName", "Kiwilaser"\nEND\nEND\nBLOCK "VarFileInfo"\nBEGIN\nVALUE "Translation", 0x409, 1200\nEND\nEND\n' > "$T/start.rc"; cp "$H/start.c" "$T/"
cd "$T"; "$W/zigenv/bin/python" -m ziglang cc -target x86_64-windows-gnu -municode -Os -s -Wl,--subsystem,windows start.c start.rc -o out.exe; cp out.exe "$1"
