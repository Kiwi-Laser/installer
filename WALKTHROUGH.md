# Walkthrough: making and updating a kiwilaser card with the Kiwilaser Installer

Also see the [README](README.md) for what the installer does and which boxes it knows.

For Windows 10 and 11. Your original card is only read, never changed.

## 1. Start the installer

1. Download `Kiwilaser-Installer-Windows.zip` from the installer's releases page.
2. Unpack the whole zip into a folder first (do not run it from inside the zip).
3. Double-click **Kiwilaser Installer**.
4. Windows may say "Windows protected your PC". The installer is new and not signed by a company. Click **More info**, then **Run anyway**.

The first page (see the picture below) has the choices:

![The installer's first page](screenshots/windows-installer-welcome.png)

These are the choices:

- **Make a new kiwilaser card**: from your original card and an empty card or stick.
- **Store**: adds ports and recomps, and gets newer versions, for a card you already have.
- **Add games to a kiwilaser card**, **Build the newest RetroArch**, **Repair a kiwilaser card**, **Normal monitor or CRT TV**.
- **Report a problem** at the bottom left, if something goes wrong.

## 2. Make a new card

1. Put your box's original SD card into the PC, and an empty card or USB stick too.
2. Choose **Make a new kiwilaser card**.
3. Answer the questions: whether the original card was already patched by Pandory, whether you have a CRT TV or a normal monitor, and which games to copy.
4. Choose the original card and the new card in the lists. Only the new card is written.
5. When the installer shows that the card is ready, take the original card out of the PC and put the new card into the box.

Windows only asks for permission when the new card must be formatted first. It asks for `python.exe`, which is part of the installer. Only an administrator may format a card, so click **No** if you don't want that, and nothing is erased.

## 3. Use the Store

Use the Store for a card that is already finished.

1. Put the kiwilaser card into the PC.
2. Choose **Store** on the first page.
3. In the list, choose your card. (The picture below is the list as it was when it was taken: no card was in it.)

![Store: choose the kiwilaser card](screenshots/windows-installer-store-cards.png)

   Choose your card. The installer shows it as a kiwilaser card, with its size and kind.
4. The Store then lists what is new for that card: ports, recomps and newer versions of the menu, RetroArch and MAME 2010. Tick what you want and continue.
5. Saves and settings stay on the card. The last update can be undone.

Ports need nothing extra. Recomps are built on your PC from your own ROMs, and on Windows that needs WSL (Windows Subsystem for Linux). The installer tells you first, and Windows asks once for permission to turn it on.

## 4. If something goes wrong

Click **Report a problem**. It writes `kiwilaser-report.txt` to your desktop and opens the page for problem reports. Drag the file into the page and say what you did. Nothing is sent by itself, and your user name is not in the file.

---

**Not in the pictures yet:** the list of ports and recomps in the Store, and a photo of a box running the menu.
