#!/bin/bash
# make-packs.sh: dist/installer-packs/ = the packs and tools that come with the installer (index.json + files/), from the recomp kit (dist/installer-cps2)
# and UltraCombo's published builder. No game data. After a pack changed, give it a new version number here. publish-catalog.py makes the online list.
set -e
C=/opt/pandorydx/ports/cfw; H=$C/installer; K=$C/dist/installer-cps2; U=/opt/pandorydx/ports/ultracombo/dist/UltraCombo-builder-windows.zip
O=$C/dist/installer-packs; T=$C/build/packs-tmp; CPS2=${CPS2_VERSION:-20261230}; KI=${KI_VERSION:-20261230}
# the version since which the built games are the same: raise it only when the games themselves change, the installer then offers to build them again
CPS2_GAMES=${CPS2_GAMES:-20261228}; KI_GAMES=${KI_GAMES:-20261228}
rm -rf "$O" "$T"; mkdir -p "$O/files" "$T"/{cps2/find/source,ki/find,sdk,u,linaro}
# the same content gives the same file, so an unchanged pack keeps its checksum
pack() { (cd "$2" && tar --sort=name --mtime='UTC 2026-01-01' --owner=0 --group=0 --numeric-owner -cf - $3 | { command -v pigz >/dev/null && pigz -n || gzip -n; }) > "$O/files/$1"; }
P=$T/cps2; cp -r "$K/builder" "$K/source" "$K/build-games.sh" "$P/"; cp "$H/packsrc/cps2/build.sh" "$P/"; cp "$H/packsrc/cps2/find.py" "$P/find/"
mkdir "$P/find/builder"; cp "$K/builder/builder.py" "$P/find/builder/"; (cd "$K" && find source/games -name game.cfg -exec cp --parents {} "$P/find/" \;)
find "$P" -name __pycache__ -prune -exec rm -rf {} +
cp -r --reflink=auto "$K/sdk" "$T/sdk/sdk"
unzip -q "$U" UltraCombo-builder/builder/kit.tar.gz -d "$T/u"; tar -xzf "$T/u/UltraCombo-builder/builder/kit.tar.gz" -C "$T/ki"; mv "$T/ki/sdk" "$T/linaro/sdk"
cp "$H/packsrc/ultracombo/build.sh" "$T/ki/"; cp "$H/packsrc/ultracombo/find.py" "$T/ki/find/"
python3 - "$C/kiwi" "$T/ki/package" <<'P'
import os, re, sys; sys.path.insert(0, sys.argv[1]); sys.dont_write_bytecode = True
for d, _, fs in os.walk(sys.argv[2]):
    for f in fs:
        p = os.path.join(d, f); b = open(p, 'rb').read()
        if b[:4] != b'\x7fELF': continue      # the launchers and texts get the new names when the games are built (packs.py)
        def shift(m): s = m[0].replace(b'Pandory DX', b'Kiwilaser'); return s + b'\0' * (len(m[0]) - len(s))
        c = re.sub(rb'Pandory DX[^\0]*\0', shift, b.replace(b'pandorydx', b'kiwilaser').replace(b'-pandory\0', b'-kiwi\0\0\0\0')); assert len(c) == len(b)
        if c != b: open(p, 'r+b').write(c)
P
python3 - "$T" <<'P'
import json, sys
T = sys.argv[1]
for d, i, t, v, tools in (('cps2', 'cps2', 'CPS-1 and CPS-2 recomps', 0, ['cps2-sdk-1']), ('ki', 'ultracombo', 'Killer Instinct 1 and 2 (UltraCombo)', 0, ['linaro-1'])):
    json.dump({'id': i, 'title': t, 'tools': tools}, open(f'{T}/{d}/pack.json', 'w'))
P
pack "cps2-$CPS2.tar.gz" "$T/cps2" "pack.json find builder source build-games.sh build.sh" &
pack "ultracombo-$KI.tar.gz" "$T/ki" "pack.json find source package $([ ! -d "$T/ki/pgo" ] || echo pgo) build.sh" &
pack cps2-sdk-1.tar.gz "$T/sdk" sdk & pack linaro-1.tar.gz "$T/linaro" sdk & wait
python3 - "$O" "$CPS2" "$KI" "$CPS2_GAMES" "$KI_GAMES" <<'P'
import hashlib, json, os, sys
O = sys.argv[1]; cps2, ki, cps2g, kig = map(int, sys.argv[2:])
def e(i, f, **k): p = f'{O}/files/{f}'; return {'id': i, **k, 'url': 'files/' + f, 'sha256': hashlib.file_digest(open(p, 'rb'), 'sha256').hexdigest(), 'size': os.path.getsize(p)}
json.dump({'format': 1, 'tools': [e(t, t + '.tar.gz') for t in ('cps2-sdk-1', 'linaro-1')], 'packs': [
    e('cps2', f'cps2-{cps2}.tar.gz', type='builder', version=cps2, games=cps2g, title='CPS-1 and CPS-2 recomps', tools=['cps2-sdk-1'], about='Capcom arcade games such as Final Fight, 96 in all', needs="your ROM sets as zips (CPS-2 games with their .key file, as in a current MAME)", source='[cps2recomp](https://github.com/Poligraf/cps2recomp), GPL-3.0'),
    e('ultracombo', f'ultracombo-{ki}.tar.gz', type='builder', version=ki, games=kig, title='Killer Instinct 1 and 2 (UltraCombo)', tools=['linaro-1'], about='The two arcade games', needs="MAME's kinst.zip + kinst.chd and/or kinst2.zip + kinst2.chd", source='[UltraCombo](https://github.com/Poligraf/UltraCombo), MIT')]}, open(O + '/index.json', 'w'), indent=1)
P
rm -rf "$T"; du -sh "$O"/files/*
