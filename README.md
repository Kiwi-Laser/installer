# Kiwilaser Installer (pre-alpha)

Makes a kiwilaser card for a Linux-based Pandora box from the box's own SD card. The original card is only read.

**Pre-alpha:** the installer window has been tested on Linux and under Wine, not yet on a real Windows PC.

- asks if the original card was already patched by Pandory, and then takes the untouched files from `pandory_backups/`
- asks if you have a CRT machine and installs the matching versions of RetroArch and MAME 2010
- copies the games you choose
- builds recomps from your own ROMs: CPS-1, CPS-2, Killer Instinct 1 and 2
- gets new and updated recomps from the [catalogue](https://github.com/Kiwi-Laser/catalog), without a new installer

No games are included. The box's firmware files are not included either: the installer holds only the changes and applies them to the files on your card.

## Files

`gui.py` is the window, `install.py` the same in a terminal, `packs.py` the recomps, [CATALOG.md](CATALOG.md) how to add or update them.
`make-windows.sh` puts the Windows version together. The build scripts expect the maintainer's folders (`/opt/pandorydx/ports/cfw`) and the finished
packages of the ports; they do not run from this repository alone.
