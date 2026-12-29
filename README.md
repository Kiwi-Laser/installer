# Kiwilaser Installer (pre-alpha)

*Kiwi Laser is made by a Kiwi who is laser focused on improving Linux Pandora's boxes.*

Makes a kiwilaser card for a Linux-based Pandora box from the box's own SD card. The original card is only read.

**Pre-alpha.** For Windows 10 and 11 (a window) and for Linux (in the terminal). Making a card has worked on a real Windows PC; building recomps there has not been confirmed yet.

> **Good to know before you start (Windows):** building **recomps** needs **WSL**, Microsoft's Linux part of Windows. The installer sets it up for you and tells you
> first what Windows is going to ask. Making a card, ports and updates work without it. [What Windows will ask you, and why](#what-windows-will-ask-you-and-why)

## What it does

- asks if the original card was already patched by Pandory, and then takes the untouched files from `pandory_backups/`
- asks if you have a CRT TV or 15 kHz monitor. If yes, it installs the CRT versions of RetroArch and MAME 2010. These are **alpha versions, not tested on a real CRT**; testers are welcome.
  A finished card can be changed to CRT, or back, later (from pre-alpha 2)
- copies the games you choose

**The Store**, for a finished card (from pre-alpha 2). It shows what is in the [Kiwi Laser Store](https://github.com/Kiwi-Laser/catalog), the versions we consider stable:

- ready-made ports (OpenTyrian, Prince of Persia, DOSBox, Amiberry ...)
- recomps, built from your own ROMs: CPS-1, CPS-2, Killer Instinct 1 and 2
- newer versions of the menu, RetroArch, MAME 2010 and the other emulators. Saves and settings stay, and the last update can be undone
- also for cards that still run Pandory, only in `pandory/` and `roms_pandory/`

The Windows version updates itself (about 100 KB instead of the whole download).

No games are included. The box's firmware files are not included either: the installer holds only the changes and applies them to the files on your card.

## What Windows will ask you, and why

The installer never asks for a password and never asks for permission without telling you first. These are all the questions Windows can show:

| When | What you see | What it is for | If you say no |
|---|---|---|---|
| Starting the installer | "Windows protected your PC" (SmartScreen). Choose **More info**, then **Run anyway** | The installer is new and not signed by a company, so Windows does not know it | It does not start |
| Writing a new card that has to be formatted first | "Do you want to allow this app to make changes to your device?" for **python.exe**, unknown publisher. It is the Python inside the installer's folder | Windows only lets an administrator format a card. It happens after you typed the card's name | Nothing is erased |
| Building recomps or the newest RetroArch, **the first time only** | The same question for **Windows Subsystem for Linux** (`wsl.exe`), publisher Microsoft | Turns on WSL, see below. Windows may have to restart afterwards | No games are built. Nothing else changes |

Everything else needs no permission: adding ports, updating a card, copying games, repairing a card.

### Recomps need WSL

Recomps (Final Fight, Killer Instinct ...) are built on your PC from your own games. The building tools are Linux programs, and
**WSL, "Windows Subsystem for Linux"**, is Microsoft's own way to run those inside Windows. If you do not want recomps, you do not need it.

The first time, the installer shows these steps and waits for your OK (from pre-alpha 2; the first pre-alpha does the same without explaining it first):

1. **Turn on WSL**, if your PC does not have it. This is the one question from Windows in the table above: click **Yes**. If Windows wants to restart, do that,
   start the installer again and choose the same games.
2. **Download a small Ubuntu Linux** (30 MB, from ubuntu.com). It is only for this installer. Other Linuxes in your WSL are not touched. No permission needed.
3. **Install the building tools in it** (about 1 GB from the internet, some minutes). They stay inside that small Linux. No permission needed.

After that, a game takes about 2 minutes on a fast PC and 10 or more on a slow one, without any more questions.

**To remove it all again:** open a command window and type `wsl --unregister kiwilaser-build`, then delete the folder `%LOCALAPPDATA%\Kiwilaser`.
WSL itself can be removed under Settings, Apps, "Windows Subsystem for Linux".

On Linux no WSL is needed: the installer uses your own compiler and shows the command that installs what is missing. It never runs `sudo` for you.

## Something went wrong?

Click **Report a problem** at the bottom of the installer's window (Linux: number 7 in the menu). It puts the file `kiwilaser-report.txt` on your desktop and opens the
[page for problem reports](https://github.com/Kiwi-Laser/installer/issues). Drag the file into the page and say what you did and what happened.

- **Nothing is sent by itself.** You see the file first, and you decide.
- The file says what the installer did and everything it told you, with the version of the installer and of Windows or Linux. **Your user name is not in it**; names of folders, games and cards are. The page is public.
- Pre-alpha 2 without that button: on the first page, click "Update this installer". The older log is in `%LOCALAPPDATA%\Kiwilaser\installer.log`; it can have your user name in folder names, so look through it before you post it.

## Which boxes

All of these are Linux boxes with the RK3128 chip whose SD card has `had.zip` and `hadc.zip` (or `hads.zip`) in its `roms` folder.

| Box | Board / firmware date | State |
|---|---|---|
| Pandora Saga DX 5000 |  | **an earlier build runs on the real box** |
| Pandora Saga DX Plus |  | firmware known, not tried on a box |
| Pandora Saga DX Plus, second version |  | firmware known, not tried on a box (*) |
| Pandora Saga DX 2 Plus | RK3128 V1.1 | firmware known, not tried on a box |
| Pandora Saga DX 516 Vertical |  | firmware known, not tried on a box |
| Pandora Saga DX Special JAMMA |  | firmware known, not tried on a box (*) |
| Pandora Box DX, first version (32 GB), also called DX 1.1 | K6216, April 2020 | firmware known, not tried on a box. C64 emulator will not start: the box lacks a library |
| Pandora Box DX 1.1 JAMMA |  | firmware known, not tried on a box (*) |
| Pandora Box DX 1.2 |  | firmware known, not tried on a box |
| Pandora Box DX 1.3 (32 GB) | K6389, January 2021 | firmware known, not tried on a box |
| Pandora Box DX 1.3 / King of Air 2 (32 GB) | K6392, January 2021 | firmware known, not tried on a box |
| Pandora Box DX 1.3 Console Edition ("mini", 32 GB) | April 2021 | firmware known, not tried on a box |
| Pandora Box DX 1.4 JAMMA (32 GB) | K6392, July 2021 | firmware known, not tried on a box |
| Pandora Box DX 1.4 JAMMA, two more versions |  | firmware known, not tried on a box (*) |
| Pandora Box DX 1.4, another version |  | firmware known, not tried on a box (*) |
| Pandora Box EX |  | firmware known, not tried on a box |
| Pandora Box CX 2800 | K6327, July 2020 | firmware known, not tried on a box |
| Pandora Box CX 1.2 |  | firmware known, not tried on a box (*) |

(*) New since installer version 2026-12-30. If you downloaded pre-alpha 2 before 29 December, 21:00 (New Zealand time), click "Update this installer" on its first page (Windows) or download it again (Linux).
Boxes without a board number are named as Pandory names them. Whether the C64 emulator starts on the ones marked (*) is not known. If you have one of these boxes, please tell us how it went.

"Firmware known" means: the installer recognises the files on that box's card and can make a kiwilaser card from them; this was checked on a PC only.
The same box can be sold with other firmware. The installer checks your card first: if it does not know the files, it writes nothing and shows a few
lines to send in an [issue](https://github.com/Kiwi-Laser/installer/issues), so the box can be added.

**Not supported**

- Android boxes, and there are no plans to add them: 3D Saga, Saga EX2, Pandora Games 3D, 3D WiFi, Treasure 3D, Key 7, Heroes 5, Box 9H, 28S
- Linux boxes with another system: Pandora 5S, 6S, 9, 9D, 11s Pro, 12, X Plus, 60S 3D, Saga 3333, Saga DX 3500, OS Austar L-01

## Files

`gui.py` is the window, `install.py` the same in a terminal (the Linux version), `packs.py` the recomps, `updates.py` the store, `wsl.py` the building on Windows, `journal.py` the log and the problem report, `selfupdate.py` how the installer updates itself, [CATALOG.md](CATALOG.md) how to add or update them.
`make-windows.sh` and `make-linux.sh` put the two versions together. The build scripts expect the maintainer's folders (`/opt/pandorydx/ports/cfw`) and the finished
packages of the ports; they do not run from this repository alone.
