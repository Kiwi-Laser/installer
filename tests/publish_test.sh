#!/bin/bash
# publish_test.sh: publish-release.sh with a stand-in for gh (nothing leaves this PC): making the draft fails once, an upload stops, one arrives broken,
# making it public fails twice. The same command, started again, must go on where it stopped.
H=$(cd "$(dirname "$0")/.." && pwd); T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; mkdir "$T/bin" "$T/st"; BAD=0; export S=$T/st PATH=$T/bin:$PATH
echo notes > "$T/notes"; head -c 300000 /dev/urandom > "$T/Win.zip"; head -c 200000 /dev/urandom > "$T/Lin.gz"
cat > "$T/bin/gh" <<'X'
#!/bin/bash
echo "$1 $2" >> $S/calls; n() { c=$(( $(cat $S/$1 2>/dev/null || echo 0) + 1 )); echo $c > $S/$1; echo $c; }
case "$1 $2" in
"api "*) [ -f $S/draft ] || exit 0; case "$4" in *.id*) cat $S/ids 2>/dev/null || echo 1 ;; *assets*) f=$(echo "$4" | sed 's/.*name=="\([^"]*\)" and.*/\1/'); [ ! -f "$S/a-$f" ] || cat "$S/a-$f" ;; *) if [ -f $S/lag ] && [ $(n seen) -le $(cat $S/lag) ]; then exit 0; fi; cat $S/draft ;; esac ;;
"release create") [ $(n create) -ge 2 ] || { echo "HTTP 500"; exit 1; }; echo true > $S/draft ;;
"release upload") b=$(basename "$4"); c=$(n up-$b)
    if [ $b = Win.zip ] && [ $c = 1 ]; then echo "HTTP 408"; exit 1; elif [ $b = Win.zip ] && [ $c = 2 ]; then echo "5 sha256:broken" > "$S/a-$b"
    else echo "$(stat -c %s "$4") sha256:$(sha256sum "$4" | cut -d' ' -f1)" > "$S/a-$b"; fi ;;
"release edit") [ $(n edit) -ge 3 ] || { echo "HTTP 500"; exit 1; }; echo false > $S/draft ;;
esac
X
chmod 755 "$T/bin/gh"; run() { WAIT=0 TRIES=$1 bash "$H/publish-release.sh" t1 Title "$T/notes" "$T/Win.zip" "$T/Lin.gz" > "$T/out" 2>&1; RC=$?; }
is() { [ "$2" = "$3" ] && echo "ok    $1" || { echo "FAIL  $1: '$2', expected '$3'"; BAD=1; }; }
run 2; is "gives up: an error code" "$RC" 1; is "gives up: still a draft" "$(cat $S/draft)" true
run 5; is "same command again: works" "$RC" 0; is "it is public" "$(cat $S/draft)" false; is "the broken file was sent again" "$(cat $S/up-Win.zip)" 3; is "the whole file only once" "$(cat $S/up-Lin.gz)" 1; is "the link is shown" "$(grep -c '^PUBLIC: https' "$T/out")" 1
run 5; is "once more: nothing is sent" "$(grep -c 'release upload' $S/calls)" 4; is "once more: says so" "$(grep -c 'public already' "$T/out")" 1
rm $S/*; echo 3 > $S/lag; echo 1 > $S/create; run 10; is "list is late: works" "$RC" 0; is "list is late: made once" "$(cat $S/create)" 2
printf '1\n2\n' > $S/ids; run 5; is "two releases, one tag: stops" "$RC" 1; is "two releases: says so" "$(grep -c '^STOPPED' "$T/out")" 1
exit $BAD
