# Packs and the online catalogue

The installer knows no recomp by name. It reads **packs**: the ones it came with, and the ones listed in
[Kiwi-Laser/catalog](https://github.com/Kiwi-Laser/catalog). A pack with a higher version replaces the older one, so new games and
updates need no new installer.

The list (`index.json`) is only believed when `index.sig` matches `catalog.pub`, because packs run programs on people's PCs. Each pack's
SHA-256 is in that signed list.

## Update a pack, or add one

1. Change the pack. The scripts of the built-in ones are in `packsrc/`; `make-packs.sh` puts them together.
2. Give it a higher version (a date, like 20270115): `CPS2_VERSION=20270115 bash make-packs.sh`. `KI_VERSION` is the one for UltraCombo.
3. `python3 publish-catalog.py /path/to/catalog` (a clone of the catalogue). It copies the packs, writes the list and signs it.
4. In the catalogue: `git add -A && git commit && git push`. Installers see it within about 5 minutes.

A new builder pack also needs an entry in `make-packs.sh`.

## A builder pack: `<id>-<version>.tar.gz`

| File | What it does |
|---|---|
| `find/find.py` | `find(folders)` returns `(games, notes)`: what can be made from the user's files. Standard Python only; it also runs on Windows. Only `find/` is unpacked for this. |
| `build.sh ROMS OUT ID,ID` | makes `OUT/pandory/...` and `OUT/roms_pandory/scripts/...`. Runs in Linux (on Windows: in the installer's own Ubuntu, as root). `$TOOLS/<tool>/` holds the compilers it asked for. |

Each game is `{'id', 'title', 'files': [paths], 'room': bytes on the card, 'script': launcher name without .sh, 'result': a file below pandory/ that proves it was built}`.
The installer changes the folder names to `kiwilaser` and `roms_kiwilaser`.

Compilers are "tools" and come with the installer. A tool never changes under its name; a new compiler gets a new name. A pack that asks for a
tool the installer does not have tells the user to get a newer installer.

## A ready port

In the catalogue's folder, put the published zip (with `pandory/` and `roms_pandory/` inside) and list it in `ports.json`:

    [{"id": "mygame", "title": "My Game", "version": 20270115, "file": "ports/mygame.zip"}]

Then run step 3. Files must be under 95 MB.

## Never in a pack

Game data, ROMs, or programs built from a ROM.

## The key

`~/.config/kiwilaser/catalog-key.pem` signs the list. It is on one PC only: keep a copy somewhere safe and never publish it. If it is lost, or
somebody else gets it, a new installer with a new `catalog.pub` is needed.
