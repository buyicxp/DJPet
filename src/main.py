"""DJ 桌宠入口。

支持双开：DJPet.exe --slot=2 会以「第二只」身份启动——独立的单实例锁、
独立的配置（HKCU\\Software\\DJPet\\DJPet2）、独立的日志，可以和小猫同时在场。
不带参数启动仍然是原来的行为（双击唤回已经开着的那只）。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtCore import QSharedMemory
from PySide6.QtGui import QIcon
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import QApplication

import config as C
from petwindow import DJPet

SINGLE_KEY = C.SINGLE_KEY
WAKE_PIPE = C.WAKE_PIPE


def parse_slot(argv):
    """--slot=2 / --slot 2 / --second 都认，范围 1~9。"""
    slot = 1
    args = argv[1:]
    for i, a in enumerate(args):
        if a == "--second":
            slot = 2
        elif a.startswith("--slot="):
            try:
                slot = int(a.split("=", 1)[1])
            except Exception:
                pass
        elif a == "--slot" and i + 1 < len(args):
            try:
                slot = int(args[i + 1])
            except Exception:
                pass
    return max(1, min(9, slot))


def names(slot):
    return C.slot_names(slot)


def main():
    slot = parse_slot(sys.argv)
    os.environ["DJPET_SLOT"] = str(slot)   # 音频日志按槽位分文件
    single_key, wake_pipe = names(slot)

    app = QApplication(sys.argv)
    app.setApplicationName("DJ桌宠" if slot <= 1 else "DJ桌宠 %d" % slot)
    app.setQuitOnLastWindowClosed(True)
    app.setWindowIcon(QIcon(os.path.join(C.ASSETS, "icon.png")))

    # 已经在跑了：再点一次图标就把这只叫出来（游戏模式下也能救回来）
    sock = QLocalSocket()
    sock.connectToServer(wake_pipe)
    if sock.waitForConnected(250):
        sock.write(b"show")
        sock.flush()
        sock.waitForBytesWritten(300)
        sock.disconnectFromServer()
        return 0

    shm = QSharedMemory(single_key)
    if not shm.create(1):
        return 0

    w = DJPet(slot=slot)
    w.shm = shm          # 自动重启程序时要把单实例占位让出来
    w.pipe_name = wake_pipe
    w.boot()

    server = QLocalServer(w)
    server.removeServer(wake_pipe)
    server.listen(wake_pipe)

    def _on_conn():
        c = server.nextPendingConnection()
        if c is None:
            return
        msg = b""
        try:
            c.waitForReadyRead(120)
            msg = bytes(c.readAll()).strip().lower()
        except Exception:
            pass
        if msg == b"quit":
            # 由主实例的「双开」开关关掉这一只
            try:
                w.close()
            except Exception:
                pass
            app.quit()
            return
        try:
            w.set_game_mode(False)
        except Exception:
            pass
        try:
            c.disconnectFromServer()
        except Exception:
            pass

    server.newConnection.connect(_on_conn)
    w.server = server
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())