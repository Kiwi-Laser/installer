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
       These are test versions, not seen on a real CRT yet. Never use that card on a computer monitor.

Windows may say that it does not know the program. Choose "More info", then "Run anyway".
Your original card is only read, never changed. A card is only erased after you typed its name.
Formatting a card needs an administrator: Windows asks for that by itself.

Recomps are built from your own games. For Killer Instinct 1 and 2 add the folder that has MAME's kinst.zip + kinst.chd
and/or kinst2.zip + kinst2.chd. On the box they are in the Ports list; the first 15 seconds of a start are slow.
New recomps and newer versions are fetched by the installer itself: start it again and choose "Add or update recomps".

To update a finished card, choose "Update a card, add ports". It also works for a card that still runs Pandory: then only the folders
pandory and roms_pandory are changed, and it asks first. It shows what is newer than on the card (menu, RetroArch, MAME 2010, other
emulators, ports) and what can be added. Your games, saves and settings stay, and the version before is kept on the card, so you can go back.
Recomps and "build the newest" use WSL, the part of Windows that runs Linux programs. The installer
turns it on when you choose them; Windows may have to restart once. To take the small Linux away
again later, type this in a command window:   wsl --unregister kiwilaser-build

The report of the last run is in  %LOCALAPPDATA%\Kiwilaser\installer.log
