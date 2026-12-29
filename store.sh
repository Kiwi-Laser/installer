#!/bin/bash
# store.sh [--yes] [--stable ID[=RELEASE] ...]: brings the store (github.com/Kiwi-Laser/catalog) up to date. Installers see it within about 5 minutes.
#   store.sh                                          only looks: what would change, and which testing versions are not in the store
#   store.sh --stable openjazz                        puts openjazz's newest release into the store
#   store.sh --stable openjazz=pandorydx-20261222-3   puts this release into the store (also an older one)
# It shows what changes and asks before anything is published; --yes answers that question already (needed where nothing can be typed).
set -e
YES=; if [ "$1" = --yes ]; then YES=1; shift; fi
H=$(cd "$(dirname "$0")" && pwd); D=${KIWILASER_STORE:-$H/../github/catalog}
[ ! -e "$H/.building" ] || { echo "The installer is being changed right now ($(cat "$H/.building")). Nothing was published; try again when that is done."; exit 1; }
cd "$D"; command -v gh >/dev/null || { echo "gh (GitHub's command line program) is needed."; exit 1; }
[ -z "$(git status --porcelain)" ] || { echo "$D has changes that are not published yet:"; git status --short; echo "Publish or undo them first."; exit 1; }
# whatever stops this script: files that were prepared but not published do not stay behind (they are made again each time)
T=$(mktemp -d); trap 'rm -rf "$T"; git reset -q --hard; git clean -qfd' EXIT; trap 'exit 1' INT TERM HUP
git config user.email >/dev/null || { echo "git does not know your name for $D: git config user.name / user.email"; exit 1; }
git pull -q --ff-only
python3 -B "$H/publish-catalog.py" "$D" "$@"
R=Kiwi-Laser/catalog; N=${KIWILASER_NEWREL:-$H/../build/store-releases}; git add -A
if git diff --cached --quiet && [ ! -s "$N/list.txt" ]; then
    [ -z "$(git rev-list '@{u}..')" ] || { git push -q; echo "Published (the list was not sent last time)."; exit 0; }
    echo "The store is up to date."; exit 0
fi
echo; git diff --cached --stat | tail -n 8; echo "$(wc -l < "$N/list.txt") new releases in github.com/$R: $(cut -f3 "$N/list.txt" | tr '\n' '\0' | xargs -0 -r du -Lch | tail -n 1 | cut -f1) to upload."
if [ -n "$YES" ]; then A=yes; else read -r -p "Publish this in the store? (yes/no) " A || { A=; echo; echo "Nobody could answer here. Start it in a terminal, or with --yes."; }; fi
[ "$A" = yes ] || { echo "Nothing was published."; [ $# = 0 ] || echo "(ports.txt keeps the release you named.)"; exit 0; }
# first the files, then the list that names them. When something fails, start it again: what is there already is not made twice.
while IFS=$'\t' read -r TAG TITLE FILE NAME KIND <&3; do
    ln -sf "$FILE" "$T/$NAME"; echo "$TITLE ..."
    if [ "$KIND" = new ]; then gh release create "$TAG" "$T/$NAME" --repo $R --title "$TITLE" --notes-file "$N/$TAG.md" --latest=false >/dev/null
    else gh release upload "$TAG" "$T/$NAME" --repo $R; fi
    rm -f "$T/$NAME"
done 3< "$N/list.txt"
git diff --cached --quiet || git commit -q -m "Store: ${*:-update}"; git push -q; echo "Published."
