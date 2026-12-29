Kiwilaser Installer for Linux (64-bit PC; Ubuntu 24.04, Debian 13, Fedora 39, Arch/Manjaro or newer)

1. Unpack it:             tar -xzf Kiwilaser-Installer-Linux.tar.gz
2. Put the original SD card of your box and an empty card or USB stick into the PC and open both once in the file manager.
3. Start it in a terminal:    cd kiwilaser-installer && ./kiwilaser-installer

It shows a menu: make a new card, Store, add games, build the newest RetroArch, repair a card. Start it as your normal user, not with
sudo. Your original card is only read, never changed. A card is only erased after you typed its name.

For a new card it asks if your original card was already patched by Pandory (then the untouched files are taken from its
pandory_backups folder), if you have a CRT machine (an old tube TV or a 15 kHz arcade monitor), which games to copy and which emulators
RetroArch should have. The CRT versions are ALPHA versions, not tested on a real CRT: never use such a card on a computer monitor.
The menu can change a finished card to CRT, or back.

Store: ports, recomps, and newer versions of everything on the card, from github.com/Kiwi-Laser/catalog. It also works for a card that
still runs Pandory; then only the folders pandory and roms_pandory are changed. Games, saves and settings stay.
Recomps are built from your own arcade games: give it the folder they are in. For Killer Instinct that is MAME's kinst.zip + kinst.chd
and/or kinst2.zip + kinst2.chd. Building needs a compiler; when something is missing, it shows the command that installs it.

Everything can also be given as options:    ./kiwilaser-installer --help

Something went wrong? Choose "Report a problem" in the menu, or:    ./kiwilaser-installer --report
It puts the file kiwilaser-report.txt on your desktop. Nothing is sent by itself, and your user name is not in the file. Please attach it to a
report on https://github.com/Kiwi-Laser/installer/issues. The whole log is ~/.cache/kiwilaser/installer.log.
