#!/bin/bash
# publish-release.sh TAG TITLE NOTES FILE...   Only the owner runs this: it makes a public release of Kiwi-Laser/installer.
# One file at a time, each tried again until GitHub has it whole (size and SHA-256 compared). A file that is there already is not sent again, so after
# any error just start the same command again. The release stays a hidden draft until all files are there.
R=${KIWILASER_REPO:-Kiwi-Laser/installer}; TAG=$1; TITLE=$2; NOTES=$3; shift 3 || { sed -n 2,4p "$0"; exit 1; }
WAIT=${WAIT:-15}; TRIES=${TRIES:-10}
for F in "$NOTES" "$@"; do [ -s "$F" ] || { echo "not there: $F"; exit 1; }; done
draft() { gh api "repos/$R/releases" --jq ".[] | select(.tag_name==\"$TAG\") | .draft" 2>/dev/null | head -n 1; }
there() { gh api "repos/$R/releases" --jq ".[] | select(.tag_name==\"$TAG\") | .assets[] | select(.name==\"${1##*/}\" and .state==\"uploaded\") | \"\\(.size) \\(.digest)\"" 2>/dev/null | head -n 1; }
again() { local N=1; until "$@"; do [ $N -ge $TRIES ] && return 1; N=$((N + 1)); echo "  did not work, try $N of $TRIES in $WAIT s"; sleep $WAIT; done; }
D=$(draft); [ "$D" != false ] || { echo "$TAG is public already."; exit 0; }
new() { gh release create "$TAG" --repo "$R" --draft --title "$TITLE" --notes-file "$NOTES" > /dev/null; [ -n "$(draft)" ]; }
[ -n "$D" ] || again new || { echo "GitHub did not make the draft. Start the same command again."; exit 1; }
send() { gh release upload "$TAG" "$1" --repo "$R" --clobber; [ "$(there "$1")" = "$WANT" ]; }
for F in "$@"; do
    WANT="$(stat -c %s "$F") sha256:$(sha256sum "$F" | cut -d' ' -f1)"
    if [ "$(there "$F")" = "$WANT" ]; then echo "${F##*/}: is there already"; continue; fi
    echo "${F##*/}: $(( $(stat -c %s "$F") / 1000000 )) MB, started $(date +%H:%M)"
    again send "$F" || { echo "FAILED: ${F##*/}. Nothing is public. Start the same command again."; exit 1; }
    echo "${F##*/}: complete, $(date +%H:%M)"
done
public() { gh release edit "$TAG" --repo "$R" --draft=false --latest > /dev/null; [ "$(draft)" = false ]; }
again public || { echo "The files are there, but making it public failed. Start the same command again."; exit 1; }
echo "PUBLIC: https://github.com/$R/releases/tag/$TAG"
