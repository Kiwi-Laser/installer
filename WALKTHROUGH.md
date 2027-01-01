[**English**](WALKTHROUGH.md) · [Español](WALKTHROUGH.es.md) · [中文](WALKTHROUGH.zh-CN.md) · [Русский](WALKTHROUGH.ru.md)

# Kiwilaser Installer: step by step, for Windows

Pandora Box custom firmware (CFW) for DX, Saga DX and CX boxes on Windows: a step-by-step guide with pictures.

This guide is for people who are not used to computers. Take your time. Every step says what you will see, what to click, and what not to do.

**Your original card is only read. It is never changed.** Keep it safe: it is the one that came with your box.

Kiwilaser is in **alpha**. Making a card has worked on a real Windows PC. Building recomps on Windows (see step 9) has not been confirmed on a real Windows PC yet.

---

## What you need

- A Windows 10 or Windows 11 PC.
- Your Pandora box's **original SD card**, and a second SD card or a USB stick with enough room for your games. It may be erased, so use one with nothing on it that you need.
- A card reader for the PC, if the PC has no slot for SD cards.
- A good internet connection for the download.

---

## Step 1: Download and start the installer

1. Open the [installer's download page](https://github.com/Kiwi-Laser/installer/releases/latest).
2. Click **Kiwilaser-Installer-Windows.zip**. It is about 650 MB.
3. When the download is finished, find the file. It is usually in your **Downloads** folder.
4. **Right-click** the zip file and choose **Extract All...**. Click **Extract**.

   Use the whole folder that comes out. Do not run the program from inside the zip file.
5. Open the new folder, and **double-click "Kiwilaser Installer"**.

**If Windows says "Windows protected your PC":** this is normal. The installer is new and not signed by a company, so Windows does not know it yet. Click **More info**, then click **Run anyway**.

---

## Step 2: The first page

![The installer's first page](screenshots/guide-01-first-page.png)

The first page has six big buttons and two small buttons at the bottom left. (The picture is a little older: **Preview videos** is not in it yet.)

| Button | What it is for |
|---|---|
| **Make a new kiwilaser card** | Makes a new card for your box, from your original card. Use this first. |
| **Store** | Adds ports and games, and gets newer versions, for a card you already have. See step 9. |
| **Add games to a kiwilaser card** | Copies more games from your original card onto a card you already made. |
| **Build the newest RetroArch** | Builds the newest RetroArch on this PC. It takes some time. |
| **Repair a kiwilaser card** | For a card that starts the box's old menu again. |
| **Normal monitor or CRT TV** | Changes a finished card between the normal and the CRT (TV) version. |
| **Report a problem** (bottom left) | Makes a file for us if something goes wrong. See step 12. |
| **Preview videos** (bottom left) | Opens the guide for adding preview videos with Skraper. See step 10. |

At the bottom it says: **"Your original card is only read, never changed."**

For a first card, click **Make a new kiwilaser card**.

---

## Step 3: Choose the two cards

![Choose the two cards](screenshots/guide-02-choose-cards.png)

This page has three parts.

**a) "Has your original card already been patched by Pandory?"**
- Choose **No, it is as it came with the box** if your card is the one from the box, unchanged. Most people choose this.
- Choose **Yes** only if someone already put a Pandory program on your card. Then the installer takes the original files from the folder called `pandory_backups` on that card. If that folder is not on the card, the installer tells you so and does not go on.

**b) The ORIGINAL card of your box (only read).**
- Your card is listed here, with its name and size. Click it once to select it (it turns blue).
- If your card does not appear, use the button **My original card is a folder on this PC...** and choose the folder where the copy of the card is.

**c) The NEW card for kiwilaser.**
- Put the second card into the PC and click it in this list.
- **"empty, ready to use"**: the card is empty and has the right format (FAT32). It is used as it is.
- **"will be ERASED first"**: the installer formats this card or stick. **Everything on it will be lost.**
- **"ORIGINAL CARD?"**: this looks like the card that came with your box. Do not choose it here.
- **Check the name and size before you continue.**

When the original card and the new card are selected, click **Next** at the bottom right.

**Never choose your original card as the new card.** Check the name and size of the card you picked.

---

## Step 4: Normal monitor or CRT TV

This page asks: **"Do you have a CRT machine?"**

- **No, a computer monitor (VGA) or an HDMI screen.** Choose this for a normal TV, a monitor, or a screen with an HDMI cable. This is the usual answer.
- **Yes, a CRT TV or a 15 kHz arcade monitor.** This is an old tube TV or an arcade monitor. These versions are **alpha, not tested on a real CRT**. Set the box to 384x224 with the button on its back first. Never use a CRT card on a computer monitor.

Click **Next**.

---

## Step 5: Which games should be copied?

![Which games should be copied](screenshots/guide-04-games.png)

Your games come from your original card. This page lists them by system (for example **Arcade** or **NES / Famicom**).

- Click a line to turn it on or off. A tick means it will be copied.
- The line **"Also the preview videos of these games"** copies the videos too. Turn it off to save space.
- At the bottom you can see **"Chosen: ... files, ... MB"**. Check that the card is big enough for it.

Click **Next**.

---

## Step 6: Which emulators should RetroArch have?

![Which emulators should RetroArch have](screenshots/guide-05-retroarch.png)

RetroArch is the program that plays most of the games. Each emulator in it is called a **core**.

- **All ...**: every emulator. This is already chosen; leave it if you are not sure.
- **The usual ...**: only the emulators for the best-known systems. Takes less space.
- **Only the ones marked here**: pick the emulators yourself, from the list below.
- The numbers and sizes on your screen are different from the picture, which shows a small test version.
- The two check boxes at the bottom update RetroArch and the emulators with newer versions. They take hours, because they are built on this PC. Leave them off for a first card.

Click **Next**.

---

## Step 7: Is this right? (the last check)

![Is this right](screenshots/guide-06-check.png)

This page shows everything that will be done, before anything is written. It says **"Nothing has been written yet."**

Read it:

- **Original card:** the card that is only read.
- **New card:** the card that will be written. **Check the name and size.**
- **Firmware:** shows which firmware files were found.
- **Screen:** normal or CRT.
- **Games:** how many files will be copied.
- **RetroArch:** how many emulators it gets.
- **Space:** how much room is needed, and how much is on the new card.

**If the new card has to be erased, a red line appears at the bottom.** Type the name of the card from the red line into the box next to it (in the picture above it is a test name). Only then does the **Write the card** button turn on.

- If the name does not match, the button stays grey. Nothing is erased.
- No red line? Then the card was empty and nothing has to be erased. You do not need to type anything.
- If you are not sure which card is which, click **Back** and check step 3 again.

When you are sure, click **Write the card**.

---

## Step 8: Writing the card

![Writing the card](screenshots/guide-07-writing.png)

**If the card has to be erased, Windows asks first:** "Do you want to allow this app to make changes to your device?" The app is **python.exe**, unknown publisher. It is a part of the installer, and Windows only lets an administrator format a card. Click **Yes**. If you click **No**, nothing is erased.

The installer now:

1. formats the new card, if it has to be erased,
2. reads the original card (it is only read),
3. writes the new files,
4. reads every file back from the new card to check it.

A progress bar shows how far it has got, and the box below tells you what it is doing. **Do not take out the cards while it works.** It takes a few minutes, depending on how many games you chose.

When it is ready you see **"The kiwilaser card is ready."**

![The card is ready](screenshots/guide-08-done.png)

Then:

1. In Windows, open **File Explorer**, right-click the new card's drive, and click **Eject**. Wait until Windows says it is safe to remove it, then take the card out.
2. Switch the box **off**. Put the **new** kiwilaser card into it, and keep the original card in a safe place. If you made a USB stick, the SD slot of the box must be **empty**: the box looks there first.
3. Switch the box on. The first start with many games can show a black screen for about a minute while the menu reads them all. That is normal.

**Ports and recomps** are not on the card yet. You can add them now or later: see step 9.

---

## Step 9: Add ports and newer versions (Store)

Use the Store for a card you have already made. You can do this any time.

1. Put the kiwilaser card into the PC.
2. Start the installer and click **Store**.
3. Choose the card in the list, then click **Next**.
4. The Store page lists what is in the store, with a box next to each item and its version:
   ![The Store page](screenshots/guide-store-list.png)
   - **Ports**: games and programs that run on the box (for example Prince of Persia or OpenTyrian). Most need your own game files, and the page says which files.
   - **Recomps**: arcade games that are built on this PC from your own ROMs.
   - **On the card**: newer versions of the menu, RetroArch, MAME 2010 and other emulators.
5. Tick what you want, then click **Copy to the card**.

If it says **"Everything on this card is up to date"**, there is nothing new to add.

Your saves and settings stay on the card. The last update can be undone.

**Recomps need WSL.** The first time you build a recomp, Windows asks for permission to turn on "Windows Subsystem for Linux". This is Microsoft's own Linux part of Windows. Click **Yes** if you want recomps. If Windows wants to restart, do that, then start the installer again. Ports do not need WSL.

---

## Step 10: Preview videos in the menu (scraping)

*Do this after the card works. It is optional.*

The start menu can play a short video of each game. Downloading these videos is called scraping. There are two ways:

- **On the box (easiest, from version 2027-01-02):** plug a USB Ethernet adapter with a network cable into the box, then choose **Start > SCRAPER > SCRAPE NOW > START**. The box downloads names, pictures and videos by itself.
- **On a PC:** the free program **Skraper** downloads the videos onto your card.

Full guide with pictures, for both ways: **[Add preview videos](SCRAPING.md)**

---

## Step 11: Copy games over the network

*Optional. Needs the menu EmulationStation v82 or newer and a network adapter in the box.*

Your Windows PC can open the card while it is in the box, and you can copy games to it.

Full guide with pictures: **[Copy games from your Windows PC over the network](NETWORK-FOLDER.md)**

---

## Step 12: If something goes wrong

1. Your original card is safe: the installer only reads it. Put it back into the box, and the box works as before.
2. Click **Report a problem** at the bottom left of the window.
3. The installer writes a file called **kiwilaser-report.txt** on your desktop and opens the page for problem reports in your web browser.
4. Drag that file into the page, and write what you did and what happened.

The file does not contain your user name. Nothing is sent by itself: you see the file first, and you decide. The report page is public, so do not put personal details into it.

---

*Some pictures show test cards. The names and sizes on your screen will be your own cards.*
