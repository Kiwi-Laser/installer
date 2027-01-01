# Kiwilaser Installer: Custom Firmware (CFW) for Pandora Box DX, Saga DX and CX

<p align="center"><img src="art/banner.png" alt="Kiwilaser custom firmware installer for Pandora Box arcade machines" width="820"></p>

*Kiwi Laser is made by a Kiwi who is laser focused on improving Linux Pandora's boxes.*

**New to this? [Step-by-step walkthrough with pictures](WALKTHROUGH.md).**

**Want preview videos in the menu? [Add them with Skraper](SCRAPING.md)** ([Español](SCRAPING.es.md) · [中文](SCRAPING.zh-CN.md) · [Русский](SCRAPING.ru.md)).

**Want to copy games without taking the card out? [Open the card from Windows over your network](NETWORK-FOLDER.md)** ([Español](NETWORK-FOLDER.es.md) · [中文](NETWORK-FOLDER.zh-CN.md) · [Русский](NETWORK-FOLDER.ru.md)).

**Want to play with an Xbox controller? [All buttons and shortcuts](https://github.com/Kiwi-Laser/.github/blob/main/profile/README.md#xbox-controller)** ([Español](https://github.com/Kiwi-Laser/.github/blob/main/profile/README.es.md#xbox-controller) · [中文](https://github.com/Kiwi-Laser/.github/blob/main/profile/README.zh-CN.md#xbox-controller) · [Русский](https://github.com/Kiwi-Laser/.github/blob/main/profile/README.ru.md#xbox-controller)).

**The Kiwilaser Installer puts custom firmware on a new SD card or USB stick for your Linux-based Pandora Box arcade machine (Rockchip RK3128).** You get EmulationStation, RetroArch, MAME 2010 and your own games.
Some call that a Pandora Box jailbreak. The original card is only read, so you can always go back to it.

### [Download for Windows and Linux](https://github.com/Kiwi-Laser/installer/releases)

The newest version is at the top of that page: `Kiwilaser-Installer-Windows.zip` or `Kiwilaser-Installer-Linux.tar.gz`, about 650 MB each. Unpack the whole file into a folder first.

**[Is my box supported?](#supported-pandoras-box-models)** · **[Help test](#testers-wanted)** · **[Measured speed, how to add games, FAQ](https://github.com/Kiwi-Laser)** · **[Ports and emulators](https://github.com/Kiwi-Laser/catalog)** · **[Discord](https://discord.gg/cmaTfVmf9S)**

## Quick start

1. Put your box's original SD card and an empty card or USB stick into a PC. The installer can format the new one for you.
2. Start the installer, choose **Make a new kiwilaser card** and answer a few questions. It copies your games too.
3. Take the original card out of the box, put the kiwilaser card in and switch on. With many games the first start shows a black screen for about a minute, while the menu reads them all.

**Alpha.** For Windows 10 and 11 (a window) and for Linux (in the terminal; 64-bit, Ubuntu 24.04, Debian 13, Fedora 39, Arch/Manjaro or newer). Making a card has worked on a real Windows PC; building recomps there has not been confirmed yet.

> **Good to know before you start (Windows):** building **recomps** needs **WSL**, Microsoft's Linux part of Windows. The installer sets it up for you and tells you
> first what Windows is going to ask. Making a card, ports and updates work without it. [What Windows will ask you, and why](#what-windows-will-ask-you-and-why)

## What the installer does

- asks if you have a CRT TV or 15 kHz monitor. If yes, it installs the CRT versions of RetroArch and MAME 2010. These are **alpha versions, not tested on a real CRT**; testers are welcome.
  Never use a CRT card on a computer monitor. A finished card can be changed to CRT, or back, later
- recognises your box by the checksums of its firmware files. It knows 28 different ones, from the boxes in [the list below](#supported-pandoras-box-models). If it does not know yours, it writes nothing
- copies the games you choose

**The Store**, for a finished card. It shows what is in the [Kiwi Laser Store](https://github.com/Kiwi-Laser/catalog), the versions we consider stable:

- ready-made ports (OpenTyrian, Prince of Persia, DOSBox, Amiberry ...)
- recomps, built from your own ROMs: **Killer Instinct at 60 fps without frameskip**, Killer Instinct 2, CPS-1 and CPS-2
- newer versions of the menu, RetroArch, MAME 2010 and the other emulators. Saves and settings stay, and the last update can be undone
- also for cards that still run Pandory, only in `pandory/` and `roms_pandory/`

The Windows version updates itself (about 2 MB instead of the whole download).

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

The first time, the installer shows these steps and waits for your OK:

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

<a id="which-boxes"></a>

## Supported Pandora's Box models

Shops sell these boxes under many names, often with a game count such as "2800 in 1", "3000 in 1" or "5000 in 1". The name and the count do not tell you for sure what is inside.
**To check yours:** put its SD card into a PC and look in the `roms` folder. `had.zip` together with `hadc.zip` or `hads.zip` means it is the right kind of box.

All of these are Linux boxes with the RK3128 chip whose SD card has `had.zip` and `hadc.zip` (or `hads.zip`) in its `roms` folder.

| Box | Board / firmware date | State |
|---|---|---|
| Pandora Saga DX 5000 |  | **Works** (tested on a real box) |
| Pandora Saga DX Plus (v1) |  | **Should work**, not tested on a real box yet |
| Pandora Saga DX Plus (v2) |  | **Should work**, not tested on a real box yet |
| Pandora Saga DX 2 Plus | RK3128 V1.1 | **Should work**, not tested on a real box yet |
| Pandora Saga DX 516 Vertical |  | **Should work**, not tested on a real box yet |
| Pandora Saga DX Special JAMMA |  | **Should work**, not tested on a real box yet |
| Pandora Box DX (v1, 32 GB), also called DX 1.1 | K6216, April 2020 | **Should work**, not tested on a real box yet. C64 emulator: needs its version of 2026-12-30 or newer, which the Store has |
| Pandora Box DX 1.1 JAMMA |  | **Should work**, not tested on a real box yet |
| Pandora Box DX 1.2 |  | **Should work**, not tested on a real box yet |
| Pandora Box DX 1.3 (32 GB) | K6389, January 2021 | **Should work**, not tested on a real box yet |
| Pandora Box DX 1.3 / King of Air 2 (32 GB) | K6392, January 2021 | **Should work**, not tested on a real box yet |
| Pandora Box DX 1.3 Console Edition ("mini", 32 GB) | April 2021 | **Should work**, not tested on a real box yet |
| Pandora Box DX 1.4 JAMMA (v1, 32 GB) | K6392, July 2021 | **Should work**, not tested on a real box yet |
| Pandora Box DX 1.4 JAMMA (v2) |  | **Should work**, not tested on a real box yet |
| Pandora Box DX 1.4 JAMMA (v3) |  | **Should work**, not tested on a real box yet |
| Pandora Box DX 1.4 (v1) |  | **Should work**, not tested on a real box yet |
| Pandora Box DX 1.4 (v2) |  | **Should work**, not tested on a real box yet |
| Pandora Box EX |  | **Should work**, not tested on a real box yet |
| Pandora Box CX 2800 | K6327, July 2020 | **Should work**, not tested on a real box yet |
| Pandora Box CX 1.2 |  | **Should work**, not tested on a real box yet |

"Should work" means: the installer recognises the files on that box's card and can make a kiwilaser card from them. This was only checked on a PC. Your original card is not changed, so you can always go back.
If you have one of these boxes, please [tell us](https://github.com/Kiwi-Laser/installer/issues) how it went.

The same box can be sold with other firmware. The installer checks your card first: if it does not know the files, it writes nothing and shows a few
lines to send in an [issue](https://github.com/Kiwi-Laser/installer/issues), so the box can be added.

**Not supported**

- Android Pandora boxes, and there are no plans to add them: 3D Saga, Saga EX2, Pandora Games 3D, 3D WiFi, Treasure 3D, Key 7, Heroes 5, Box 9H, 28S
- Linux Pandora boxes with another system: Pandora 5S, 6S, 9, 9D, 11s Pro, 12, X Plus, 60S 3D, Saga 3333, Saga DX 3500, OS Austar L-01

## Testers wanted

Kiwilaser is in **alpha**. One box is confirmed so far, the Pandora Saga DX 5000. Every other model in the table above needs its first tester, and that can be you.

**Most wanted:** any Pandora Box DX, CX or EX, the other Saga DX models, JAMMA boards, a CRT TV or 15 kHz arcade monitor, and anyone who can build recomps on Windows.

1. Make a card with the [installer](https://github.com/Kiwi-Laser/installer/releases). Your original card is only read.
2. Start the box with it. Try the menu, the buttons, the sound and a few games.
3. In the menu press **Start**, choose **SAVE LOG FOR SUPPORT** and wait 10 seconds. Switch off and put the card into your PC.
4. Post your box's name, what worked, what did not, and the file `kiwilaser/es/kiwilaser-report.txt` in an [issue](https://github.com/Kiwi-Laser/installer/issues) or on [Discord](https://discord.gg/cmaTfVmf9S).

The report holds the names of the last games you played and no passwords. Issues are public. "It just works" is a useful report too: it moves your box from "should work" to "works".

## Files

`gui.py` is the window, `install.py` the same in a terminal (the Linux version), `packs.py` the recomps, `updates.py` the store, `wsl.py` the building on Windows, `journal.py` the log and the problem report, `selfupdate.py` how the installer updates itself, [CATALOG.md](CATALOG.md) how to add or update them.
`make-windows.sh` and `make-linux.sh` put the two versions together. The build scripts expect the maintainer's folders (`/opt/pandorydx/ports/cfw`) and the finished
packages of the ports; they do not run from this repository alone.

## License

The installer's own code is licensed under the [GNU General Public License v3.0](LICENSE) (GPL-3.0). The emulators, ports and other third-party software keep their own licenses.
