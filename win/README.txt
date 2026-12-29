Kiwilaser Installer for Windows 10 and 11 (64 bit)

1. Unpack the whole zip file into a folder first.
2. Put the original SD card of your box and an empty card or USB stick into the PC.
3. Double-click "Kiwilaser Installer".

For a new card it first asks if your original card was already patched by Pandory. If so, the untouched files are taken
from the card's pandory_backups folder.

The installer asks if you have a CRT machine (an old tube TV or a 15 kHz arcade monitor). Your answer decides which
versions of MAME 2010 and RetroArch are installed:
  No   a computer monitor (VGA) or an HDMI screen. The normal versions.
  Yes  the CRT versions, every game in its own TV resolution. Set the box to 384x224 with the button on its back first.
       These are ALPHA versions, not tested on a real CRT yet. Never use that card on a computer monitor.
A finished card can be changed later: "Normal monitor or CRT TV" on the first page.

WHAT WINDOWS WILL ASK YOU, AND WHY
The installer never asks for a password, and it tells you first when Windows is going to ask for permission:
  1. At the start: "Windows protected your PC". The installer is new and not signed. Choose "More info", then "Run anyway".
  2. When a card has to be formatted: may "python.exe" (unknown publisher) make changes to your device? It is a part of this
     installer. Windows only lets an administrator format a card. It asks after you typed the card's name. No = nothing is erased.
  3. The first time you build recomps or the newest RetroArch: may "Windows Subsystem for Linux" (Microsoft) make changes to
     your device? That turns on WSL, see below. No = no games are built, nothing else changes.
Ports, updates, copying games and repairing a card need no permission. Your original card is only read, never changed.

STORE: ports, recomps, newer versions
Choose "Store" on the first page and your finished card. It shows what is newer than on the card (menu, RetroArch, MAME 2010, other
emulators, ports) and what can be added. Your games, saves and settings stay, and the version before is kept on the card, so you can
go back. It also works for a card that still runs Pandory: then only the folders pandory and roms_pandory are changed.

RECOMPS NEED WSL
Recomps are arcade games as programs of their own, built on this PC from your own games. The building tools are Linux programs, and
WSL ("Windows Subsystem for Linux") is Microsoft's own way to run those in Windows. The first time, the installer shows these steps
and waits for your OK:
  1. Turn on WSL, if it is not there yet (question 3 above). Windows may have to restart; then start the installer again.
  2. Download a small Ubuntu Linux from ubuntu.com (30 MB), only for this installer. No permission needed.
  3. Install the building tools in it (about 1 GB, some minutes). No permission needed.
To remove it later, type this in a command window:   wsl --unregister kiwilaser-build
For Killer Instinct 1 and 2 choose the folder with MAME's kinst.zip + kinst.chd and/or kinst2.zip + kinst2.chd (a .chd inside a zip
is fine). On the box recomps are in the Ports list; the first 15 seconds of a start of Killer Instinct are slow.

SOMETHING WENT WRONG?
Click "Report a problem" at the bottom of the window. It puts the file kiwilaser-report.txt on your desktop and opens the page for
problem reports. Drag the file into the page and say what happened. Nothing is sent by itself, and your user name is not in the file.
The whole log is in  %LOCALAPPDATA%\Kiwilaser\installer.log
