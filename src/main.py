"""DJ 桌宠入口。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtCore import QSharedMemory
from PySide6.QtGui import QIcon
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import QApplication

import config as C
from petwindow import DJPet

SINGLE_KEY = "DJPet_Single_b7c2"
WAKE_PIPE = "DJPet_Wake_b7c2"


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("DJ桌宠")
    app.setQuitOnLastWindowClosed(True)
    app.setWindowIcon(QIcon(os.path.join(C.ASSETS, "icon.png")))

    # 已经在跑了：再点一次图标就把桌宠叫出来（游戏模式下也能救回来）
    sock = QLocalSocket()
    sock.connectToServer(WAKE_PIPE)
    if sock.waitForConnected(250):
        sock.write(b"show")
        sock.flush()
        sock.waitForBytesWritten(300)
        sock.disconnectFromServer()
        return 0

    shm = QSharedMemory(SINGLE_KEY)
    if not shm.create(1):
        return 0

    w = DJPet()
    w.shm = shm          # 自动重启程序时要把单实例占位让出来
    w.boot()

    server = QLocalServer(w)
    server.removeServer(WAKE_PIPE)
    server.listen(WAKE_PIPE)

    def _on_conn():
        c = server.nextPendingConnection()
        if c is None:
            return
        try:
            c.readAll()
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