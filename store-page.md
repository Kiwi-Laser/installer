# Kiwi Laser Store

Ports, emulators and recomps for Linux-based Pandora boxes, in the versions we consider **stable**. Every file is on
this store's own [releases page](https://github.com/Kiwi-Laser/catalog/releases). Newer versions that are still being tested are at [Poligraf](https://github.com/Poligraf/pandorydx-binaries).

**Jump to:** {jump}

## How to get them

- **With the [Kiwilaser Installer](https://github.com/Kiwi-Laser/installer)** (from pre-alpha 2): put your finished card into the PC and choose **Store**. It shows what is new for your card, copies what you mark
  and keeps your saves and settings. It works for kiwilaser cards and for cards that still run Pandory.
- **By hand:** unpack the zip and copy its folders `pandory` and `roms_pandory` onto the top level of the card.

No commercial games are included. "What you add" says which files of your own a package needs.

{ports}
## Recomps

Arcade games turned into programs of their own. The installer builds them on your PC from your own ROMs, so there is nothing to download by hand:
choose **Store** and mark them. On Windows this needs WSL, Microsoft's Linux part of Windows; the installer sets it up and tells you first
[what Windows will ask, and why](https://github.com/Kiwi-Laser/installer#what-windows-will-ask-you-and-why). Ports need nothing of the kind.

{recomps}
## Pandory cards

For cards that still run Pandory. A kiwilaser card has its own copies of these, and the Store in the installer updates them too.

{pandory}
---

`index.json` is the list the installer reads, `index.sig` its signature; a list that is not signed is ignored. `files/` holds the recomp builders (scripts and source code).
This page and the list are made by a program: do not edit them by hand. How the store works: [CATALOG.md](https://github.com/Kiwi-Laser/installer/blob/main/CATALOG.md).
