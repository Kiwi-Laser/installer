**English** · [Español](SCRAPING.es.md) · [中文](SCRAPING.zh-CN.md) · [Русский](SCRAPING.ru.md)

# Add preview videos to your Kiwilaser card

The start menu can play a short video of each game while you browse. This guide shows how to download those videos with **Skraper**, a free program, straight into the `movies` folder of your card.

**You need:**

- your finished Kiwilaser card, with your games on it (**not** the original card of the box)
- a Windows PC with internet and a card reader
- free space on the card: a video from Skraper is about 3 MB, so 1000 games need about 3 GB. Step 8 makes them much smaller

In this guide the card is drive `E:`. **Use the letter of your own card.** You can see it in the Windows Explorer.

> [!WARNING]
> **Scrape the games that are on the card, not a copy on your PC.** After scraping, Skraper deletes folders it does not know next to its output folder. If your games are on the PC and the output is `E:\movies`, it can delete game folders from the card. With the games and `movies` on the same card, as in this guide, it leaves them alone.

## Step 1: Get Skraper

1. Make a free account at [screenscraper.fr](https://www.screenscraper.fr). The videos come from there.
2. Download Skraper from [skraper.net](https://www.skraper.net) and unpack it on your PC.
3. Put your Kiwilaser card into the PC.
4. Start **SkraperUI**. Type in your ScreenScraper name and password, click **Validate**, then **Next**.
5. Wait while it loads. This can take a few minutes.

## Step 2: Choose Generic Emulation

![Choose Generic Emulation](screenshots/scraping-01-front-end.png)

1. Click **Generic Emulation**. Do not take Recalbox: it wants extra pictures and writes game lists that Kiwilaser does not need.
2. Click **Next**.

## Step 3: Choose your card

![Choose the card and scan it](screenshots/scraping-02-scan.png)

1. Type the letter of your card, for example `E:\`.
2. Tick **Inspect sub-folders**.
3. Click **Scan**. Skraper finds every system in `roms_kiwilaser` by itself, such as Game Boy and PlayStation. You do not need to add those again. The other folders, such as `roms`, come in step 6.
4. Click **Next**, and **Next** again on the page after it. The main window opens.

## Step 4: Videos only

![Remove the picture and change the manual](screenshots/scraping-03-media-before.png)

1. Click **All systems** on the left, then the **Media** tab.
2. Click **4 Images Mix**.
3. Click the **minus** button. Only **Manual** is left.
4. Click the **left arrow** next to **Media type** once. **Manual** changes to **Normalized video**.

## Step 5: Save into the `movies` folder

![Output folder and tick boxes](screenshots/scraping-04-media-after.png)

1. **Output folder:** delete what is there and type `E:\movies`.
2. **Optimize media storage** must **not** be ticked. If it is, Skraper adds a long code to each file name, and the menu cannot find the video.
3. **Cleanup output folder** must **not** be ticked either.

## Step 6: Add the other game folders

Skraper does not find these folders by itself. Add the ones you have games in:

| Folder on the card | System in Skraper |
|---|---|
| `roms` (arcade games) | MAME |
| `mame2010`, `roms_fba2012`, `roms_mame2003` | MAME |
| `roms_fc` | NES |
| `roms_sfc` | Super Nintendo |
| `roms_md` | Genesis (the Mega Drive) |
| `romsp` | PlayStation |

![Add a system](screenshots/scraping-05-add-system.png)

1. Click the **plus** button at the bottom left.
2. Turn off **Show Categories**, so the list goes from A to Z.
3. Click the system, for example **MAME**.
4. Click **OK**.

![Choose its folder](screenshots/scraping-06-roms-folder.png)

1. Click the **Games & Front-End** tab.
2. **Games/Roms folder:** type the folder, for example `E:\roms`.

Do this again for each folder. The settings from steps 4 and 5 are used for them too.

## Step 7: Start

**First time? Try one small system first.** Click it on the left instead of **All systems**, and look at the result on your box.

![Start](screenshots/scraping-07-start.png)

1. Click **All systems**.
2. Click the **play** button.

With many games this takes a while. ScreenScraper also has a daily limit. If you reach it, go on the next day.

![Finished](screenshots/scraping-08-finished.png)

**Saved Media** shows how many videos were saved. Click the **check mark** at the bottom right to go back.

Now open `movies` on the card. Each video must have the same name as its game:

| Game | Video |
|---|---|
| `roms/kof97.zip` | `movies/kof97.mp4` |
| `roms/sf2.zip` | `movies/sf2.mp4` |

Skraper also leaves a small file ending in `.dat` in each game folder. You can delete it.

## Step 8 (optional): Make the videos smaller (320x240)

**This step is optional. You can skip it and go on to step 9.** Do it only if you want to save space on the card.

The videos are only a preview, so a picture of 320x240 is enough. It takes far less space on the card than the videos Skraper downloads (about 640x480). **Skraper has no setting for the size of a video**, so this step shrinks them after the download. It is optional: skip it if you have plenty of space on the card.

1. Install **FFmpeg**, a free program. Open **Command Prompt** (press the Windows key, type `cmd`, press Enter) and type:

```
winget install Gyan.FFmpeg
```

2. Close the Command Prompt and open a new one. Check that it works: type `ffmpeg -version`. A few lines with the version appear.
3. Make the folder for the small videos. Type (with the letter of your card):

```
mkdir E:\movies320
```

4. Type this as **one line** and press Enter. It makes a 320x240 copy of every video in `E:\movies`, without sound (the menu plays them silent anyway). Pictures that are not 4:3 get black bars, they are not stretched:

```
for %f in (E:\movies\*.mp4) do ffmpeg -n -loglevel error -i "%f" -an -vf "scale=320:240:force_original_aspect_ratio=decrease,pad=320:240:(ow-iw)/2:(oh-ih)/2,format=yuv420p" -c:v libx264 -crf 28 -preset veryfast -movflags +faststart "E:\movies320\%~nxf"
```

5. Wait until the prompt comes back. With many games this takes a long time: leave the PC on. If you stop it, run the same line again: videos that are already done are skipped.
6. Open `E:\movies320`, play one video and check it. If it looks right, **delete the folder `E:\movies` (only the videos of Skraper are in it)** and **rename `E:\movies320` to `movies`**.

Do not leave `movies320` on the card when you start Skraper again: it deletes folders it does not know next to its output folder (see the warning at the top).

Do this after all your Skraper runs. If you scrape more games later, Skraper puts the new full-size videos into `movies` again; shrink those the same way.

## Step 9: Let the menu play the videos in `roms_kiwilaser`

The videos are now on your card. You do not need Skraper any more.

For most folders you are done: the menu plays the videos of `roms`, `roms_fc`, `roms_sfc`, `roms_md`, `romsp`, `mame2010`, `roms_fba2012` and `roms_mame2003` by itself, and those of the **Ports** list, such as SDLPoP. **If you only have games there, go to step 10.**

For the emulator systems in `roms_kiwilaser`, such as Game Boy, the menu has videos **switched off**, even when the video is on the card. You switch them on once for each system. Here is how, with Game Boy Advance as the example:

1. On the card, make a copy of `kiwilaser\es\systems.txt`, so you can go back.
2. Open `systems.txt` with a text editor such as Notepad++.
3. Find the line of the system. It starts with the short name of the system, here `gba`.
4. At the very end of that line, type a space and then `videos=yes`:

```
gba  ; Game Boy Advance ; roms_kiwilaser/gba ; .gba .zip ; retroarch mgba gpsp vba_next ; platform=gba theme=gba videos=yes
```

5. Do the same for each other system you want, for example `gb` (Game Boy) and `gbc` (Game Boy Color). Each has its own line.
6. Save the file.

An update can replace this file. If the videos are gone after an update, do this step again.

## Step 10: Look at it on the box

Eject the card in Windows, put it into the box and switch on. Open a system and stay on a game for a moment. The video starts by itself, without sound.

## If it does not work

| What you see | What to do |
|---|---|
| No videos at all | Is the folder called `movies`, and is it at the top of the card? |
| No videos for one system | Is it in `roms_kiwilaser`? Do step 9 |
| The files have a long code in the name, like `kof97 3F2A….mp4` | **Optimize media storage** was ticked. Turn it off, delete those files and start again |
| A video is not 320x240 | It was added after step 8. Run the line of step 8 again for the new ones |
| No video for one game | ScreenScraper may not have one, or does not know the name of your file |
| No video for a game in a sub-folder | Skraper makes the same sub-folder in `movies`. Move the video out of it, straight into `movies` |
| Console games in `roms` have no video | The MAME system only looks for arcade games |
| The wrong video | Two games on different systems have the same file name and share one video |
| The old video of the box is gone | The new `.mp4` is used before the old `.avi`. Delete the `.mp4` to get the old one back |
| Games in `roms` that are "not found" | Files such as `had.zip`, `rade.zip` and `neogeo.zip` are not games. **Do not delete or rename them** |

Still stuck? Ask on [Discord](https://discord.gg/cmaTfVmf9S).

## When you make a new card later

The installer can copy your videos too. Leave **Also the preview videos of these games** turned on.

## Thanks

To [Skraper](https://www.skraper.net) and [ScreenScraper](https://www.screenscraper.fr), and to Russ of Retro Game Corps, whose Skraper video this guide started from.
