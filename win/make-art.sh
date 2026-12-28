#!/bin/bash
# make-art.sh OUTFOLDER: icon, top bar and welcome banner from the user's two pictures (win/art)
set -e; A="$(cd "$(dirname "$0")" && pwd)/art"; O="$1"; L="$A/line.jpeg"; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; mkdir -p "$O"
magick "$L" -crop 262x160+552+254 +repage -level 6%,96% -background black -gravity center -extent 262x262 -resize 256x256 "$T/big.png"        # the bird with the start of its laser
magick "$L" -crop 215x160+556+254 +repage -level 6%,96% -background black -gravity center -extent 215x215 "$T/s.png"                          # tighter and thicker for small sizes
for n in 64:1.5 48:2 32:3 16:4.5; do s=${n%:*}; magick "$T/s.png" -morphology Dilate "Disk:${n#*:}" -resize ${s}x$s "$T/$s.png"; done
r() { magick "$1" \( -size "$2x$2" xc:black -fill white -draw "roundrectangle 0,0,$(($2-1)),$(($2-1)),$(($2/6)),$(($2/6))" \) -alpha off -compose CopyOpacity -composite "$1"; }
for s in 64 48 32 16; do r "$T/$s.png" $s; done; r "$T/big.png" 256
cp "$T/big.png" "$O/icon.png"; magick "$T"/{big,64,48,32,16}.png "$O/icon.ico"
magick "$L" -crop 500x164+552+252 +repage -level 6%,96% -resize x104 "$O/bar.png"; magick "$A/neon.jpeg" -crop 1344x500+0+136 +repage -resize 1640x \( -size 100x1640 gradient:black-white -rotate 90 -crop 1640x100+0+0 +repage -function Polynomial -20,20,0 -clamp -resize "1640x610!" \) -compose Multiply -composite "$O/banner.png"
