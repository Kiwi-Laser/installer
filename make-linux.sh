#!/bin/bash
# make-linux.sh: dist/installer-linux/Kiwilaser-Installer-Linux.tar.gz = the installer for Linux, in the terminal. Nothing is uploaded.
# The same files as in the Windows version (make-windows.sh), without its window, Python and small Linux.
set -e
C=/opt/pandorydx/ports/cfw; H=$C/installer; D=$C/dist; T=$C/build/linux-tmp; O=$T/kiwilaser-installer; A=$O/app
rm -rf "$T"; mkdir -p "$A" "$D/installer-linux"; python3 -B "$H/make-parts.py"
cp "$H/linux/kiwilaser-installer" "$H/linux/README.txt" "$O/"; chmod 755 "$O/kiwilaser-installer"
cp "$H/catalog.pub" "$H/parts.json" "$H/pack-build.sh" "$H/known-games.txt" "$H/cores.txt" "$H"/{journal,updates,cards,changes,firmware,games,cores,packs,erase,raupdate,install}.py "$A/"
cp -r --reflink=auto "$D/installer-base" "$A/base"; cp -r --reflink=auto "$D/installer-crt" "$A/crt"; cp -r "$D/installer-changes" "$A/changes"; cp -r --reflink=auto "$D/installer-packs" "$A/packs"
mkdir "$A/ra-kit"; cp -a --reflink=auto "$D/installer-ra/builder" "$D/installer-ra/sdk" "$A/ra-kit/"
BAD=$(cd "$O"; find . \( -iname '*devlink*' -o -iname '*hostkey*' -o -name authorized_keys -o -name '*.log' -o -name __pycache__ \) ! -path '*/include/linux/devlink.h'; find . -xtype l; find . -regextype posix-extended -regex '.*/([0-9a-f]{32}-)?(had|hadc|hads|rade|rads)\.zip'; [ ! -f "$H/tests/nokey.py" ] || python3 "$H/tests/nokey.py" "$O")
[ -z "$BAD" ] || { echo "NOT CLEAN:"; echo "$BAD" | head -20; exit 1; }
tar -C "$T" --owner=0 --group=0 --numeric-owner -I "$(command -v pigz || echo gzip)" -cf "$D/installer-linux/Kiwilaser-Installer-Linux.tar.gz" kiwilaser-installer
rm -rf "$T"; ls -l "$D/installer-linux"
