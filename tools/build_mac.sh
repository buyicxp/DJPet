#!/usr/bin/env bash
# macOS 打包：产出 dist/DJPet.app
# 用法：在项目根执行  bash tools/build_mac.sh
# 前置：装了 Xcode Command Line Tools（xcode-select --install）和 Homebrew

set -euo pipefail
cd "$(dirname "$0")/.."

if ! command -v python3 >/dev/null 2>&1; then
    echo "没有 python3，先装 Xcode Command Line Tools：xcode-select --install"
    exit 1
fi

# PyAudio 要编译，必须有 portaudio
if ! brew list portaudio >/dev/null 2>&1; then
    echo "==> 安装 portaudio"
    brew install portaudio
fi

if [ ! -x ".venv-mac/bin/python" ]; then
    echo "==> 建虚拟环境 .venv-mac"
    python3 -m venv .venv-mac
fi
source .venv-mac/bin/activate
python -m pip install -U pip

# PyAudio 编译时找头文件
export CFLAGS="-I$(brew --prefix portaudio)/include"
export LDFLAGS="-L$(brew --prefix portaudio)/lib"

echo "==> 安装依赖"
pip install -r requirements-mac.txt

echo "==> 打包"
rm -rf build dist
pyinstaller --noconfirm --clean DJPet.spec

if [ -d "dist/DJPet.app" ]; then
    echo "OK -> dist/DJPet.app"
    echo "可以先自己跑一下：open dist/DJPet.app"
    echo "分发给别人时打个 zip：ditto -c -k --keepParent dist/DJPet.app DJPet-macOS.zip"
else
    echo "打包失败：没生成 dist/DJPet.app"
    exit 1
fi