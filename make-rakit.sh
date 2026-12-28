#!/bin/bash
# make-rakit.sh: dist/installer-ra/ = the published RetroArch builder kit with the current builder files and kiwilaser's name. Nothing is uploaded.
set -e
C=/opt/pandorydx/ports/cfw; R=/opt/pandorydx/ports/retroarch; O=$C/dist/installer-ra; T=$O.tmp
rm -rf "$T"; mkdir -p "$T"; tar xzf "$R/dist/kits/retroarch-builder-linux.tar.gz" -C "$T" --strip-components=1
for f in pandorydx-build.sh Makefile.pandorydx cores.txt retroarch-pandorydx-source.patch; do cp "$R/repo/$f" "$T/builder/"; done
rm -rf "$T/builder/core-patches"; cp -r "$R/repo/core-patches" "$T/builder/"
# the names RetroArch shows and the switches our scripts set (same number of lines, so the patch still applies)
sed -i 's/PANDORY_/KIWILASER_/g; s/Pandory DX/Kiwilaser/g; s/\[pandorydx\]/[kiwilaser]/g' "$T/builder/retroarch-pandorydx-source.patch"
# CRT cards: the one CRT patch goes on top of the normal one with the switch --crt (its names changed in the same way)
sed 's/PANDORY_/KIWILASER_/g; s/Pandory DX/Kiwilaser/g; s/\[pandorydx\]/[kiwilaser]/g; s/Pandory CRT patch/Kiwilaser CRT patch/g; s/\[CRT\] Pandory:/[CRT] Kiwilaser:/g' "$R/dist/retroarch-crt-20261228-2/retroarch-pandorydx-crt.patch" > "$T/builder/retroarch-pandorydx-crt.patch"
python3 - "$T/builder/pandorydx-build.sh" <<'P'
import sys
p = sys.argv[1]; s = open(p).read()
for a, b in (('DO_RA=1; DO_CORES=1;', 'CRT=0; DO_RA=1; DO_CORES=1;'), ('\t\t--ra-only) DO_CORES=0 ;;\n', '\t\t--ra-only) DO_CORES=0 ;;\n\t\t--crt) CRT=1 ;;\n'),
             ('\tlocal extra=""\n\tif [ "$HOST_TEST" = 1 ]; then extra="HOST_CHECK=1', """\tif [ "$CRT" = 1 ]; then
\t\tgit -C "$d" apply "$HERE/retroarch-pandorydx-crt.patch" || die "retroarch-pandorydx-crt.patch does not apply to RetroArch $RA_REF (a newer RetroArch moved the code: the patch needs a look)"
\t\tnote "retroarch: applied retroarch-pandorydx-crt.patch (CRT version: TV modes only)"
\tfi
\tlocal extra=""\n\tif [ "$HOST_TEST" = 1 ]; then extra="HOST_CHECK=1""")):
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
# a patch that does not fit a newer RetroArch: RetroArch is left out, the emulators are still built
L = s.split('\n'); n = 0
for i, l in enumerate(L):
    if 'git -C "$d" apply' in l and '|| die "' in l: L[i] = l.replace('|| die "', '|| { note "') + '; return 1; }'; n += 1
assert n == 2, n; s = '\n'.join(L)
open(p, 'w').write(s)
P
rm -f "$T"/Build* "$T/README.txt"; rm -f "$T"/builder/{windows.ps1,windows-run.sh,mac-in-container.sh}; rm -rf "$T/builder/mac"
cp "$C/installer/cores.txt" "$T/builder/cores.txt"; bash -n "$T/builder/pandorydx-build.sh"
rm -rf "$O"; mv "$T" "$O"; du -sh "$O"
