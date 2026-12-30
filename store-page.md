# Kiwi Laser Store: Ports, Emulators and Recomps for Pandora Box Arcade Machines

Free downloads for Linux-based Pandora Box arcade machines (Pandora Box DX, Saga DX, CX): RetroArch, EmulationStation, MAME 2010, DOSBox, Amiga, and native ports such as OutRun, Mario Kart 64, Prince of Persia and Street Fighter III.
Most ports need your own game files. They work with the [Kiwilaser custom firmware](https://github.com/Kiwi-Laser) and on cards that run Pandory. [Is my box supported?](https://github.com/Kiwi-Laser/installer#supported-pandoras-box-models)

These are the versions we consider **stable**. Every file is on this store's own [releases page](https://github.com/Kiwi-Laser/catalog/releases). Newer versions that are still being tested are at [Poligraf](https://github.com/Poligraf/pandorydx-binaries).

**Jump to:** {jump}

## How to get them

- **With the [Kiwilaser Installer](https://github.com/Kiwi-Laser/installer)**: put your finished card into the PC and choose **Store**. It shows what is new for your card, copies what you mark
  and keeps your saves and settings. It works for kiwilaser cards and for cards that still run Pandory.
- **By hand:** unpack the zip and copy its folders `pandory` and `roms_pandory` onto the top level of the card.

No commercial games are included. "What you add" says which files of your own a package needs.

{ports}
## Recomps

Arcade games turned into programs of their own. The installer builds them on your PC from your own ROMs, so there is nothing to download by hand:
choose **Store** and mark them. On Windows this needs WSL, Microsoft's Linux part of Windows; the installer sets it up and tells you first
[what Windows will ask, and why](https://github.com/Kiwi-Laser/installer#what-windows-will-ask-you-and-why). Ports need nothing of the kind.

Measured on a Pandora Saga DX 5000: Killer Instinct 1 and 2 at 59.5 fps on all 24 stages with frameskip off, and 16 of the 96 Capcom games at 59.6 fps with every picture drawn.
The other 80 can be built, but nobody has tried them on a box yet. NBA Jam runs at its own 54.7 fps with every picture drawn (one player); its followers can be built, but are not tried yet. [More measured games](https://github.com/Kiwi-Laser#measured-speed-on-a-real-box)

{recomps}
## Pandory cards

For cards that still run Pandory. A kiwilaser card has its own copies of these, and the Store in the installer updates them too.

{pandory}
---

`index.json` is the list the installer reads, `index.sig` its signature; a list that is not signed is ignored. `files/` holds the recomp builders (scripts and source code).
This page and the list are made by a program: do not edit them by hand. How the store works: [CATALOG.md](https://github.com/Kiwi-Laser/installer/blob/main/CATALOG.md).
