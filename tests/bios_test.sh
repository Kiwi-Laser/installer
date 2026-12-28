#!/bin/bash
# bios.sh under the DX 5000 firmware's own busybox (qemu), with small stand-in files.
H=$(cd "$(dirname "$0")/.." && pwd); R=/opt/pandorydx/ports/cfw/firmware/work/nand/3f84.root; T=$(mktemp -d /opt/pandorydx/ports/cfw/build/bios.XXXX); trap 'chmod -R u+w $T; rm -rf $T' EXIT
mkdir $T/bin; for c in ls date md5sum sed cat cp mv rm mkdir sync; do printf '#!/bin/bash\necho %s >> %s/calls\nexec /usr/bin/qemu-arm-static -L %s %s/bin/busybox %s "$@"\n' $c $T $R $R $c > $T/bin/$c; done; chmod 755 $T/bin/*
BS=${BS:-$H/card/bios.sh}; K=$T/card; F=0
new() { rm -rf $K; mkdir -p $K/roms $K/kiwilaser_bios; : > $K/kiwilaser_bios/checked; for n in had hadc rade; do head -c 70000 /dev/urandom > $K/kiwilaser_bios/$n.zip; cp $K/kiwilaser_bios/$n.zip $K/roms/; echo "$(md5sum < $K/kiwilaser_bios/$n.zip | cut -d' ' -f1) 70000 $n.zip" >> $K/kiwilaser_bios/md5.txt; echo "$n.zip new" >> $K/kiwilaser_bios/checked; done; }
run() { : > $T/calls; PATH=$T/bin /usr/bin/bash --posix $BS $K > $T/out 2>&1; RC=$?; SUMS=$(grep -c md5sum $T/calls); }
ok() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1 (rc $RC, sums $SUMS)"; cat $T/out; F=1; fi; }
same() { for n in had hadc rade; do cmp -s $K/roms/$n.zip $K/kiwilaser_bios/$n.zip || return 1; done; [ -z "$(ls $K/roms | grep kwnew)" ]; }
new; run; ok "first start reads nothing" '[ $RC = 0 ] && [ $SUMS = 0 ] && same'
run; ok "second start reads nothing" '[ $SUMS = 0 ] && same'
head -c 70000 /dev/urandom > $K/roms/had.zip; touch -d 2020-01-01 $K/roms/had.zip; run; ok "had.zip replaced, same size" 'same && grep -q "had.zip is right again" $T/out'
run; ok "quiet again afterwards" '[ $SUMS = 0 ] && [ ! -s $T/out ]'
rm $K/roms/hadc.zip; run; ok "hadc.zip deleted" 'same'
rm -r $K/roms; run; ok "roms folder deleted" 'same'
touch -d 2021-02-03 $K/roms/rade.zip; run; ok "only the date changed: checked, not copied" '[ $SUMS = 1 ] && [ ! -s $T/out ] && same'
head -c 900 /dev/urandom > $K/roms/had.zip; head -c 30000 $K/kiwilaser_bios/had.zip > $K/roms/had.zip.kwnew; run; ok "leftover of a power cut" 'same'
rm $K/kiwilaser_bios/checked; run; ok "checked list lost" '[ $SUMS = 3 ] && same'
new; run; echo x > $K/roms/had.zip; echo x >> $K/kiwilaser_bios/had.zip; run; ok "damaged master is not used" '[ $RC = 1 ] && [ "$(cat $K/roms/had.zip)" = x ] && grep -q ERROR $T/out'
new; run; echo x > $K/roms/had.zip; chmod -R a-w $K; run; ok "read-only card" '[ $RC = 1 ] && grep -q ERROR $T/out'; chmod -R u+w $K
new; echo short > $K/roms/had.zip; run; ok "wrong size on the first start" 'same'
[ $F = 0 ] && echo "ALL OK"; exit $F
