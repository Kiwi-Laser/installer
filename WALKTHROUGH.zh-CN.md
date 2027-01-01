[English](WALKTHROUGH.md) · [Español](WALKTHROUGH.es.md) · **中文** · [Русский](WALKTHROUGH.ru.md)

# Kiwilaser 安装程序：Windows 分步指南

如何在 Windows 上为 Pandora 盒子（DX、Saga DX、CX）安装 Kiwilaser 自定义固件（CFW）：带图片的分步指南。

本指南适合不太熟悉电脑的人。请慢慢来。每一步都会说明您会看到什么、该点击什么，以及不要做什么。

**原始卡只会被读取，绝不会被修改。** 请妥善保管：它是随您的盒子一起附带的那张卡。

**关于语言：** 安装程序的按钮和界面是英文的。本指南中，按钮名称保留英文并加粗，方便您与屏幕上的文字一一对应。

Kiwilaser 目前处于 **alpha（测试）阶段**。在真正的 Windows 电脑上制作卡片已经成功。在 Windows 上构建 recomp（重制游戏）尚未在真实的 Windows 电脑上得到确认（见第 9 步）。

---

## 您需要准备的东西

- 一台运行 Windows 10 或 Windows 11 的电脑。
- 您的 Pandora 盒子的 **原始 SD 卡**，以及第二张空白卡或一个 U 盘。制作卡片时 U 盘会被清空，请使用不需要的 U 盘。
- 如果电脑没有 SD 卡插槽，需要一个读卡器。
- 能正常下载文件的网络连接。

---

## 第 1 步：下载并启动安装程序

1. 打开[安装程序的下载页面](https://github.com/Kiwi-Laser/installer/releases/latest)。
2. 点击 **Kiwilaser-Installer-Windows.zip**。文件约 650 MB。
3. 下载完成后找到该文件，通常在 **下载** 文件夹里。
4. **右键点击** zip 文件，选择 **Extract All...**（全部解压缩）。点击 **Extract**（解压缩）。

   请使用解压后得到的完整文件夹。不要直接在 zip 文件内运行程序。
5. 打开新文件夹，**双击 "Kiwilaser Installer"**。

**如果 Windows 显示 "Windows protected your PC"（Windows 已保护您的电脑）：** 这是正常的。安装程序是新的，没有经过公司签名，所以 Windows 还不认识它。点击 **More info**（更多信息），然后点击 **Run anyway**（仍要运行）。

---

## 第 2 步：第一个页面

![安装程序的第一个页面](screenshots/guide-01-first-page.png)

第一个页面有六个大按钮，左下角还有两个小按钮。

| 按钮 | 用途 |
|---|---|
| **Make a new kiwilaser card**（制作新的 kiwilaser 卡） | 用您的原始卡为盒子制作一张新卡。第一次请使用这个。 |
| **Store**（商店） | 为您已有的卡添加游戏和程序，并获取新版本。见第 9 步。 |
| **Add games to a kiwilaser card**（向 kiwilaser 卡添加游戏） | 从原始卡复制更多游戏到您已经制作好的卡上。 |
| **Build the newest RetroArch**（构建最新的 RetroArch） | 在这台电脑上构建最新版的 RetroArch。需要一些时间。 |
| **Repair a kiwilaser card**（修复 kiwilaser 卡） | 用于盒子又开始显示旧菜单的卡。 |
| **Normal monitor or CRT TV**（普通显示器或 CRT 电视） | 在普通版和 CRT（电视）版之间切换已完成的卡。 |
| **Report a problem**（报告问题），左下角 | 出现问题时，生成一个文件发给我们。见第 12 步。 |
| **Preview videos**（左下角） | 打开用 Skraper 添加预览视频的指南。见第 10 步。 |

底部始终显示：**"Your original card is only read, never changed."**（您的原始卡只会被读取，绝不会被修改。）

首次制作时，请点击 **Make a new kiwilaser card**。

---

## 第 3 步：选择两张卡

![选择两张卡](screenshots/guide-02-choose-cards.png)

这个页面分为三个部分。

**a) "Has your original card already been patched by Pandory?"**（您的原始卡是否已被 Pandory 打过补丁？）
- 如果您的卡是盒子原装、没有改动的，请选择 **No, it is as it came with the box**（否，与盒子附带时一样）。大多数人选这个。
- 只有当卡上已经被人安装过 Pandory 程序时，才选择 **Yes**（是）。这时安装程序会从该卡上名为 `pandory_backups` 的文件夹中取出原始文件。如果卡上没有这个文件夹，安装程序会告诉您，并且不会继续。

**b) 盒子的原始卡（只读取）。**
- 您的卡会列在这里，并显示名称和大小。点击一次将其选中（会变成蓝色）。
- 如果您的卡没有出现，请使用 **My original card is a folder on this PC...**（原始卡是这台电脑上的一个文件夹）按钮，选择存放卡内容副本的文件夹。

**c) kiwilaser 的新卡。**
- 把第二张卡插入电脑，并在此列表中点击它。
- 空卡会显示 **"empty, ready to use"**（空的，可直接使用）；U 盘会显示 **"will be ERASED first"**（将先被清空）。
- **继续之前请检查名称和大小。** 写入时，新卡上的所有内容都会被清空。

选中原始卡和新卡后，点击右下角的 **Next**（下一步）。

**绝对不要把原始卡选作新卡。** 请检查您所选卡的名称和大小。

---

## 第 4 步：普通显示器还是 CRT 电视

此页面询问：**"Do you have a CRT machine?"**（您有 CRT 设备吗？）

- **No, a computer monitor (VGA) or an HDMI screen**（否，电脑显示器（VGA）或 HDMI 屏幕）。普通电视、显示器或使用 HDMI 线的屏幕请选这个。这是最常见的答案。
- **Yes, a CRT TV or a 15 kHz arcade monitor**（是，CRT 电视或 15 kHz 街机显示器）。这是老式显像管电视或街机显示器。这些版本是 **alpha 版，尚未在真正的 CRT 上测试**。请先用盒子背面的按钮把盒子设为 384x224。绝不要把 CRT 卡用在电脑显示器上。

点击 **Next**。

---

## 第 5 步：哪些游戏要复制？

![哪些游戏要复制](screenshots/guide-04-games.png)

您的游戏来自原始卡。此页面按系统列出它们（例如 **Arcade**（街机）或 **NES / Famicom**（红白机））。

- 点击某一行可以开启或关闭它。打勾表示会被复制。
- **"Also the preview videos of these games"**（同时复制这些游戏的预览视频）这一行会一并复制视频。想节省空间可以关闭它。
- 底部显示 **"Chosen: ... files, ... MB"**（已选：... 个文件，... MB）。请确认卡的容量足够。

点击 **Next**。

---

## 第 6 步：RetroArch 应该包含哪些模拟器？

![RetroArch 应该包含哪些模拟器](screenshots/guide-05-retroarch.png)

RetroArch 是播放大多数游戏的程序。其中的每个模拟器都称为 **core**（核心）。

- **All 5 (30 MB)**（全部 5 个，30 MB）或 **The usual 5**（常用的 5 个）：最简单的选择。不确定时请选这两个之一。
- **Only the ones marked here**（只要这里标记的）：从列表中自己选择模拟器。
- 底部两个复选框用于把 RetroArch 和模拟器更新到较新的版本。它们需要几个小时，因为是在这台电脑上构建的。第一次制作卡片时请保持关闭。

点击 **Next**。

---

## 第 7 步：这样对吗？（最后检查）

![这样对吗](screenshots/guide-06-check.png)

此页面显示所有将要执行的操作，写入前都会先显示。页面上写着 **"Nothing has been written yet."**（尚未写入任何内容。）

请仔细阅读：

- **Original card**（原始卡）：只会被读取的卡。
- **New card**（新卡）：将被清空并写入的卡。**请检查名称和大小。**
- **Firmware**（固件）：显示找到了哪些固件文件。
- **Screen**（屏幕）：普通或 CRT。
- **Games**（游戏）：将复制多少个文件。
- **Space**（空间）：需要多少空间，以及新卡上有多少可用空间。

**要允许清空，您必须输入新卡的名称**，请在底部的方框中，按照红色行中的写法完全输入。红色行中显示了名称（在上图中是测试名称）。只有这样，**Write the card**（写入卡片）按钮才会启用。

- 如果名称不一致，按钮会保持灰色，不会清空任何内容。
- 如果您不确定哪张卡是哪张，请点击 **Back**（返回），重新检查第 3 步。

确认无误后，输入名称并点击 **Write the card**。

---

## 第 8 步：写入卡片

![写入卡片](screenshots/guide-07-writing.png)

安装程序现在会：

1. 格式化新卡，
2. 读取原始卡（只读取），
3. 写入新文件，
4. 从新卡上把每个文件重新读回来进行核对。

进度条显示完成了多少，下方的文本框会告诉您它正在做什么。**工作期间不要拔出卡。** 根据您选择的游戏数量，通常需要几分钟。

完成后会显示 **"The kiwilaser card is ready."**（kiwilaser 卡已准备好。）

![卡片已准备好](screenshots/guide-08-done.png)

然后：

1. 在 Windows 中打开 **文件资源管理器**，右键点击新卡的盘符，然后点击 **Eject**（弹出）。等 Windows 提示可以安全移除后，再把卡取出。
2. **要把原始卡放回盒子里吗？** 不要。请把 **新的** kiwilaser 卡放进盒子。如果您改用 U 盘从盒子启动，请先把原始 SD 卡从盒子里取出：盒子会先读取 SD 卡插槽。
3. 打开盒子电源。游戏较多时，第一次启动可能会黑屏约一分钟，这时菜单正在读取所有游戏。这是正常的。

该页面的最后一行写着："Ports and recomps: **Store** on the first page adds them, now or later."（程序与重制游戏：首页的 **Store** 可以现在或以后添加。）

---

## 第 9 步：Store：以后添加程序和新版本

已经制作好的卡片，可以用 Store 来添加内容。随时都可以使用。

1. 把 kiwilaser 卡插入电脑。
2. 打开安装程序，点击 **Store**。
3. 在列表中选择卡片，然后点击 **Next**。
4. Store 页面会列出商店中的内容，每项旁边有一个方框和版本号：
   ![Store 页面](screenshots/guide-store-list.png)
   - **Ports**（移植程序）：可在盒子上运行的游戏和程序（例如 Prince of Persia 或 OpenTyrian）。大多数需要您自己的游戏文件，页面会说明需要哪些文件。
   - **Recomps**（重制游戏）：使用您自己的 ROM 在这台电脑上构建的街机游戏。
   - **On the card**（卡上已有）：菜单、RetroArch、MAME 2010 和其他模拟器的新版本。
5. 勾选您想要的内容，然后点击 **Copy to the card**（复制到卡上）。

如果显示 **"Everything on this card is up to date"**（此卡上的内容都是最新的），就没有新内容需要添加。

您的存档和设置会保留在卡上。最近一次更新可以撤销。

**Recomps 需要 WSL。** 第一次构建 recomp 时，Windows 会请求权限，以开启 "Windows Subsystem for Linux"（适用于 Linux 的 Windows 子系统）。这是 Microsoft 为 Windows 提供的 Linux 部分。如果您需要 recomps，请点击 **Yes**（是）。如果 Windows 要求重启，请重启，然后重新启动安装程序。移植程序不需要 WSL。

---

## 第 10 步：菜单中的预览视频（抓取）

*卡片能正常使用后再做。这一步是可选的。*

开始菜单可以播放每个游戏的短视频。免费程序 **Skraper** 会把它们下载（这叫抓取）到已做好的 Kiwilaser 卡的 `movies` 文件夹里。

**最简单的方法（2027-01-02 版起）：** 把 USB 以太网适配器接到盒子上，然后选择 **Start > SCRAPER > SCRAPE NOW > START**。盒子会自己下载名称、图片和视频。

带图片的完整指南：**[用 Skraper 添加预览视频](SCRAPING.zh-CN.md)**

简要：把 Kiwilaser 卡插入电脑，启动 Skraper，添加游戏文件夹，选择视频，然后让它运行。一个视频约 3 MB；指南里有一步可以让它们小很多。

---

## 第 11 步：通过网络复制游戏

*可选。需要菜单 EmulationStation v82 或更新版本，并且盒子上接有网络适配器。*

卡留在盒子里时，您的 Windows 电脑也可以打开它，并把游戏复制进去。

带图片的完整指南：**[通过网络从 Windows 电脑复制游戏](NETWORK-FOLDER.zh-CN.md)**

---

## 第 12 步：如果出现问题

1. 不必慌张。安装程序只会读取您的原始卡。
2. 点击窗口左下角的 **Report a problem**（报告问题）。
3. 安装程序会在桌面上生成名为 **kiwilaser-report.txt** 的文件，并在浏览器中打开问题报告页面。
4. 把该文件拖到页面中，并写下您做了什么、发生了什么。

该文件不包含您的用户名。不会自动发送任何内容：您会先看到文件，由您决定。报告页面是公开的，请不要在其中填写个人信息。

---

*部分图片显示的是测试卡。您屏幕上的名称和大小将是您自己卡片的。*
