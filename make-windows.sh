#!/bin/bash
# make-windows.sh: dist/installer-windows/Kiwilaser Installer/ = the installer for Windows, ready to zip. Nothing is uploaded.
# The firmware changes for all known boxes are inside (dist/installer-changes, made by make-changes.py): no download, no key, no complete firmware file.
set -e
C=/opt/pandorydx/ports/cfw; H=$C/installer; D=$C/dist; W=$C/build/win; O="$D/installer-windows/Kiwilaser Installer"; A="$O/app"
rm -rf "$D/installer-windows"; mkdir -p "$A/ra-kit"
cp -r "$W/x/python" "$A/python"; (cd "$A/python"; rm -rf include libs Scripts Lib/{test,ensurepip,idlelib,turtledemo,pydoc_data,lib2to3} Lib/site-packages/* tcl/{nmake,tix*,*.lib,*.sh} DLLs/_test* DLLs/_ctypes_test* ; find . -name __pycache__ -prune -exec rm -rf {} +)
python3 -B "$H/make-parts.py"; cp "$H/catalog.pub" "$H/parts.json" "$H/pack-build.sh" "$A/"; cp "$H"/{journal,selfupdate,updates,cards,wincards,fat32,changes,firmware,games,cores,packs,erase,raupdate,install,wsl,gui}.py "$H/win-build.sh" "$H/known-games.txt" "$H/cores.txt" "$A/"; bash "$H/win/make-art.sh" "$A/art"
cp -r --reflink=auto "$D/installer-base" "$A/base"; cp -r --reflink=auto "$D/installer-crt" "$A/crt"
# the builders travel as one packed file each: Windows cannot hold their links and same-but-for-capitals names
(cd "$D/installer-ra"; tar -I "$(command -v pigz || echo gzip)" -cf "$A/ra-kit/kit.tar.gz" --owner=0 --group=0 builder sdk; mkdir "$A/ra-kit/builder"; cp builder/pandorydx-build.sh "$A/ra-kit/builder/")
cp -r "$D/installer-changes" "$A/changes"
# the packs that come with the installer; newer ones are fetched from the online catalogue
cp -r "$D/installer-packs" "$A/packs"
sh "$H/win/make-exe.sh" "$O/Kiwilaser Installer.exe"; sed 's/$/\r/' "$H/win/README.txt" > "$O/README.txt"
BAD=$(cd "$O"; find . \( -iname '*devlink*' -o -iname '*hostkey*' -o -name authorized_keys -o -name '*.log' \); find . -type l; find . | tr 'A-Z' 'a-z' | sort | uniq -d; find . -regextype posix-extended -iregex '.*/(con|prn|aux|nul|com[0-9]|lpt[0-9])(\.[^/]*)?'; find . -name '*[:*?"<>|\\]*' -o -name '*[. ]' ! -name .)
BAD="$BAD$(cd "$O"; find . -regextype posix-extended -regex '.*/([0-9a-f]{32}-)?(had|hadc|hads|rade|rads)\.zip'; [ ! -f "$H/tests/nokey.py" ] || python3 "$H/tests/nokey.py" "$O")"
[ -z "$BAD" ] || { echo "NOT CLEAN:"; echo "$BAD" | head -20; exit 1; }
L=$(cd "$O"; find . -printf '%P\n' | awk '{ if (length > m) m = length } END { print m }'); echo "longest path inside: $L"; du -sh "$O" "$A"/*
