# Kiwilaser Installer (pre-alpha)

*Kiwi Laser is made by a Kiwi who is laser focused on improving Linux Pandora's boxes.*

Makes a kiwilaser card for a Linux-based Pandora box from the box's own SD card. The original card is only read.

**Pre-alpha:** the installer window has been tested on Linux and under Wine, not yet on a real Windows PC.

- asks if the original card was already patched by Pandory, and then takes the untouched files from `pandory_backups/`
- asks if you have a CRT machine and installs the matching versions of RetroArch and MAME 2010
- copies the games you choose
- builds recomps from your own ROMs: CPS-1, CPS-2, Killer Instinct 1 and 2
- from pre-alpha 2: adds ready-made ports (OpenTyrian, Prince of Persia, DOSBox, Amiberry ...)
- from pre-alpha 2: updates a finished card: the menu, RetroArch, MAME 2010, the other emulators and ports. Saves and settings stay, and the last update can be undone
- from pre-alpha 2: updates cards that still run Pandory too (menu, RetroArch, MAME 2010, emulators, ports), only in `pandory/` and `roms_pandory/`
- from pre-alpha 2: updates itself (about 100 KB instead of the whole download)
- gets all that is new from the [catalogue](https://github.com/Kiwi-Laser/catalog), without a new installer

No games are included. The box's firmware files are not included either: the installer holds only the changes and applies them to the files on your card.

## Which boxes

All of these are Linux boxes with the RK3128 chip whose SD card has `had.zip` and `hadc.zip` (or `hads.zip`) in its `roms` folder.

| Box | Board / firmware date | State |
|---|---|---|
| Pandora Saga DX 5000 | | **an earlier build runs on the real box** |
| Pandora Saga DX 2 Plus | RK3128 V1.1 | firmware known, not tried on a box |
| Pandora Saga DX 516 Vertical | | firmware known, not tried on a box |
| Pandora Box DX, first version (32 GB) | K6216, April 2020 | firmware known, not tried on a box. C64 emulator will not start: the box lacks a library |
| Pandora Box DX 1.3 (32 GB) | K6389, January 2021 | firmware known, not tried on a box |
| Pandora Box DX 1.3 / King of Air 2 (32 GB) | K6392, January 2021 | firmware known, not tried on a box |
| Pandora Box DX 1.3 Console Edition ("mini", 32 GB) | April 2021 | firmware known, not tried on a box |
| Pandora Box DX 1.4 JAMMA (32 GB) | K6392, July 2021 | firmware known, not tried on a box |
| Pandora Box CX 2800 | K6327, July 2020 | firmware known, not tried on a box |

"Firmware known" means: the installer recognises the files on that box's card and can make a kiwilaser card from them; this was checked on a PC only.
The same box can be sold with other firmware. The installer checks your card first: if it does not know the files, it writes nothing and shows a few
lines to send in an [issue](https://github.com/Kiwi-Laser/installer/issues), so the box can be added.

**Not supported**

- Android boxes, and there are no plans to add them: 3D Saga, Saga EX2, Pandora Games 3D, 3D WiFi, Treasure 3D, Key 7, Heroes 5, Box 9H, 28S
- Linux boxes with another system: Pandora 5S, 6S, 9, 9D, 11s Pro, 12, X Plus, 60S 3D, Saga 3333, Saga DX 3500, OS Austar L-01

## Files

`gui.py` is the window, `install.py` the same in a terminal, `packs.py` the recomps, `updates.py` the ports and updates, `selfupdate.py` how the installer updates itself, [CATALOG.md](CATALOG.md) how to add or update them.
`make-windows.sh` puts the Windows version together. The build scripts expect the maintainer's folders (`/opt/pandorydx/ports/cfw`) and the finished
packages of the ports; they do not run from this repository alone.
