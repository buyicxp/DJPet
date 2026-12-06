# -*- mode: python ; coding: utf-8 -*-
"""跨平台打包配置：Windows 出目录版 exe，macOS 出 .app。

只打运行必需的 5 个资源（assets 里的开发中间图不进包）。
音频后端按平台挑：Windows=winaudiowpatch，macOS=pyaudio。
"""
import sys

APP_NAME = "DJPet"
ASSETS = ["dj_table.png", "jog_l.png", "jog_r.png", "glasses.png", "pads.json",
          "icon.png"]
ICON_ICO = "assets/icon.ico"
ICON_ICNS = "assets/icon.icns"

hidden = ["platform_audio"]
if sys.platform == "darwin":
    hidden += ["pyaudio", "macaudio"]
else:
    hidden += ["pyaudiowpatch", "winaudio"]

a = Analysis(
    ["src/main.py"],
    pathex=["src"],
    binaries=[],
    datas=[("assets/" + n, "assets") for n in ASSETS],
    hiddenimports=hidden,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "tkinter",
        "unittest",
        "pydoc_data",
        "test",
        "PySide6.QtWebEngineCore",
        "PySide6.QtWebEngineWidgets",
        "PySide6.QtQml",
        "PySide6.QtQuick",
        "PySide6.QtQuickWidgets",
        "PySide6.QtMultimedia",
        "PySide6.QtMultimediaWidgets",
        "PySide6.Qt3DCore",
        "PySide6.QtCharts",
        "PySide6.QtDataVisualization",
        "PySide6.QtBluetooth",
        "PySide6.QtNfc",
        "PySide6.QtPositioning",
        "PySide6.QtSensors",
        "PySide6.QtSerialPort",
        "PySide6.QtTest",
        "PySide6.QtSql",
        "PySide6.QtPdf",
        "PySide6.QtDesigner",
        "PySide6.QtHelp",
        "PySide6.QtUiTools",
        "PySide6.QtWebSockets",
        "PySide6.QtWebChannel",
    ],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name=APP_NAME,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=ICON_ICO if sys.platform != "darwin" else ICON_ICNS,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name=APP_NAME,
)

if sys.platform == "darwin":
    # macOS：把目录包成 .app。麦克风权限必须写 usage description，否则采集直接崩。
    app = BUNDLE(
        coll,
        name=APP_NAME + ".app",
        icon=ICON_ICNS,
        bundle_identifier="com.djpet.desktop",
        info_plist={
            "CFBundleName": "DJ桌宠",
            "CFBundleDisplayName": "DJ桌宠",
            "CFBundleShortVersionString": "1.0.0",
            "CFBundleVersion": "1.0.0",
            "NSHighResolutionCapable": True,
            "NSMicrophoneUsageDescription":
                "DJ 桌宠需要读取正在播放的声音（虚拟声卡输入），才能跟着节拍打碟。",
            "LSMinimumSystemVersion": "12.0",
        },
    )