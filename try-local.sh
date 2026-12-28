#!/bin/sh
# The installer with the change files from this PC (dist/installer-changes).   sh try-local.sh [--repair CARD]
H=$(cd "$(dirname "$0")" && pwd); D=$(cd "$H/../dist" && pwd)
exec python3 "$H/install.py" --base "$D/installer-base" --crt-files "$D/installer-crt" --kit "$D/installer-packs" --ra-kit "$D/installer-ra" --url "file://$D/installer-changes" "$@"
