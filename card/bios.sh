#!/bin/sh
# bios.sh CARD: keeps the box's files in roms/ as the installer wrote them. The masters are in kiwilaser_bios/ (md5.txt: MD5, size, name).
# boot.sh runs it at every start. A file whose size and date are as last time is not read again, so a normal start costs nothing.
cd "$1" || exit 1
B=kiwilaser_bios; [ -f $B/md5.txt ] || { echo "bios: no $B/md5.txt, nothing checked"; exit 0; }
stamp() { [ -f "$1" ] || { echo missing; return; }; T=$(date -r "$1" +%s 2>/dev/null); set -- $(ls -ln "$1"); echo "$5 $T"; }      # the box has no stat
sum() { set -- $(md5sum "$1" 2>/dev/null); echo "$1"; }
NEW=""; RC=0
while read -r M Z N; do
    case "$N" in had.zip|hadc.zip|hads.zip|rade.zip|rads.zip) ;; *) continue ;; esac
    F=roms/$N; S=$(stamp $F); OLD=$(sed -n "s/^$N //p" $B/checked 2>/dev/null)
    # "new" = the installer has just written this file and read it back
    if [ "$S" = "$OLD" ] || { [ "$OLD" = new ] && [ "${S% *}" = "$Z" ]; }; then NEW="$NEW$N $S
"; continue; fi
    if [ "${S% *}" = "$Z" ] && [ "$(sum $F)" = "$M" ]; then NEW="$NEW$N $S
"; continue; fi
    echo "bios: $F was changed or is gone ($S), putting the kiwilaser file back"
    # cat, not cp: at start-up the hooks put their own cp first in PATH
    mkdir -p roms; rm -f roms/*.kwnew
    if { cat $B/$N > $F.kwnew; } 2>/dev/null && sync && [ "$(sum $F.kwnew)" = "$M" ] && mv -f $F.kwnew $F && sync; then
        echo "bios: $F is right again"; NEW="$NEW$N $(stamp $F)
"
    else rm -f $F.kwnew; echo "bios: ERROR: $F could not be put back (card full or read-only, or $B/$N is damaged)"; RC=1; fi
done < $B/md5.txt
[ "$NEW" = "$(cat $B/checked 2>/dev/null)
" ] || { printf %s "$NEW" > $B/checked.new && mv -f $B/checked.new $B/checked; sync; } 2>/dev/null
exit $RC
