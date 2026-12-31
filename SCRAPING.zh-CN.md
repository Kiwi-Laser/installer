[English](SCRAPING.md) · [Español](SCRAPING.es.md) · **中文** · [Русский](SCRAPING.ru.md)

# 为您的 Kiwilaser 卡添加预览视频

开始菜单可以在您浏览时播放每款游戏的短视频。本指南介绍如何用免费程序 **Skraper** 下载这些视频，并直接放进卡上的 `movies` 文件夹。

**您需要：**

- 已经做好的 Kiwilaser 卡，卡里有您的游戏（**不是**盒子的原始卡）
- 一台能上网的 Windows 电脑和一个读卡器
- 卡上的可用空间：Skraper 下载的一个视频约 3 MB，1000 款游戏约需 3 GB。第 8 步可以把它们变得小得多

本指南中卡是 `E:` 盘。**请使用您自己卡的盘符。** 您可以在 Windows 资源管理器中看到它。

**关于语言：** 图片中的 Skraper 是英文界面。按钮名称保留英文并加粗，方便您与屏幕上的文字一一对应。

> [!WARNING]
> **在 Skraper 中，请始终选择卡上（`E:`）的游戏文件夹，不要选择电脑上的游戏文件夹。**
>
> - **正确：** 游戏在卡上，视频也在卡上。
> - **错误：** 游戏在电脑上，视频在卡上。这样 Skraper 可能会**删除卡上的游戏**。
>
> 按照下面的步骤操作，您的游戏就是安全的。

## 第 1 步：获取 Skraper

1. 在 [screenscraper.fr](https://www.screenscraper.fr) 注册一个免费账号。视频来自那里。
2. 从 [skraper.net](https://www.skraper.net) 下载 Skraper，并在电脑上解压。
3. 把您的 Kiwilaser 卡插入电脑。
4. 启动 **SkraperUI**。输入您的 ScreenScraper 用户名和密码，点击 **Validate**，然后点击 **Next**。
5. 等待加载完成。这可能需要几分钟。

## 第 2 步：选择 Generic Emulation

![选择 Generic Emulation](screenshots/scraping-01-front-end.png)

1. 点击 **Generic Emulation**。不要选 Recalbox：它需要额外的图片，并会写入 Kiwilaser 用不到的游戏列表。
2. 点击 **Next**。

## 第 3 步：选择您的卡

![选择卡并扫描](screenshots/scraping-02-scan.png)

1. 输入卡的盘符，例如 `E:\`。
2. 勾选 **Inspect sub-folders**。
3. 点击 **Scan**。Skraper 会自己找到 `roms_kiwilaser` 中的每个系统，例如 Game Boy 和 PlayStation。不需要再添加它们。其他文件夹，例如 `roms`，在第 6 步中添加。
4. 点击 **Next**，下一页再点击一次 **Next**。主窗口随即打开。

## 第 4 步：只要视频

![去掉图片并更改手册](screenshots/scraping-03-media-before.png)

1. 点击左侧的 **All systems**，然后点击 **Media** 标签。
2. 点击 **4 Images Mix**。
3. 点击**减号**按钮。只剩下 **Manual**。
4. 点击 **Media type** 旁边的**左箭头**一次。**Manual** 变成 **Normalized video**。

## 第 5 步：保存到 `movies` 文件夹

![输出文件夹和复选框](screenshots/scraping-04-media-after.png)

1. **Output folder：** 删除原有内容，输入 `E:\movies`。
2. **Optimize media storage** **不能**勾选。如果勾选了，Skraper 会在每个文件名后加一长串代码，菜单就找不到视频。
3. **Cleanup output folder** 也**不能**勾选。

## 第 6 步：添加其他游戏文件夹

Skraper 不会自己找到这些文件夹。请添加您放有游戏的文件夹：

| 卡上的文件夹 | Skraper 中的系统 |
|---|---|
| `roms`（街机游戏） | MAME |
| `mame2010`、`roms_fba2012`、`roms_mame2003` | MAME |
| `roms_fc` | NES |
| `roms_sfc` | Super Nintendo |
| `roms_md` | Genesis（Mega Drive） |
| `romsp` | PlayStation |

![添加系统](screenshots/scraping-05-add-system.png)

1. 点击左下角的**加号**按钮。
2. 关闭 **Show Categories**，这样列表就按 A 到 Z 排列。
3. 点击该系统，例如 **MAME**。
4. 点击 **OK**。

![选择它的文件夹](screenshots/scraping-06-roms-folder.png)

1. 点击 **Games & Front-End** 标签。
2. **Games/Roms folder：** 输入文件夹，例如 `E:\roms`。

对每个文件夹重复这些操作。第 4 步和第 5 步的设置同样适用于它们。

## 第 7 步：开始

**第一次用？先试一个小系统。** 在左侧点击它，而不是 **All systems**，然后在盒子上看看结果。

![开始](screenshots/scraping-07-start.png)

1. 点击 **All systems**。
2. 点击**播放**按钮。

游戏很多时需要一段时间。ScreenScraper 还有每日限额。如果达到限额，请第二天继续。

![完成](screenshots/scraping-08-finished.png)

**Saved Media** 显示保存了多少个视频。点击右下角的**对勾**返回。

现在打开卡上的 `movies`。每个视频的名称必须与游戏相同：

| 游戏 | 视频 |
|---|---|
| `roms/kof97.zip` | `movies/kof97.mp4` |
| `roms/sf2.zip` | `movies/sf2.mp4` |

Skraper 还会在每个游戏文件夹里留下一个以 `.dat` 结尾的小文件。可以删除它。

## 第 8 步（可选）：把视频变小（320x240）

**这一步是可选的，可以跳过，直接进行第 9 步。** 只有想节省卡上空间时才需要做。

视频只是预览，所以 320x240 的画面就够了。它在卡上占用的空间比 Skraper 下载的视频（约 640x480）小得多。**Skraper 没有设置视频尺寸的选项**，所以这一步在下载之后再把视频缩小。这一步是可选的：如果卡上空间充足，可以跳过。

1. 安装 **FFmpeg**，一个免费程序。打开**命令提示符**（按 Windows 键，输入 `cmd`，按回车），然后输入：

```
winget install Gyan.FFmpeg
```

2. 关闭命令提示符，再打开一个新的。检查是否可用：输入 `ffmpeg -version`。会出现几行带版本号的文字。
3. 为小视频建一个文件夹。输入（用您卡的盘符）：

```
mkdir E:\movies320
```

4. 把下面这条命令作为**一行**输入，然后按回车。它会为 `E:\movies` 中的每个视频制作一个 320x240 的副本，并去掉声音（菜单本来也是静音播放）。不是 4:3 的画面会加黑边，不会被拉伸：

```
for %f in (E:\movies\*.mp4) do ffmpeg -n -loglevel error -i "%f" -an -vf "scale=320:240:force_original_aspect_ratio=decrease,pad=320:240:(ow-iw)/2:(oh-ih)/2,format=yuv420p" -c:v libx264 -crf 28 -preset veryfast -movflags +faststart "E:\movies320\%~nxf"
```

5. 等到命令提示符重新出现。游戏很多时需要很长时间：请让电脑保持开机。如果中途停止，再运行同一行命令即可：已经完成的视频会被跳过。
6. 打开 `E:\movies320`，播放一个视频检查一下。如果看起来正常，**删除文件夹 `E:\movies`（里面只有 Skraper 的视频）**，并**把 `E:\movies320` 重命名为 `movies`**。

再次启动 Skraper 时，不要把 `movies320` 留在卡上：Skraper 可能会删除它，里面缩小后的视频也会一起消失。

请在所有 Skraper 运行结束之后再做这一步。如果以后抓取更多游戏，Skraper 会把新的原尺寸视频再次放进 `movies`；用同样的方法缩小它们。

## 第 9 步：让菜单播放 `roms_kiwilaser` 里的视频

视频现在已经在您的卡上了。您不再需要 Skraper。

对大多数文件夹来说到此为止：菜单会自动播放 `roms`、`roms_fc`、`roms_sfc`、`roms_md`、`romsp`、`mame2010`、`roms_fba2012` 和 `roms_mame2003` 的视频，以及 **Ports** 列表（例如 SDLPoP）的视频。**如果您的游戏只在这些文件夹里，请直接跳到第 10 步。**

对于 `roms_kiwilaser` 中的模拟器系统，例如 Game Boy，菜单**关闭**了视频，即使卡上有视频也一样。需要为每个系统各开启一次。下面以 Game Boy Advance 为例：

1. 在卡上复制一份 `kiwilaser\es\systems.txt`，以便以后可以恢复。
2. 用文本编辑器（例如 Notepad++）打开 `systems.txt`。
3. 找到该系统的那一行。它以系统的简称开头，这里是 `gba`。
4. 在这一行的最末尾，输入一个空格，然后输入 `videos=yes`：

```
gba  ; Game Boy Advance ; roms_kiwilaser/gba ; .gba .zip ; retroarch mgba gpsp vba_next ; platform=gba theme=gba videos=yes
```

5. 对您想要的其他系统做同样的事，例如 `gb`（Game Boy）和 `gbc`（Game Boy Color）。每个系统有自己的一行。
6. 保存文件。

更新可能会替换这个文件。如果更新后视频不见了，请重做这一步。

## 第 10 步：在盒子上看看效果

在 Windows 中弹出卡，把它插入盒子，开机。打开一个系统，在某款游戏上停留片刻。视频会自动开始播放，没有声音。

## 如果不起作用

| 您看到的情况 | 该怎么做 |
|---|---|
| 完全没有视频 | 文件夹是否叫 `movies`，并且位于卡的根目录？ |
| 某个系统没有视频 | 它是否在 `roms_kiwilaser` 中？请做第 9 步 |
| 文件名里有一长串代码，如 `kof97 3F2A….mp4` | 勾选了 **Optimize media storage**。取消勾选，删除这些文件，重新开始 |
| 视频不是 320x240 | 它是在第 8 步之后添加的。对新视频再运行一次第 8 步的命令 |
| 某款游戏没有视频 | ScreenScraper 可能没有，或者不认识您的文件名 |
| 子文件夹中的游戏没有视频 | Skraper 会在 `movies` 中建立同样的子文件夹。把视频从里面移出来，直接放进 `movies` |
| `roms` 中的主机游戏没有视频 | MAME 系统只查找街机游戏 |
| 视频不对 | 不同系统的两款游戏文件名相同，共用了一个视频 |
| 盒子原来的旧视频不见了 | 新的 `.mp4` 比旧的 `.avi` 优先使用。删除该 `.mp4` 即可恢复旧视频 |
| `roms` 中的游戏“未找到” | `had.zip`、`rade.zip` 和 `neogeo.zip` 等文件不是游戏。**不要删除或重命名它们** |

还是不行？请到 [Discord](https://discord.gg/cmaTfVmf9S) 提问。

## 以后制作新卡时

安装程序也可以复制您的视频。请保持 **Also the preview videos of these games** 选项开启。

## 致谢

感谢 [Skraper](https://www.skraper.net) 和 [ScreenScraper](https://www.screenscraper.fr)，也感谢 Retro Game Corps 的 Russ，本指南最初就是以他关于 Skraper 的视频为基础写成的。
