**English** · [Español](NETWORK-FOLDER.es.md) · [中文](NETWORK-FOLDER.zh-CN.md) · [Русский](NETWORK-FOLDER.ru.md)

# Copy games from your Windows PC over the network

Your box can share its card with your PC over your home network. The card then opens in Windows like a USB stick, and you can copy games to it while it stays in the box.

**You need:**

- Windows 10 or 11
- the menu **EmulationStation v82** or newer on the card. To update: put the card into your PC, open the Kiwilaser Installer, choose **Store** and install **EmulationStation, the menu**. This works for cards with Pandory too
- a USB Ethernet adapter with a network cable in the box (best), or a supported USB Wi-Fi stick
- the box and the PC in the **same home network** (the same router)

> [!NOTE]
> Tested on a real Pandora Saga DX 5000 with a Linux PC. Nobody has tried it on a real Windows PC yet. Please tell us on [Discord](https://discord.gg/cmaTfVmf9S) if it works for you.

## Step 1: Share the card on the box

![The start menu with NETWORK FOLDER](screenshots/network-folder-01-menu.png)

1. In the game list press **Start**. The main menu opens.
2. Switch the network on:
   - **Cable:** choose **START NETWORK (USB ETHERNET)** and wait about 20 seconds.
   - **Wi-Fi:** choose **WI-FI (USB STICK)** and connect to your network.
3. In the main menu choose **NETWORK FOLDER**, then **SHARE THE CARD**.

![SHARE THE CARD](screenshots/network-folder-02-share.png)

The box now shows an address, a name and a password. **Leave this on the screen.**

![Address, name and password](screenshots/network-folder-03-address.png)

The pictures show an example. Always use the address and the password from **your own** screen.

## Step 2: Open the card in Windows

1. Press the **Windows key + E**. The File Explorer opens.
2. Click into the address line at the top, delete what is there, and type the address after **WINDOWS:** on the box. For example:

   ```
   \\192.168.1.20\card
   ```

   It starts with **two** backslashes.
3. Press **Enter**. Windows asks for a name and a password.
4. If Windows suggests your own name, click **More choices**, then **Use a different account**.
5. Type the **name** (`arcade`) and the **password** from the box. Tick **Remember my credentials** if you like.

The card opens and you see its folders.

## Step 3: Copy your games

1. Copy each game into the folder for its system. [Which folder for which system?](https://github.com/Kiwi-Laser#how-to-add-games-to-a-pandora-box)
2. Wait until Windows has finished copying.
3. On the box choose **Start > QUIT > RESTART EMULATIONSTATION**. The new games are in the list.

> [!WARNING]
> - **Do not start a game or switch the box off while you copy.** Sharing ends as soon as a game starts.
> - From the PC you can also change and delete the files of the card. Do not touch folders you do not know, and never delete `had.zip`, `hadc.zip`, `hads.zip`, `rade.zip` or `rads.zip` in `roms`: the box needs them to start.

Copying over the network is slow: about 1 MB per second over Wi-Fi in our test. It is good for a few games. For a big collection, put the card into your PC.

## Optional: give the card a drive letter

1. In the File Explorer right-click **This PC**, then **Map network drive**. On Windows 11 it may be under **Show more options**.
2. **Folder:** type the same address, for example `\\192.168.1.20\card`.
3. Tick **Connect using different credentials** and click **Finish**.
4. Type the name and the password from the box.

The drive only works while the card is shared. The box can get another address after a restart: then use the new one.

## If it does not work

| What you see | What to do |
|---|---|
| **NO NETWORK** on the box | Switch the network on first (step 1, number 2) |
| "Windows cannot access ..." | Is **NETWORK FOLDER** still **ON**? It goes off when a game starts. Is it the address that is on the screen now? |
| The same message again | The PC must be in the same network. Guest Wi-Fi and a VPN do not work |
| The password is refused | Type it as shown, in small letters. The name is `arcade` |
| The password is refused again and again | Windows may remember an old one. Open the Windows start menu, type **Credential Manager**, choose **Windows Credentials**, remove the entry with the box's address and try again |
| The box is not under **Network** in Windows | That is normal. Type the address |
| New games are not in the list | **Start > QUIT > RESTART EMULATIONSTATION**. Are they in the right folder? |
| Windows 7 | It cannot open the card, because it does not know the encryption (SMB 3) |

Still stuck? Ask on [Discord](https://discord.gg/cmaTfVmf9S).

## Is it safe?

- Only computers in your own network can open the card, only with the password, and always encrypted.
- It is off until you switch it on, and it goes off when a game starts or when you leave the menu.
- The box makes up the password. It stays the same until you choose **NEW PASSWORD**.
- Logins saved on the card, such as your Wi-Fi password, cannot be seen from the PC.

## Mac and Linux

- **Mac:** in the Finder choose **Go > Connect to Server** and type `smb://192.168.1.20/card`, with the address of your box. Not tested yet.
- **Linux:** type the same address into the file manager.
