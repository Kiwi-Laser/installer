# Kiwilaser Installer: Custom Firmware (CFW) for Pandora Box DX, Saga DX and CX

<p align="center"><img src="art/banner.png" alt="Kiwilaser custom firmware installer for Pandora Box arcade machines" width="820"></p>

**The Kiwilaser Installer makes a new SD card or USB stick for your Linux-based Pandora Box arcade machine (Rockchip RK3128).** The new card starts EmulationStation, RetroArch and MAME 2010, with the games from your own card.
Some call that a Pandora Box jailbreak. Your original card is only read, never changed: put it back in, and the box is as before.

### [Download for Windows and Linux](https://github.com/Kiwi-Laser/installer/releases/latest)

**[Is my box supported?](#supported-pandoras-box-models)** · **[Quick start](#quick-start)** · **[Guides](#guides)** · **[Something went wrong?](#something-went-wrong)** · **[Help test](#testers-wanted)** · **[FAQ and measured speed](https://github.com/Kiwi-Laser)** · **[Discord](https://discord.gg/cmaTfVmf9S)**

> **This is an alpha version.** It is confirmed on one box so far, the Pandora Saga DX 5000. Keep your original card safe.

## Quick start

**You need:** the original SD card of your box, a second card or USB stick, and a PC with Windows 10 or 11, or 64-bit Linux (Ubuntu 24.04, Debian 13, Fedora 39, Arch/Manjaro or newer).

1. [Download](https://github.com/Kiwi-Laser/installer/releases/latest) `Kiwilaser-Installer-Windows.zip` or `Kiwilaser-Installer-Linux.tar.gz` (about 650 MB) and unpack the whole file into a folder.
2. Put both cards into the PC and start the installer: a window on Windows, a menu in the terminal on Linux.
3. Choose **Make a new kiwilaser card** and answer a few questions. The installer also copies your games. If the new card has to be formatted, it asks you first.
4. Switch the box off, take the original card out, put the new card in and switch on.

With many games the first start shows a black screen for about a minute, while the menu reads them all.

## Guides

| Guide | | | | |
|---|---|---|---|---|
| **Make the card, step by step** with pictures (Windows) | [English](WALKTHROUGH.md) | [Español](WALKTHROUGH.es.md) | [中文](WALKTHROUGH.zh-CN.md) | [Русский](WALKTHROUGH.ru.md) |
| **Add your own games**: which folder for which system | [English](https://github.com/Kiwi-Laser/.github/blob/main/profile/README.md#how-to-add-games-to-a-pandora-box) | [Español](https://github.com/Kiwi-Laser/.github/blob/main/profile/README.es.md#how-to-add-games-to-a-pandora-box) | [中文](https://github.com/Kiwi-Laser/.github/blob/main/profile/README.zh-CN.md#how-to-add-games-to-a-pandora-box) | [Русский](https://github.com/Kiwi-Laser/.github/blob/main/profile/README.ru.md#how-to-add-games-to-a-pandora-box) |
| **Copy games over the network**, with the card in the box | [English](NETWORK-FOLDER.md) | [Español](NETWORK-FOLDER.es.md) | [中文](NETWORK-FOLDER.zh-CN.md) | [Русский](NETWORK-FOLDER.ru.md) |
| **Preview videos** in the menu | [English](SCRAPING.md) | [Español](SCRAPING.es.md) | [中文](SCRAPING.zh-CN.md) | [Русский](SCRAPING.ru.md) |
| **Buttons and shortcuts** on the cabinet | [English](https://github.com/Kiwi-Laser/.github/blob/main/profile/README.md#controls-no-select-button-or-keyboard-needed) | [Español](https://github.com/Kiwi-Laser/.github/blob/main/profile/README.es.md#controls-no-select-button-or-keyboard-needed) | [中文](https://github.com/Kiwi-Laser/.github/blob/main/profile/README.zh-CN.md#controls-no-select-button-or-keyboard-needed) | [Русский](https://github.com/Kiwi-Laser/.github/blob/main/profile/README.ru.md#controls-no-select-button-or-keyboard-needed) |
| **Xbox controller** | [English](https://github.com/Kiwi-Laser/.github/blob/main/profile/README.md#xbox-controller) | [Español](https://github.com/Kiwi-Laser/.github/blob/main/profile/README.es.md#xbox-controller) | [中文](https://github.com/Kiwi-Laser/.github/blob/main/profile/README.zh-CN.md#xbox-controller) | [Русский](https://github.com/Kiwi-Laser/.github/blob/main/profile/README.ru.md#xbox-controller) |

## What the installer can do

| Choose | What it does |
|---|---|
| **Make a new kiwilaser card** | Makes the card from your original card and copies the games you choose |
| **Store** | Adds ports and recomps to a finished card, and brings newer versions of everything on it |
| **Add games to a kiwilaser card** | Copies more games from your original card |
| **Build the newest RetroArch** | Builds it on your PC |
| **Repair a kiwilaser card** | For a card that starts the box's old menu again |
| **Normal monitor or CRT TV** | Changes a finished card between the two versions |

**The Store** shows what is in the [Kiwi Laser Store](https://github.com/Kiwi-Laser/catalog):

- **Ports**, ready to use: OpenTyrian, Prince of Persia, DOSBox, Amiberry and more. Most need your own game files.
- **Recomps**, arcade games built on your PC from your own ROMs: Killer Instinct 1 and 2, CPS-1 and CPS-2 games and more.
- **Newer versions** of the menu, RetroArch, MAME 2010 and the other emulators. Saves and settings stay, and the last update can be undone.

It also works for cards that still run Pandory. There it changes only the folders `pandory` and `roms_pandory`.

**CRT TVs and 15 kHz monitors:** the CRT versions of RetroArch and MAME 2010 are **not tested on a real CRT yet**. Never use a CRT card on a computer monitor.

**No games and no firmware files of the box are included.** The installer holds only the changes and applies them to the files from your own card. If it does not know your box's files, it writes nothing.

<a id="which-boxes"></a>

## Supported Pandora's Box models

Shops sell these boxes under many names, often with a game count such as "2800 in 1", "3000 in 1" or "5000 in 1". The name and the count do not tell you for sure what is inside.
**To check yours:** put its SD card into a PC and look in the `roms` folder. `had.zip` together with `hadc.zip` or `hads.zip` means it is the right kind of box.

| Box | Board / firmware date | State |
|---|---|---|
| Pandora Saga DX 5000 |  | **Works** (tested on a real box) |
| Pandora Saga DX Plus (v1) |  | Should work |
| Pandora Saga DX Plus (v2) |  | Should work |
| Pandora Saga DX 2 Plus | RK3128 V1.1 | Should work |
| Pandora Saga DX 516 Vertical |  | Should work |
| Pandora Saga DX Special JAMMA |  | Should work |
| Pandora Box DX (v1, 32 GB), also called DX 1.1 | K6216, April 2020 | Should work (see the note on the C64 emulator) |
| Pandora Box DX 1.1 JAMMA |  | Should work |
| Pandora Box DX 1.2 |  | Should work |
| Pandora Box DX 1.3 (32 GB) | K6389, January 2021 | Should work |
| Pandora Box DX 1.3 / King of Air 2 (32 GB) | K6392, January 2021 | Should work |
| Pandora Box DX 1.3 Console Edition ("mini", 32 GB) | April 2021 | Should work |
| Pandora Box DX 1.4 JAMMA (v1, 32 GB) | K6392, July 2021 | Should work |
| Pandora Box DX 1.4 JAMMA (v2) |  | Should work |
| Pandora Box DX 1.4 JAMMA (v3) |  | Should work |
| Pandora Box DX 1.4 (v1) |  | Should work |
| Pandora Box DX 1.4 (v2) |  | Should work |
| Pandora Box EX |  | Should work |
| Pandora Box CX 2800 | K6327, July 2020 | Should work |
| Pandora Box CX 1.2 |  | Should work |

**"Should work"** means: the installer recognises the files on that box's card and can make a kiwilaser card from them. This was only checked on a PC; nobody has tried it on a real box yet. Your original card is not changed, so you can always go back.
If you have one of these boxes, please [tell us](https://github.com/Kiwi-Laser/installer/issues) how it went.

**C64 emulator on the DX 1.1 (K6216):** it needs the emulator's version of 2026-12-30 or newer, which the Store has.

The same box can be sold with other firmware. The installer checks your card first: if it does not know the files, it writes nothing and shows a few
lines to send in an [issue](https://github.com/Kiwi-Laser/installer/issues), so the box can be added.

**Not supported**

- Android Pandora boxes, and there are no plans to add them: 3D Saga, Saga EX2, Pandora Games 3D, 3D WiFi, Treasure 3D, Key 7, Heroes 5, Box 9H, 28S
- Linux Pandora boxes with another system: Pandora 5S, 6S, 9, 9D, 11s Pro, 12, X Plus, 60S 3D, Saga 3333, Saga DX 3500, OS Austar L-01

## What Windows will ask you, and why

The installer never asks for a password and never asks for permission without telling you first. These are all the questions Windows can show:

| When | What you see | What it is for | If you say no |
|---|---|---|---|
| Starting the installer | "Windows protected your PC" (SmartScreen). Choose **More info**, then **Run anyway** | The installer is new and not signed by a company, so Windows does not know it | It does not start |
| Writing a new card that has to be formatted first | "Do you want to allow this app to make changes to your device?" for **python.exe**, unknown publisher. It is the Python inside the installer's folder | Windows only lets an administrator format a card. It happens after you typed the card's name | Nothing is erased |
| Building recomps or the newest RetroArch, **the first time only** | The same question for **Windows Subsystem for Linux** (`wsl.exe`), publisher Microsoft | Turns on WSL, see below. Windows may have to restart afterwards | No games are built. Nothing else changes |

Everything else needs no permission: adding ports, updating a card, copying games, repairing a card.

### Recomps need WSL

Making a card, ports and updates work without it. Recomps (Final Fight, Killer Instinct ...) are built on your PC from your own games. The building tools are Linux programs, and
**WSL, "Windows Subsystem for Linux"**, is Microsoft's own way to run those inside Windows. Building the newest RetroArch needs it too.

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

Click **Report a problem** at the bottom left of the window (Linux: number 7 in the menu). It puts the file `kiwilaser-report.txt` on your desktop and opens the
[page for problem reports](https://github.com/Kiwi-Laser/installer/issues). Drag the file into the page, and write what you did and what happened.

- **Nothing is sent by itself.** You see the file first, and you decide.
- **The page is public.** The file holds what the installer did and told you, its version, the version of Windows or Linux, and the names of folders, games and cards. Your user name is not in it.

## Testers wanted

Kiwilaser is in **alpha**. One box is confirmed so far, the Pandora Saga DX 5000. Every other model in the table above needs its first tester, and that can be you.

**Most wanted:** any Pandora Box DX, CX or EX, the other Saga DX models, JAMMA boards, a CRT TV or 15 kHz arcade monitor, and anyone who can build recomps on Windows.

1. Make a card with the [installer](https://github.com/Kiwi-Laser/installer/releases). Your original card is only read.
2. Start the box with it. Try the menu, the buttons, the sound and a few games.
3. In the menu press **Start**, choose **SAVE LOG FOR SUPPORT** and wait 10 seconds. Switch off and put the card into your PC.
4. Post your box's name, what worked, what did not, and the file `kiwilaser/es/kiwilaser-report.txt` in an [issue](https://github.com/Kiwi-Laser/installer/issues) or on [Discord](https://discord.gg/cmaTfVmf9S).

The report holds the names of the last games you played and no passwords. Issues are public. "It just works" is a useful report too: it moves your box from "should work" to "works".

## For developers

| File | What it is |
|---|---|
| `gui.py`, `install.py` | the window, and the same in a terminal (the Linux version) |
| `packs.py`, `updates.py` | recomps, and the Store |
| `wsl.py` | building on Windows |
| `journal.py` | the log and the problem report |
| `selfupdate.py` | how the installer updates itself |
| `make-windows.sh`, `make-linux.sh` | put the two versions together |
| [CATALOG.md](CATALOG.md) | how recomps and Store packages are made and published |

The build scripts expect the maintainer's folders (`/opt/pandorydx/ports/cfw`) and the finished packages of the ports. They do not run from this repository alone.

## License

The installer's own code is licensed under the [GNU General Public License v3.0](LICENSE) (GPL-3.0). The emulators, ports and other third-party software keep their own licenses.

*Kiwi Laser is made by a Kiwi who is laser focused on improving Linux Pandora's boxes.*
