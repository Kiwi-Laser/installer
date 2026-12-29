# The store: packs, packages and the online catalogue

**Stable only.** Releases under Poligraf are testing versions. The store has the versions that are considered stable: `ports.txt` names one release for each port, and nothing in the
store changes until that line changes. `store.sh` without options only shows what would change and which newer testing versions are not in the store;
`store.sh --stable openjazz` puts openjazz's newest release into the store, `--stable openjazz=pandorydx-20261222-3` that one. It asks before it publishes.
The store has its own copy of every zip, as a release of `Kiwi-Laser/catalog` named `<id>-<version>`: `store.sh` uploads the files first and the list after them. A published file never changes; a new version is a new release.

The installer knows no recomp by name. It reads **packs** (recipes that build a game from the user's files) and **packages** (finished ports and parts): the ones it came with, and the ones listed in
[Kiwi-Laser/catalog](https://github.com/Kiwi-Laser/catalog). A pack with a higher version replaces the older one, so new games and
updates need no new installer.

The list (`index.json`) is only believed when `index.sig` matches `catalog.pub`, because packs run programs on people's PCs. Each pack's
SHA-256 is in that signed list.

## Update a pack, or add one

1. Change the pack. The scripts of the built-in ones are in `packsrc/`; `make-packs.sh` puts them together.
2. Give it a higher version (a date, like 20270115): `CPS2_VERSION=20270115 bash make-packs.sh`. `KI_VERSION` is the one for UltraCombo. Did the built games themselves change?
   Then `CPS2_GAMES=20270115` too: only then the installer offers to build the games on a card again.
3. `bash store.sh`: copies the packs, writes and signs the list and the store's page, shows the changes, asks, and publishes. Installers see it within about 5 minutes.

A new builder pack also needs an entry in `make-packs.sh`.

## A builder pack: `<id>-<version>.tar.gz`

| File | What it does |
|---|---|
| `find/find.py` | `find(folders)` returns `(games, notes)`: what can be made from the user's files, and in `notes` why something nearly usable is not (what is missing, in which file). Recognise files by checksum, not by name, and look into zips. Standard Python only; it also runs on Windows. Only `find/` is unpacked for this. |
| `build.sh ROMS OUT ID,ID` | makes `OUT/pandory/...` and `OUT/roms_pandory/scripts/...`. Runs in Linux (on Windows: in the installer's own Ubuntu, as root). `$TOOLS/<tool>/` holds the compilers it asked for. |

Each game is `{'id', 'title', 'files': [paths], 'room': bytes on the card, 'script': launcher name without .sh, 'result': a file below pandory/ that proves it was built}`.
The installer changes the folder names to `kiwilaser` and `roms_kiwilaser`.

Compilers are "tools" and come with the installer. A tool never changes under its name; a new compiler gets a new name. A pack that asks for a
tool the installer does not have tells the user to get a newer installer.

## Packages: ready ports and parts of the card

A package is finished: nothing is built on the user's PC. The same package goes on a new card and updates an old one. They are the `packages` of
`index.json`.

- **A port** is a release zip (`pandory/` and `roms_pandory/`). `ports.txt` has one line for each, with the
  release that is in the store. Cards with any other release, also a newer testing one, are recognised, and a newer one is never replaced by the store's.
- **A part** is something of kiwilaser itself: the launcher (`start`), the menu, RetroArch, MAME 2010 and the other emulators (`PARTS` in `updates.py`). `make-parts.py` compares
  `dist/installer-base` with `parts.json` and gives a part a new version when its files changed. A newer part goes into the store only when it is named: `store.sh --stable start`
  (remembered in `store-parts.json`); without that, `store.sh` only mentions it. After a new full installer was published: `make-home.py` with its `app` folder, and raise `HOME` and `INSTALLER`.

**Cards that still run Pandory:** the lines below `[pandory]` in `ports.txt` (`"for": "pandory"`) are offered only there, the parts above only on kiwilaser cards, and
the other ports on both. `once` names files that are only written when they are missing: the ES zip brings launchers of other packages along.

What the installer does with them:

- `kiwilaser/packages.json` on the card says what is on it (on a Pandory card: `pandory/kiwilaser-installer/packages.json`). Without that, the version is recognised by the program's checksum (`known`).
- A program that is not in the list may be the user's own build. It is shown, but never marked for updating.
- `.ini`, `.cfg`, `.conf` and `config.xml` files that were changed on the card stay as they are.
- The replaced files go to `previous/<id>/` beside it, so the last update of each package can be undone.
- A port can only write to `pandory/` and `roms_pandory/`, a part only to `kiwilaser/` and `roms_kiwilaser/`.

## The installer itself

Its programs are small, the rest (firmware changes, base card, compilers) is large. A newer version of only the programs is the `app` of `index.json`: installers
offer it on their first page, fetch it and restart with it. To publish one: raise `VERSION` in `packs.py`, write a line in `NEWS` of `publish-catalog.py`, run it, commit, push.
Raise `HOME` there when the programs need something new in the large files; older installers then point to the download page instead.
When its window does not open, the installer in use goes on at once; after two tries that version is not used again.

## Never in a pack

Game data, ROMs, or programs built from a ROM.

## The key

`~/.config/kiwilaser/catalog-key.pem` signs the list. It is on one PC only: keep a copy somewhere safe and never publish it. If it is lost, or
somebody else gets it, a new installer with a new `catalog.pub` is needed.
