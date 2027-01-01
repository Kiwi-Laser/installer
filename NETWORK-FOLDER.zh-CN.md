[English](NETWORK-FOLDER.md) · [Español](NETWORK-FOLDER.es.md) · **中文** · [Русский](NETWORK-FOLDER.ru.md)

# 通过网络从 Windows 电脑复制游戏

盒子可以把它的卡共享给您的电脑。这样，卡在 Windows 中就像 U 盘一样打开，不用取出卡就能复制游戏。

**您需要：**

- Windows 10 或 11
- 卡上的菜单为 **EmulationStation v82** 或更新版本。更新方法：把卡插入电脑，打开 Kiwilaser 安装程序，选择 **Store**，安装 **EmulationStation, the menu**。使用 Pandory 的卡也可以
- 盒子上接一个插好网线的 USB 以太网适配器（最佳），或受支持的 USB Wi-Fi 网卡
- 盒子和电脑在**同一个家庭网络**中（同一个路由器）

> [!NOTE]
> 已在真实的 Pandora Saga DX 5000 上用 Linux 电脑测试。还没有人在真实的 Windows 电脑上试过。如果您成功了，请在 [Discord](https://discord.gg/cmaTfVmf9S) 上告诉我们。

## 第 1 步：在盒子上共享卡

![开始菜单中的 NETWORK FOLDER](screenshots/network-folder-01-menu.png)

1. 在游戏列表中按 **Start**，打开主菜单。
2. 打开网络：
   - **网线：** 选择 **START NETWORK (USB ETHERNET)**，等待约 20 秒。
   - **Wi-Fi：** 选择 **WI-FI (USB STICK)**，连接到您的网络。
3. 在主菜单中选择 **NETWORK FOLDER**，然后选择 **SHARE THE CARD**。

![SHARE THE CARD](screenshots/network-folder-02-share.png)

盒子现在会显示地址、用户名（**NAME**）和密码（**PASSWORD**）。**请让它留在屏幕上。**

![地址、用户名和密码](screenshots/network-folder-03-address.png)

图片只是示例。请始终使用**您自己**屏幕上的地址和密码。

## 第 2 步：在 Windows 中打开卡

1. 按 **Windows 键 + E**，打开文件资源管理器。
2. 点击顶部的地址栏，删除原有内容，输入盒子上 **WINDOWS:** 后面的地址。例如：

   ```
   \\192.168.1.20\card
   ```

   开头是**两个**反斜杠。
3. 按 **Enter**。Windows 会要求输入用户名和密码。
4. 如果 Windows 显示的是您自己的用户名，请点击**更多选项**，然后点击**使用其他帐户**。
5. 输入盒子上显示的**用户名**（`arcade`）和**密码**。需要的话，勾选**记住我的凭据**。

卡会打开，您可以看到里面的文件夹。

## 第 3 步：复制游戏

1. 把每个游戏复制到对应系统的文件夹。[哪个系统用哪个文件夹？](https://github.com/Kiwi-Laser/.github/blob/main/profile/README.zh-CN.md#how-to-add-games-to-a-pandora-box)
2. 等待 Windows 复制完成。
3. 在盒子上选择 **Start > QUIT > RESTART EMULATIONSTATION**。新游戏就会出现在列表中。

> [!WARNING]
> - **复制时不要启动游戏，也不要关闭盒子。** 一旦启动游戏，共享就会停止。
> - 在电脑上也可以更改和删除卡上的文件。不要动您不认识的文件夹，也绝对不要删除 `roms` 中的 `had.zip`、`hadc.zip`、`hads.zip`、`rade.zip` 或 `rads.zip`：盒子启动需要它们。

通过网络复制比较慢：我们测试时，Wi-Fi 约为每秒 1 MB。适合复制少量游戏。如果游戏很多，请把卡插入电脑。

## 可选：给卡分配盘符

1. 在文件资源管理器中右键点击**此电脑**，然后点击**映射网络驱动器**。在 Windows 11 中，它可能在**显示更多选项**里。
2. **文件夹：** 输入同一个地址，例如 `\\192.168.1.20\card`。
3. 勾选**使用其他凭据连接**，点击**完成**。
4. 输入盒子上显示的用户名和密码。

只有在卡共享时，这个驱动器才能使用。盒子重新启动后地址可能会变：这时请使用新地址。

## 如果不能用

| 您看到的情况 | 解决办法 |
|---|---|
| 盒子上显示 **NO NETWORK** | 先打开网络（第 1 步第 2 项） |
| “Windows 无法访问 ...” | **NETWORK FOLDER** 还是 **ON** 吗？启动游戏后它会关闭。地址和现在屏幕上的一样吗？ |
| 仍然是同样的提示 | 电脑必须在同一个网络中。访客 Wi-Fi 和 VPN 不行 |
| 密码被拒绝 | 按显示的内容输入，使用小写字母。用户名是 `arcade` |
| 密码一直被拒绝 | Windows 可能记住了旧密码。打开 Windows 开始菜单，输入**凭据管理器**，选择 **Windows 凭据**，删除带有盒子地址的条目，然后重试 |
| Windows 的**网络**中看不到盒子 | 这是正常的。请直接输入地址 |
| 列表中没有新游戏 | **Start > QUIT > RESTART EMULATIONSTATION**。游戏放对文件夹了吗？ |
| Windows 7 | 无法打开卡，因为它不支持这种加密（SMB 3） |

还是不行？请在 [Discord](https://discord.gg/cmaTfVmf9S) 上提问。

## 安全吗？

- 只有您自己网络中的电脑才能打开卡，必须输入密码，并且始终加密。
- 在您打开之前它是关闭的；启动游戏或退出菜单时，它会自动关闭。
- 密码由盒子生成。在您选择 **NEW PASSWORD** 之前，密码不会改变。
- 保存在卡上的登录信息（例如您的 Wi-Fi 密码）在电脑上看不到。

## Mac 和 Linux

- **Mac：** 在访达中选择**前往 > 连接服务器**，输入 `smb://192.168.1.20/card`（换成您盒子的地址）。尚未测试。
- **Linux：** 在文件管理器中输入同样的地址。
