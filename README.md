# DJ 桌宠

一只趴在打碟机上的桌宠，跟着你电脑里正在放的音乐打拍子。现在有三只：黑猫、奶龙、赤柴。
![DJ 桌宠](assets/screenshot.png)

新加的奶龙（第三套骨架，独立画的，不是改黑猫的；它没有尾巴，拍子全靠两只手伸过去按）：

![奶龙](assets/screenshot-nailong.png)

用 WASAPI / CoreAudio 实时抓系统输出，做 HPSS 谐波分离 + 频谱通量检测，鼓点、贝斯、旋律各走各的反应：手会按到对应的 pad 上、转盘跟着转、台面 LED 柱跳、尾巴甩，情绪还会在 sleep / chill / groove / bounce / hype / drop 之间切换。

## 功能

- 三个形象：黑猫、奶龙、赤柴（赤柴要在设置面板点锁走一遍解锁）
- 猫耳墨镜可开关，每个形象各记各的（奶龙戴的是它自己那副圆墨镜）
- 大小、节拍补偿可调
- 音源可选：跟随系统默认，或指定某台播放设备（播放器单独指定输出时用）
- 游戏模式：一键隐藏，动画和声音采集全停，托盘图标唤回
- 可双开：右键 → 设置 → 勾「再来一只」，两只不同形象同屏各跳各的
- 设置和状态都存在注册表 / plist，下次打开照旧

**桌宠突然不动了？** 先看设置面板的「音源」那一行，右边的绿点是不是亮的——不亮就是这台设备没在出声。Windows 的 loopback 偶尔会被系统音频驱动卡死（切设备、拔耳机时最容易），程序会自动重建采集，连续救不回来还会自己重启一次；实在没反应就用托盘 / 右键菜单里的「重新加载音频」，不用关程序。

## 双开（两只不同形象同屏）

右键点桌宠 → **设置** → 勾上「再来一只」，第二只就出来了；取消勾选它就收掉，不用命令行。

- 第二只有自己的配置（`HKCU\Software\DJPet\DJPet2`）和自己的音频日志（`%TEMP%\djpet_audio_2.log`），皮肤、大小、音源、墨镜都不跟主实例打架；在第二只身上右键设置，改的是它自己的
- 第一次开第二只时，会继承主实例的解锁状态和尺寸，皮肤自动换成和主实例**不一样**的那只（主用猫就给奶龙，主用奶龙就给猫）
- 两只在右下角并排摆开，不会叠在一起，都可以单独拖走
- 勾选状态会记住：下次打开主程序自动把第二只带回来（那只要是还开着就不会重复拉起）
- 想要更多只可以用命令行 `DJPet.exe --slot=2..9`，最多九只；每只都独立采集同一路声音，CPU 占用差不多按只数线性涨
- 主实例保持原样：双击 `DJPet.exe` 还是唤回已开着的那只，不会新开

## 下载

到 [Releases](../../releases) 里按平台挑：

| 包 | 平台 | 状态 |
| --- | --- | --- |
| `DJPet-win-x64.zip` | Windows 10 / 11 | 可直接用 |
| `DJPet-macOS-arm64.zip` | macOS（Apple 芯片） | 还没放包，见下面 |

Windows 解压后双击 `DJPet.exe`，桌宠直接出现在桌面右下角。设置面板最下面的「游戏模式」勾上就躲进托盘（动画和采集一起停），点托盘图标或者再双击一次 exe 就唤回来；它只在本次运行里有效，关掉程序再开一律正常露面。

macOS 的包暂时没发：Apple 芯片上的虚拟声卡路线还没在真机上验过，不想给一个装完不出声的包。要用就按「从源码跑」自己装依赖，`bash tools/build_mac.sh` 能出一份 `.app`。Intel 的 Mac 同理。

## macOS 版（beta，欢迎帮忙测试）

macOS 没有 Windows 那种系统级 loopback，普通程序抓不到别的 App 正在放什么。所以 Mac 版靠**虚拟声卡**——声音先流过虚拟声卡，我们再从它那里录。

装好之后按这四步走：

1. 装 [BlackHole](https://existential.audio/blackhole/)（免费，选 2ch 就够）：`brew install blackhole-2ch`
2. 打开「音频 MIDI 设置」→ 左下角 + → 创建「多输出设备」→ 勾上你的扬声器 **和** BlackHole
3. 系统设置 → 声音 → 输出，选刚才那个「多输出设备」
4. 首次启动允许「麦克风」权限（BlackHole 在系统眼里就是一个输入设备）

然后放首歌，猫应该就动起来了。设置面板里的「音源」会列出检测到的虚拟声卡，没装的话那行会提示你去装。

**签名问题**：这个包没有 Apple 开发者签名，第一次打开会被 Gatekeeper 拦。右键 →「打开」→ 再点「打开」，或者在终端里：

```bash
xattr -d com.apple.quarantine /Applications/DJPet.app
```

**Mac 上还没验证过的地方**（我这边只有 Windows，需要真机反馈）：

- 全屏应用时是否还能浮在最上层
- 多显示器 / 不同缩放比例下的位置和清晰度
- 眼睛跟随鼠标——跨应用需要「辅助功能」权限，没授权时只在窗口内跟随
- 托盘图标在菜单栏的显示
- Retina 屏上的抗锯齿效果

遇到问题请开 issue，附上：macOS 版本、芯片（Intel / M 几）、`$TMPDIR/djpet_audio.log` 的日志。

## 从源码跑

```bash
# Windows
python -m venv .venv
.\.venv\Scripts\pip install -r requirements-win.txt
.\.venv\Scripts\python src\main.py

# macOS
python3 -m venv .venv-mac
source .venv-mac/bin/activate
brew install portaudio
pip install -r requirements-mac.txt
python src/main.py
```

## 打包

- Windows：`.\tools\build_win.ps1` → `dist\DJPet\DJPet.exe`
- macOS：`bash tools/build_mac.sh` → `dist/DJPet.app`

两边共用一份 `DJPet.spec`，里面按 `sys.platform` 决定用哪个音频后端、要不要打 `.app`。

## 结构

```
src/
  main.py            入口（单实例 + 二次启动唤回）
  config.py          尺寸、配色、按键坐标
  petwindow.py       透明置顶窗口、动画状态机、台面绘制
  catrig.py          黑猫的几何绘制
  dogrig.py          柴犬的几何绘制
  shibadata.py       柴犬轮廓数据
  nailongrig.py      奶龙的几何绘制（独立新骨架，不是改黑猫的）
  skins.py           形象注册表
  settings.py        设置面板 + 解锁彩蛋
  audio_engine.py    采集线程 + DSP（HPSS、谱通量、音高）
  platform_audio.py  按平台分发音频后端
  winaudio.py        Windows：COM 读默认播放设备、枚举端点
  macaudio.py        macOS：虚拟声卡发现与选择
tools/               打包、调参、截图等脚本
assets/              台面底图、唱片面、墨镜、按键坐标
```

## 许可

MIT，见 [LICENSE](LICENSE)。素材随项目一起使用即可。