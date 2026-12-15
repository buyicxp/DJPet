"""透明置顶窗口：画猫、画台面、按节拍击打。"""
import math
import os
import random
import subprocess
import sys
import time

from PySide6.QtCore import QPoint, QPointF, QRectF, QSettings, Qt, QTimer
from PySide6.QtGui import (QBrush, QColor, QFont, QIcon, QLinearGradient, QPainter,
                           QPainterPath, QPen, QPixmap, QRadialGradient)
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon, QWidget

import config as C
from audio_engine import AudioEngine
from catrig import CatRig
from settings import SettingsDialog, skin_thumb
from skins import DEFAULT_GLASSES, DEFAULT_SKIN, FREE_SKINS, SKINS, make_rig, norm_skin


def pad_pos(name):
    if name == "JOGL":
        x, y = C.JOG_L
    elif name == "JOGR":
        x, y = C.JOG_R
    else:
        x, y = C.PADS[name]
    return QPointF(x * C.TABLE_W, C.DECK_TOP + y * C.TABLE_H)


def ease(p):
    p = max(0.0, min(1.0, p))
    return p * p * (3 - 2 * p)


# 从"声音真的响"到"引擎判定出 kick"的固有延迟（WASAPI 缓冲 + 一帧 1024 点 + 判定）
BEAT_LAT = getattr(C, "BEAT_LAT", 0.085)


class DJPet(QWidget):
    def __init__(self, slot=1):
        super().__init__()
        self.slot = max(1, int(slot))
        self.pipe_name = "DJPet_Wake_b7c2"
        self.setWindowFlags(
            Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool | Qt.NoDropShadowWindowHint
        )
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WA_ShowWithoutActivating, True)
        # macOS：Tool 窗口默认会在切到全屏应用时被藏起来，加这个才能一直浮在最上面
        if sys.platform == "darwin":
            flag = getattr(Qt, "WA_MacAlwaysShowToolWindow", None)
            if flag is not None:
                self.setAttribute(flag, True)

        self.cfg = QSettings("DJPet", "DJPet" if self.slot <= 1 else "DJPet%d" % self.slot)
        if self.slot > 1:
            self._init_slot_cfg()
        try:
            saved = float(self.cfg.value("size", C.TABLE_W))
        except Exception:
            saved = C.TABLE_W
        C.apply_scale(saved)
        self.resize(int(round(C.WIN_W)), int(round(C.WIN_H)))
        self._drag = None
        self.dlg = None

        self.deck = QPixmap(C.TABLE_IMG)
        self.jog = {k: QPixmap(v) for k, v in C.JOG_IMG.items()}
        self._deck_img = self.deck.toImage()
        self._sample_ui_colors()
        self.led = [0.0] * 8           # 电平柱（下 -> 上）
        self.fader_v = 0.49
        self.knob_ang = -1.5708
        self.knob_lum = 0.0
        self.bpm = 0.0
        self.decor = {}                # 装饰亮键 -> 余辉
        # 拍点时钟：预测下一拍的真实时刻，让爪子正好落在拍子上
        self._beat_t = 0.0             # 最近一拍的"真实发声"时间
        self._beat_per = 0.0           # 拍长
        self._beat_fired = 0.0         # 已经打过的最后一拍
        self._beat_n = 0               # 拍序号（左右手轮换）
        self._beat_det = 0.0           # 上一次对齐用的检测时间，防重复
        self._tail_at = 0.0            # 尾巴排到拍点上的那一下
        try:
            self.beat_lat = float(self.cfg.value("beat_lat", BEAT_LAT))
        except Exception:
            self.beat_lat = BEAT_LAT
        self._last_led = [0.0] * 8
        # 形象（皮肤）：每个形象各留一个实例，切回来时状态还在
        self._rigs = {}
        try:
            self.skin = norm_skin(self.cfg.value("skin", DEFAULT_SKIN))
        except Exception:
            self.skin = DEFAULT_SKIN
        # 形象解锁：黑猫、奶龙一直可用，赤柴默认锁着，得在设置面板里点锁走一遍彩蛋
        self.unlocked = {}
        for _key, _label, _cls in SKINS:
            if _key in FREE_SKINS:
                self.unlocked[_key] = True
                continue
            _raw = self.cfg.value("unlock_" + _key, False)
            self.unlocked[_key] = str(_raw).strip().lower() in ("true", "1", "yes", "on")
        if self.skin_locked(self.skin):
            self.skin = DEFAULT_SKIN
        self.rig = self._rig_for(self.skin)
        # 每个形象各记一份墨镜开关：猫和狗都可以戴，奶龙默认不戴
        self.glasses_map = {}
        for key, _label, _cls in SKINS:
            default = DEFAULT_GLASSES.get(key, True)
            if key == "cat":
                raw = self.cfg.value("glasses", default)      # 兼容旧版本只有一只猫时的键
            else:
                raw = self.cfg.value("glasses_" + key, default)
            self.glasses_map[key] = not (str(raw).strip().lower() in ("false", "0", "no", "off"))
        self.glasses_on = self.glasses_map.get(self.skin, True)
        for _k, _r in self._rigs.items():
            _r.glasses = self.glasses_map.get(_k, True)
        self.audio_src = ""
        try:
            self.audio_src = str(self.cfg.value("audio_src", "") or "")
        except Exception:
            self.audio_src = ""
        self.audio = AudioEngine(source=self.audio_src)
        self.audio.start()

        self.t0 = time.time()
        self.level = 0.0
        self.energy = 0.0
        self.breath_ph = 0.0
        self.sway_ph = 0.0
        self.gaze = (0.0, 0.0)
        self.gaze_t = (0.0, 0.0)
        self.lean = 0.0
        self.hands = {
            "L": {"rest": "JOGL", "target": None, "t": 0.0, "dur": 0.34, "press": 0.0},
            "R": {"rest": "JOGR", "target": None, "t": 0.0, "dur": 0.34, "press": 0.0},
        }
        self.tail = {"target": None, "t": 0.0, "dur": 0.62, "k": 0.0}
        self.last_tick = time.time()
        self.fps_clock = time.time()
        self.frames = 0

        # --- 情绪 / 表情 ---
        self.melody_pc = -1
        self.flash = {}        # 键名 -> 余辉 0..1
        self.spin = 0.0        # 转盘角度（弧度）
        self.halo = 0.0        # 高潮光晕强度
        self.pulse = 0.0       # 重拍脉冲
        self.light_ph = 0.0    # 缝隙光的跳动相位
        self._last_pick = {"L": None, "R": None, "T": None}
        self.mood = "groove"
        self.mood_t = 0.0
        self.drop_until = 0.0
        self._last_lvl = 0.0
        self._loud_since = 0.0
        self._quiet_since = time.time()
        self._beat_times = []
        self.eye_open = 1.0
        self.eye_arc = 0.0
        self.pupil = 1.0
        self.ear_droop = 0.0
        self.ear_perk = 0.0
        self._blink_at = time.time() + 3.0
        self._blink_ph = 9.9
        self._drop_cool = 0.0
        self._want_since = time.time()
        self._want_prev = "groove"
        self._arc_cool = 0.0
        self._arc_until = 0.0
        self._wink_at = time.time() + 8.0
        self._wink_ph = 9.9
        self.mood_tilt = 0.0

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(16)
        self.setMouseTracking(True)
        QApplication.instance().installEventFilter(self)

        # 游戏模式：打游戏时把桌宠藏起来、动画和采集全停，省 CPU 也不占麦/声道。
        # 只在本次运行里有效：关掉程序再打开一律正常露面，
        # 否则「上次勾着就藏起来」会让人以为程序没启动（复选框还勾着更迷惑）。
        self.tray = None
        self.game_mode = False
        self._dual_target = None

        self.place_bottom_right()

        # 看门狗：采集线程一旦卡死（PortAudio 的老毛病），自动重建，别让桌宠永远不动
        self._audio_restart_at = 0.0
        self._audio_wd_fails = 0
        self.audio_wd = QTimer(self)
        self.audio_wd.timeout.connect(self._watch_audio)
        self.audio_wd.start(2500)

    # ---------- 位置 ----------
    def _init_slot_cfg(self):
        """第二只第一次启动：继承主实例的解锁/墨镜/大小，皮肤默认换成另一只形象。"""
        try:
            if self.cfg.allKeys():
                return            # 已经单独用过，尊重它自己的设置
        except Exception:
            return
        try:
            main = QSettings("DJPet", "DJPet")
            for k in main.allKeys():
                self.cfg.setValue(k, main.value(k))
            # 一猫一龙：主实例用哪个，第二只就换成另一个可用的形象
            mskin = norm_skin(str(main.value("skin", "cat") or "cat"))
            unlocked = []
            for _key, _label, _cls in SKINS:
                if _key in FREE_SKINS:
                    unlocked.append(_key)
                    continue
                raw = str(self.cfg.value("unlock_" + _key, False)).strip().lower()
                if raw in ("true", "1", "yes", "on"):
                    unlocked.append(_key)
            for _key in unlocked:
                if _key != mskin:
                    self.cfg.setValue("skin", _key)
                    break
        except Exception:
            pass
        try:
            self.cfg.setValue("game_mode", False)
        except Exception:
            pass

    def place_bottom_right(self):
        scr = QApplication.primaryScreen().availableGeometry()
        x = scr.right() - self.width() - 24
        y = scr.bottom() - self.height() - 8
        if self.slot > 1:
            # 多开时横向排开，别和上一只叠在一起
            x -= (self.width() + 20) * (self.slot - 1)
            if x < scr.left() + 8:
                x = scr.left() + 8
                y = max(scr.top() + 8, y - (self.height() + 20) * ((self.slot - 1) // 2 + 1))
        self.move(int(x), int(y))

    # ---------- 采集看门狗 ----------
    def _watch_audio(self):
        a = self.audio
        if a is not None and getattr(a, "need_relaunch", False):
            self._relaunch_app()
            return
        if self.game_mode:
            return
        if a is None:
            return
        now = time.time()
        if now - self._audio_restart_at < 10.0:
            return
        try:
            if getattr(a, "_paused", False):
                return
            last = float(getattr(a, "last_tick", 0.0))
            alive = a.is_alive()
        except Exception:
            return
        if alive and (now - last) < 12.0:
            self._audio_wd_fails = 0
            return
        self._audio_wd_fails = getattr(self, "_audio_wd_fails", 0) + 1
        if self._audio_wd_fails >= 3:
            # 重建都救不回来，说明是 PortAudio 进程内的全局状态坏了
            self._audio_wd_fails = 0
            try:
                a._log("watchdog: 连续 3 次重建无效，重启程序")
            except Exception:
                pass
            self._relaunch_app()
            return
        self._audio_restart_at = now
        try:
            a._log("watchdog: 采集线程无响应(alive=%s %.0fs)，重建" % (alive, now - last))
        except Exception:
            pass
        try:
            a.stop()
        except Exception:
            pass
        try:
            self.audio = AudioEngine(source=self.audio_src)
            self.audio.start()
        except Exception:
            pass

    def _relaunch_app(self):
        """PortAudio 底层彻底卡死时，唯一可靠的办法是换一个干净的进程。"""
        if getattr(self, "_relaunching", False):
            return
        self._relaunching = True
        try:
            exe = sys.executable
            slotarg = "" if self.slot <= 1 else " --slot=%d" % self.slot
            if getattr(sys, "frozen", False):
                cmd = 'ping -n 3 127.0.0.1 >nul & start "" "%s"%s' % (exe, slotarg)
            else:
                cmd = ('ping -n 3 127.0.0.1 >nul & start "" "%s" "%s"%s'
                       % (exe, sys.argv[0], slotarg))
            # 用 ping 凑 2 秒延迟：等旧进程把单实例占位和音频设备都放掉
            subprocess.Popen(cmd, shell=True, creationflags=0x08000000,
                             stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
        except Exception:
            self._relaunching = False
            return
        # 先让出单实例占位，新进程 2 秒后进来才不会把它叫醒又退出
        try:
            if getattr(self, "server", None) is not None:
                self.server.close()
                self.server.removeServer(self.pipe_name)
        except Exception:
            pass
        try:
            if getattr(self, "shm", None) is not None:
                self.shm.detach()
        except Exception:
            pass
        QApplication.instance().quit()

    # ---------- 双开 ----------
    def slot_alive(self, slot):
        """第 slot 只是否在跑：它自己创建了同名共享内存就是活着。"""
        try:
            from PySide6.QtCore import QSharedMemory

            key, _ = C.slot_names(slot)
            m = QSharedMemory(key)
            if m.attach():
                m.detach()
                return True
        except Exception:
            pass
        return False

    def _send_slot(self, slot, msg, wait=700):
        try:
            from PySide6.QtNetwork import QLocalSocket

            _, pipe = C.slot_names(slot)
            s = QLocalSocket()
            s.connectToServer(pipe)
            if not s.waitForConnected(wait):
                return False
            s.write(msg.encode())
            s.flush()
            s.waitForBytesWritten(400)
            s.disconnectFromServer()
            return True
        except Exception:
            return False

    def _spawn_slot(self, slot):
        exe = sys.executable
        if getattr(sys, "frozen", False):
            cmd = '"%s" --slot=%d' % (exe, slot)
        else:
            cmd = '"%s" "%s" --slot=%d' % (exe, sys.argv[0], slot)
        subprocess.Popen(cmd, shell=True, creationflags=0x08000000,
                         stdin=subprocess.DEVNULL,
                         stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL)

    def set_dual(self, on, save=True):
        """「再来一只」：勾上拉起第 2 只，取消把它关掉。只有主实例能操作。"""
        if self.slot > 1:
            return False
        on = bool(on)
        self._dual_target = on
        if save:
            try:
                self.cfg.setValue("dual", on)
            except Exception:
                pass
        if on:
            if not self.slot_alive(2):
                self._spawn_slot(2)
        else:
            if self.slot_alive(2):
                self._send_slot(2, "quit")
        return on

    def dual_state(self):
        """面板上显示用：second=副宠 / dual=两只都在 / starting=正在拉起来
        / stopping=正在关掉 / single=只有一只。"""
        if self.slot > 1:
            return "second"
        alive = self.slot_alive(2)
        want = getattr(self, "_dual_target", None)
        if want is None:
            return "dual" if alive else "single"
        if want:
            if alive:
                self._dual_target = None      # 意图已经落地，交还给真实状态
                return "dual"
            return "starting"
        if not alive:
            self._dual_target = None
            return "single"
        return "stopping"

    # ---------- 游戏模式 ----------
    def boot(self):
        """启动入口：永远正常露面，游戏模式只在本次运行里手动开。"""
        self.game_mode = False
        try:
            self.cfg.setValue("game_mode", False)   # 清掉旧版本留下的"开着的游戏模式"
        except Exception:
            pass
        self.show()
        # 上次勾着双开就自动带一只回来（已经在跑的话不会重复拉起）
        try:
            if self.slot <= 1:
                raw = str(self.cfg.value("dual", False)).strip().lower()
                if raw in ("true", "1", "yes", "on"):
                    QTimer.singleShot(1200, lambda: self.set_dual(True, save=False))
        except Exception:
            pass

    def set_game_mode(self, on, save=True):
        on = bool(on)
        if on:
            self._ensure_tray()
            if self.tray is None:
                # 没有托盘就别把唯一的入口藏起来，否则再也叫不回来
                on = False
        was = self.game_mode
        self.game_mode = on
        if save and on != was:
            try:
                self.cfg.setValue("game_mode", on)
            except Exception:
                pass
        if on:
            self.hide()
            try:
                self.timer.stop()
            except Exception:
                pass
            try:
                self.audio.pause()
            except Exception:
                pass
            if self.tray is not None:
                self.tray.show()
                if save:
                    self.tray.showMessage("DJ桌宠", "已进入游戏模式，桌宠先躲起来。\n点托盘图标可以唤回来。",
                                          QSystemTrayIcon.Information, 2600)
        else:
            if self.tray is not None:
                self.tray.hide()
            try:
                if self.audio is None:
                    self.audio = AudioEngine(source=self.audio_src)
                    self.audio.start()
                else:
                    self.audio.resume()
            except Exception:
                pass
            if not self.timer.isActive():
                self.timer.start(16)
            self.show()
            self.raise_()

    def _tray_icon(self):
        try:
            gm = self.glasses_map.get(self.skin, True)
            return QIcon(skin_thumb(self.skin, 64, 64, glasses=gm))
        except Exception:
            return QIcon()

    def _ensure_tray(self):
        if self.tray is not None:
            return
        try:
            if not QSystemTrayIcon.isSystemTrayAvailable():
                return
        except Exception:
            return
        try:
            tray = QSystemTrayIcon(self._tray_icon(), self)
        except Exception:
            return
        tag = "" if self.slot <= 1 else " · 第%d只" % self.slot
        tray.setToolTip("DJ桌宠%s（游戏模式，点我唤回）" % tag)
        menu = QMenu()
        menu.setStyleSheet(
            "QMenu{background:#141314;color:#eceae6;border:1px solid #2b2b30;padding:4px;}"
            "QMenu::item{padding:6px 22px 6px 18px;border-radius:4px;}"
            "QMenu::item:selected{background:#d4f044;color:#141314;}"
        )
        menu.addAction("显示桌宠", self._tray_restore)
        menu.addAction("设置", self.open_settings)
        menu.addAction("重新加载音频", self._reload_audio)
        menu.addSeparator()
        menu.addAction("退出", self.close)
        tray.setContextMenu(menu)
        tray.activated.connect(self._tray_activated)
        self._tray_menu = menu
        self.tray = tray

    def _tray_restore(self):
        self.set_game_mode(False)

    def _reload_audio(self):
        """手动救命按钮：万一采集彻底没声了，点一下重建，不用重启程序。"""
        old = self.audio
        try:
            if old is not None:
                old.stop()
        except Exception:
            pass
        try:
            self.audio = AudioEngine(source=self.audio_src)
            self.audio.start()
            self._audio_wd_fails = 0
            self._audio_restart_at = time.time()
        except Exception:
            pass

    def _tray_activated(self, reason):
        if reason in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick):
            self._tray_restore()

    # ---------- 输入 ----------
    def eventFilter(self, obj, ev):
        from PySide6.QtCore import QEvent

        if ev.type() == QEvent.MouseMove:
            g = self.geometry()
            gp = ev.globalPosition().toPoint()
            hx = g.x() + C.CX
            hy = g.y() + C.BASE_Y - C.CH * 0.72
            dx = (gp.x() - hx) / 260.0
            dy = (gp.y() - hy) / 220.0
            self.gaze_t = (max(-1.0, min(1.0, dx * 1.6)), max(-1.0, min(1.0, dy * 1.6)))
            self.lean_t = max(-1.0, min(1.0, dx))
        return False

    def contextMenuEvent(self, ev):
        menu = QMenu(self)
        menu.setStyleSheet(
            "QMenu{background:#141314;color:#eceae6;border:1px solid #2b2b30;padding:4px;}"
            "QMenu::item{padding:6px 22px 6px 18px;border-radius:4px;}"
            "QMenu::item:selected{background:#d4f044;color:#141314;}"
        )
        menu.addAction("设置", self.open_settings)
        menu.addAction("重新加载音频", self._reload_audio)
        menu.addSeparator()
        menu.addAction("退出", self.close)
        menu.exec(ev.globalPos())

    def open_settings(self):
        if self.dlg is None:
            self.dlg = SettingsDialog(self)
        g = self.geometry()
        scr = QApplication.primaryScreen().availableGeometry()
        x = max(scr.left() + 8, min(g.right() - self.dlg.width(), scr.right() - self.dlg.width() - 8))
        y = g.top() - self.dlg.height() - 6
        if y < scr.top() + 8:
            y = g.bottom() + 6
        self.dlg.move(int(x), int(y))
        self.dlg.show()
        self.dlg.raise_()
        self.dlg.activateWindow()

    def set_glasses(self, on):
        """右键面板里的墨镜开关：只改当前这个形象，各记各的"""
        on = bool(on)
        self.glasses_on = on
        if hasattr(self, "glasses_map"):
            self.glasses_map[self.skin] = on
        for k, r in self._rigs.items():
            if k == self.skin:
                r.glasses = on
        self.rig.glasses = on
        try:
            key = "glasses" if self.skin == "cat" else "glasses_" + self.skin
            self.cfg.setValue(key, on)
        except Exception:
            pass
        self.update()

    # ---------- 形象 ----------
    def _tail_pool(self):
        """尾巴能打的键：柴犬的尾巴长在右屁股上，只打右边，免得整条尾巴横穿胸口"""
        return getattr(self.rig, "TAIL_TARGETS", None) or C.TAIL_TARGETS

    def _rig_for(self, key):
        key = norm_skin(key)
        rig = self._rigs.get(key)
        if rig is None:
            rig = make_rig(key)
            rig.u = C.U
            rig.glasses = getattr(self, "glasses_on", True)
            self._rigs[key] = rig
        return rig

    def skin_locked(self, key):
        """这个形象是不是还没解锁（只有黑猫默认开）"""
        return not self.unlocked.get(norm_skin(key), True)

    def unlock_skin(self, key):
        """解锁形象并记住，下次开机还在"""
        key = norm_skin(key)
        if not self.skin_locked(key):
            return False
        self.unlocked[key] = True
        try:
            self.cfg.setValue("unlock_" + key, True)
        except Exception:
            pass
        return True

    def set_skin(self, key):
        """切换形象：黑猫 / 赤柴。共用同一套动作，只换外皮"""
        key = norm_skin(key)
        if self.skin_locked(key):
            return
        if key == getattr(self, "skin", None):
            return
        old = self.rig
        rig = self._rig_for(key)
        rig.u = C.U
        want_glasses = self.glasses_map.get(key, True)
        rig.glasses = want_glasses
        self.glasses_on = want_glasses
        # 表情和姿态直接接过来，切换那一帧不会跳
        for attr in ("breath", "sway", "lean", "tilt", "energy", "eye_open", "eye_arc",
                     "pupil", "ear_droop", "ear_perk", "ear_l", "ear_r", "blink", "wink"):
            try:
                setattr(rig, attr, getattr(old, attr))
            except Exception:
                pass
        rig.gaze = old.gaze
        self.rig = rig
        self.skin = key
        try:
            self.cfg.setValue("skin", key)
        except Exception:
            pass
        if self.dlg is not None:
            try:
                self.dlg.sync_skin(key)
                self.dlg.sync_glasses(want_glasses)
            except Exception:
                pass
        self.update()

    def apply_size(self, table_w):
        """实时缩放整只桌宠；右下角锚定，别把窗口顶出屏幕。"""
        C.apply_scale(table_w)
        for r in self._rigs.values():
            r.u = C.U
        self.rig.u = C.U
        self.resize(int(round(C.WIN_W)), int(round(C.WIN_H)))
        scr = QApplication.primaryScreen().availableGeometry()
        g = self.geometry()
        x = min(g.x(), scr.right() - self.width() - 4)
        y = min(g.y(), scr.bottom() - self.height() - 4)
        self.move(int(max(scr.left() + 4, x)), int(max(scr.top() + 4, y)))
        self.cfg.setValue("size", float(C.TABLE_W))
        self.update()

    def set_audio_source(self, name):
        """设置面板里换"音源"：空串=跟随系统默认，否则钉死某台播放设备。"""
        name = (name or "").strip()
        self.audio_src = name
        try:
            self.cfg.setValue("audio_src", name)
        except Exception:
            pass
        try:
            self.audio.set_source(name)
        except Exception:
            pass

    # ---------- 左键拖动 ----------
    def mousePressEvent(self, ev):
        if ev.button() == Qt.LeftButton:
            self._drag = ev.globalPosition().toPoint() - self.frameGeometry().topLeft()
            ev.accept()

    def mouseMoveEvent(self, ev):
        if self._drag is not None and (ev.buttons() & Qt.LeftButton):
            self.move(ev.globalPosition().toPoint() - self._drag)
            ev.accept()

    def mouseReleaseEvent(self, ev):
        self._drag = None

    def keyPressEvent(self, ev):
        if ev.key() == Qt.Key_Escape:
            self.close()

    # ---------- 节拍调度 ----------
    def _strike(self, side, name, dur=0.30):
        h = self.hands[side]
        # 手还在半路上就别硬拽回来，否则爪子会抖一下
        if h["target"] and h["t"] / max(1e-6, h["dur"]) < 0.62:
            return False
        h["target"] = name
        h["t"] = 0.0
        h["dur"] = dur
        h["_lit"] = False
        return True

    def _tail_strike(self, name):
        # 没尾巴的形象（奶龙）：不甩尾巴了，让靠这边的那只手去按
        if getattr(self.rig, "TAIL_AS_HAND", False):
            x = C.PADS.get(name, (0.5, 0.0))[0]
            order = ("L", "R") if x < 0.5 else ("R", "L")
            for side in order:
                if self._strike(side, name, dur=0.24):
                    return
            return
        self.tail["target"] = name
        self.tail["t"] = 0.0

    def _pick(self, targets, pc, lane):
        """按音级选键：同一个音永远落在同一个键上，听起来才像在演奏"""
        if pc is None or pc < 0:
            key = random.choice(targets)
        else:
            i = min(len(targets) - 1, int(pc * len(targets) / 12.0))
            key = targets[i]
            if key == self._last_pick.get(lane):
                key = targets[(i + 1) % len(targets)]
        self._last_pick[lane] = key
        return key

    def _clock(self, now):
        """拍点时钟：等"听到 kick"再动手已经晚了，改用相位预测提前出手。

        引擎判定到 kick 的时刻比声音真正响晚 BEAT_LAT，所以这里先把它扣掉，
        得到"这一拍真实发生在什么时候"，再按拍长往后推，提前 45ms 出发，
        爪子接触键的那一瞬间就正好压在拍点上。
        """
        bs = getattr(self.audio, "beat_state", None)
        det, bpm = bs() if bs else (0.0, 0.0)
        if not (bpm and 60.0 <= bpm <= 185.0 and self.level > 0.05
                and det and now - det < 1.4):
            # 没歌 / 拍子不可靠：时钟停摆，退回"听到就按"
            if now - self._beat_det > 1.2:
                self._beat_t = 0.0
                self._beat_per = 0.0
            return

        per = 60.0 / bpm
        cand = det - self.beat_lat
        self._beat_det = now
        if self._beat_t <= 0.0 or self._beat_per <= 0.0:
            self._beat_t = cand
            self._beat_per = per
            self._beat_fired = cand - per
        else:
            k = round((cand - self._beat_t) / self._beat_per)
            err = cand - (self._beat_t + k * self._beat_per)
            if abs(err) > 0.20:          # 差太远：换曲或丢了一大段，直接重对
                self._beat_t = cand
            elif abs(err) < 0.11:        # 正常抖动：轻轻拉，不要抖
                self._beat_t += err * 0.35
            self._beat_per += (per - self._beat_per) * 0.25

        while self._beat_t + self._beat_per < now - 0.30:
            self._beat_t += self._beat_per
        nxt = self._beat_t + self._beat_per
        # 相位微调会把 beat_t 前后挪几十毫秒，别让同一声 kick 被按两次
        if nxt - now <= 0.045 and nxt > self._beat_fired + self._beat_per * 0.55:
            self._beat_fired = nxt
            side = "L" if self._beat_n % 2 == 0 else "R"
            self._beat_n += 1
            other = "R" if side == "L" else "L"
            tgt = C.LEFT_TARGETS if side == "L" else C.RIGHT_TARGETS
            tgt2 = C.LEFT_TARGETS if other == "L" else C.RIGHT_TARGETS
            if not self._strike(side, self._pick(tgt, self.melody_pc, side)):
                self._strike(other, self._pick(tgt2, self.melody_pc, other))

    def _snap(self, est, step, now):
        """把一次"听到"的打击落到最近的拍网格上。

        返回该网格的时刻；已经过去太久（再动手一定迟到）就返回 0。
        """
        if self._beat_per <= 0.0 or self._beat_t <= 0.0:
            return 0.0
        k = round((est - self._beat_t) / step)
        slot = self._beat_t + k * step
        if slot < now - 0.01:
            slot += step                  # 这一格已经过去了，顺到下一格，还是踩在网格上
        if slot - now > step + 0.02:
            return 0.0
        return slot

    def _on_event(self, kind, info=None, now=None):
        info = info or {}
        if kind == "kick":
            # 有可靠的拍长时交给拍点时钟（它预测得更准），否则就地按
            if self._beat_per <= 0.0:
                self._strike("L", self._pick(C.LEFT_TARGETS, self.melody_pc, "L"))
            self._spark_decor("kick")
        elif kind == "snare":
            # 鼓点的"察觉"本来就晚一拍，直接按一定迟到；对齐到拍点后再动
            if now is not None and self._beat_per > 0.0:
                pass                       # 正拍已经由拍点时钟按过了，这里只闪灯
            elif not self._strike("R", self._pick(C.RIGHT_TARGETS, self.melody_pc, "R"), dur=0.26):
                self._tail_strike(self._pick(self._tail_pool(), self.melody_pc, "T"))
            self._spark_decor("snare")
        elif kind == "hat":
            # 踩镲多半在反拍：落到最近的八分音符格子上，尾巴刚好卡进去
            slot = self._snap((now or 0.0) - self.beat_lat, self._beat_per * 0.5, now or 0.0) \
                if self._beat_per > 0.0 else 0.0
            if slot:
                self._tail_at = slot
            elif self._beat_per <= 0.0:
                self._tail_strike(self._pick(self._tail_pool(), self.melody_pc, "T"))
            self._spark_decor("hat")
        elif kind == "bass":
            # 低音换音：尾巴跟着走（尾巴正忙就不抢）
            if not self.tail["target"]:
                self._tail_strike(self._pick(self._tail_pool(), info.get("pc", -1), "T"))
        elif kind == "note":
            self.melody_pc = int(info.get("pc", self.melody_pc))
        elif kind == "chord":
            # 和弦变：整只猫歪一下
            pc = int(info.get("pc", 6))
            self.lean_t = (pc - 6) * 0.018

    # ---------- 每帧 ----------
    def tick(self):
        now = time.time()
        dt = min(0.05, now - self.last_tick)
        self.last_tick = now

        lvl, bass, mid, high = self.audio.snapshot()
        for kind, info in self.audio.drain():
            self._on_event(kind, info, now)
            self._beat_times.append(now)

        self.level += (lvl - self.level) * min(1.0, dt * 8)
        self.energy += (min(1.0, self.level * 1.15) - self.energy) * min(1.0, dt * 5)

        # 拍点时钟：预测下一拍，让爪子正好落在拍子上（比"听到再按"准得多）
        self._clock(now)

        # 尾巴排到八分格上的那一下，到点就抽
        if self._tail_at and now >= self._tail_at - 0.045:
            self._tail_strike(self._pick(self._tail_pool(), self.melody_pc, "T"))
            self._tail_at = 0.0

        # ---------- 台面音表：电平柱 / 推子 / 旋钮 / 装饰亮键 ----------
        self.bpm = self.audio.tempo() if hasattr(self.audio, "tempo") else 0.0
        try:
            spec = self.audio.spectrum()
        except Exception:
            spec = [0.0] * 8
        gain = 0.35 + 0.65 * min(1.0, lvl * 1.6)
        for i in range(8):
            tgt = min(1.0, max(0.0, spec[i] * gain))
            cur = self.led[i]
            # 上升快、回落慢，才像真的 VU
            a = 0.60 if tgt > cur else 0.16
            self.led[i] = cur + (tgt - cur) * min(1.0, dt * 60 * a)
        self.fader_v += ((self.level * 0.88 + 0.06) - self.fader_v) * min(1.0, dt * 7)
        kb = min(1.0, bass * 1.2 + self.level * 0.25)
        self.knob_lum += (kb - self.knob_lum) * min(1.0, dt * 9)
        self.knob_ang += dt * (1.6 + 3.0 * self.energy)
        for nm in list(self.decor.keys()):
            self.decor[nm] -= dt * 3.4
            if self.decor[nm] <= 0.02:
                del self.decor[nm]

        # ---------- 情绪判定 ----------
        # 声音突然变响 -> 一小段"爆发"表情（有冷却，不会来回抽）
        if lvl - self._last_lvl > 0.15 and lvl > 0.34 and now > self._drop_cool:
            self.drop_until = now + 2.4
            self._drop_cool = now + 7.0
        self._last_lvl = lvl

        if lvl > 0.05:
            self._quiet_since = now
        quiet = now - self._quiet_since

        self._beat_times = [t for t in self._beat_times if now - t < 2.0]
        density = len(self._beat_times) / 2.0          # 每秒瞬态数
        beat_age = (now - self._beat_times[-1]) if self._beat_times else 9.0

        # 想要的情绪（进/出用不同阈值，避免在边界上抖）
        if quiet > 22.0:
            want = "sleep"
        elif quiet > 5.0:
            want = "chill"
        elif self.energy > 0.60 and density > 1.5:
            want = "hype"
        elif self.energy > 0.44 and density > 1.0:
            want = "bounce"
        elif self.energy < 0.26:
            want = "chill"
        else:
            want = "groove"
        if now < self.drop_until:
            want = "drop"

        # 换脸限速：新情绪要"持续想要"一会儿才换，且一张脸至少待 8 秒
        if want != self.mood:
            if want != self._want_prev:
                self._want_since = now
                self._want_prev = want
            need = {"drop": 0.05, "hype": 1.4, "bounce": 2.4,
                    "groove": 2.8, "chill": 3.2, "sleep": 4.5}[want]
            min_age = 1.0 if want == "drop" else 8.0
            if now - self._want_since >= need and now - self.mood_t >= min_age:
                self.mood = want
                self.mood_t = now
        else:
            self._want_prev = want

        forced = os.environ.get("DJPET_FORCE_MOOD")
        if forced in ("sleep", "chill", "groove", "bounce", "hype", "drop"):
            self.mood = forced

        # 眼睛永远圆睁，只靠瞳孔大小 / 耳朵角度 / 歪头区分情绪
        FACE = {
            "sleep":  (1.00, 1.30, 0.95, 0.00),   # 睁眼 瞳孔 耷拉 前竖
            "chill":  (1.02, 1.15, 0.50, 0.00),
            "groove": (1.02, 1.00, 0.10, 0.00),
            "bounce": (1.06, 0.94, 0.00, 0.22),
            "hype":   (1.14, 0.82, 0.00, 0.50),
            "drop":   (1.26, 0.62, 0.00, 0.72),
        }
        t_open, t_pupil, t_droop, t_perk = FACE[self.mood]
        t_arc = 0.0

        # 慢慢过渡，别抽搐
        k = min(1.0, dt * 2.4)
        self.eye_open += (t_open - self.eye_open) * k
        self.pupil += (t_pupil - self.pupil) * k
        self.ear_droop += (t_droop - self.ear_droop) * min(1.0, dt * 1.8)
        self.ear_perk += (t_perk - self.ear_perk) * min(1.0, dt * 1.8)
        self.eye_arc += (t_arc - self.eye_arc) * min(1.0, dt * (14.0 if t_arc else 6.0))

        TILT = {"sleep": 0.085, "chill": 0.032, "groove": 0.0,
                "bounce": 0.0, "hype": -0.012, "drop": -0.022}
        self.mood_tilt += (TILT[self.mood] - self.mood_tilt) * min(1.0, dt * 1.6)

        bpm = self.audio.tempo() if hasattr(self.audio, "tempo") else 0.0
        if bpm and 55.0 < bpm < 190.0:
            beat_hz = min(3.0, max(0.9, bpm / 60.0)) * (0.9 + self.energy * 0.4)
        else:
            beat_hz = 1.9 + self.energy * 2.2
        self.breath_ph += dt * (1.4 + self.energy * 1.2)
        self.sway_ph += dt * beat_hz

        rig = self.rig
        rig.breath = math.sin(self.breath_ph) * (0.5 + self.energy * 0.5)
        rig.sway = math.sin(self.sway_ph * 2 * math.pi * 0.5) * (0.25 + self.energy * 0.55)
        rig.energy = self.energy
        rig.happy = max(0.0, self.energy - 0.55) * 0.9
        rig.ear_l = max(0.0, math.sin(self.sway_ph * 7.0)) * (0.25 + self.energy * 0.7)
        rig.ear_r = max(0.0, math.sin(self.sway_ph * 7.0 + 2.1)) * (0.25 + self.energy * 0.7)
        rig.eye_open = self.eye_open
        rig.eye_arc = self.eye_arc
        rig.pupil = self.pupil
        rig.ear_droop = self.ear_droop
        rig.ear_perk = self.ear_perk
        rig.gaze = (
            self.gaze[0] + (self.gaze_t[0] - self.gaze[0]) * min(1.0, dt * 6),
            self.gaze[1] + (self.gaze_t[1] - self.gaze[1]) * min(1.0, dt * 6),
        )
        self.lean += (getattr(self, "lean_t", 0.0) - self.lean) * min(1.0, dt * 3)
        rig.lean = self.lean
        rig.tilt = (-self.lean * 0.05
                    + math.sin(self.sway_ph * 2 * math.pi) * 0.02 * self.energy
                    + self.mood_tilt)

        rig.blink = 0.0
        rig.wink = 0.0

        # 手部动画
        for side in ("L", "R"):
            h = self.hands[side]
            if h["target"]:
                h["t"] += dt
                p = h["t"] / h["dur"]
                if p >= 1.0:
                    h["target"] = None
                    h["press"] = 0.0
                else:
                    if p < 0.18:
                        w = ease(p / 0.18)
                    elif p < 0.55:
                        w = 1.0
                    else:
                        w = ease((1.0 - p) / 0.45)
                    h["w"] = w
                    h["press"] = 1.0 if 0.15 < p < 0.58 else 0.0

        # 尾巴
        tl = self.tail
        if tl["target"]:
            tl["t"] += dt
            p = tl["t"] / tl["dur"]
            if p >= 1.0:
                tl["target"] = None
                tl["k"] = 0.0
            else:
                if p < 0.2:
                    tl["k"] = ease(p / 0.2)
                elif p < 0.62:
                    tl["k"] = 1.0
                else:
                    tl["k"] = ease((1.0 - p) / 0.38)

        # ---------- 灯光 ----------
        for k in list(self.flash.keys()):
            self.flash[k] -= dt * 3.6
            if self.flash[k] <= 0.01:
                del self.flash[k]

        playing = self.level > 0.06
        bpm_l = self.audio.tempo() if hasattr(self.audio, "tempo") else 0.0
        if playing:
            if bpm_l and 55.0 < bpm_l < 190.0:
                rpm = 0.55 + bpm_l / 120.0 + self.energy * 1.5      # 转/秒，跟速度走
            else:
                rpm = 1.1 + self.energy * 2.0
        else:
            rpm = 0.0
        self.spin = (self.spin + rpm * 2.0 * math.pi * dt) % (2.0 * math.pi)

        # 缝隙光的跳动：越嗨越快
        spd = 0.8 + self.energy * 3.2 + (min(2.0, bpm_l / 120.0) if bpm_l and 55.0 < bpm_l < 190.0 else 0.0)
        self.light_ph = (self.light_ph + dt * spd) % 1000.0

        want_halo = 1.0 if self.mood in ("hype", "drop") else 0.0
        self.halo += (want_halo - self.halo) * min(1.0, dt * 2.2)
        self.pulse = max(0.0, self.pulse - dt * 3.2)

        # 手按下 / 尾巴压到键的那一帧点火
        for side in ("L", "R"):
            h = self.hands[side]
            if h.get("press") and h["target"]:
                if not h.get("_lit"):
                    h["_lit"] = True
                    self.flash[h["target"]] = 1.0
                    self.pulse = 1.0
            else:
                h["_lit"] = False
        tl = self.tail
        if tl["target"] and tl["k"] > 0.88:
            if not tl.get("_lit"):
                tl["_lit"] = True
                self.flash[tl["target"]] = 1.0
                self.pulse = 1.0
        elif not tl["target"]:
            tl["_lit"] = False

        self.update()

    # ---------- 绘制 ----------
    def paintEvent(self, ev):
        pr = QPainter(self)
        pr.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform, True)

        rig = self.rig
        # 1) 猫（身体在前，台面会盖住下半身）
        rig.draw_body(pr)
        # 2) 台面
        pr.drawPixmap(QRectF(0, C.DECK_TOP, C.TABLE_W, C.TABLE_H), self.deck, QRectF(self.deck.rect()))
        # 2.2) 台面上的电平柱 / 小屏 / 推子 / 旋钮 / 装饰亮键
        self._draw_deck_ui(pr)
        # 2.5) 转盘旋转 + 缝隙光
        self._draw_platters(pr)
        # 2.6) 击打余辉：键本身的亮（会被爪子挡住，符合遮挡关系）
        for name, k in list(self.flash.items()):
            self._draw_flash_core(pr, name, k)
        # 3) 按下的键发亮
        for side in ("L", "R"):
            h = self.hands[side]
            if h.get("press") and h["target"]:
                self._glow(pr, h["target"], 1.0)
        if self.tail["target"] and self.tail["k"] > 0.85:
            self._glow(pr, self.tail["target"], 0.85)
        # 4) 尾巴（压在台面上）
        def _draw_tail():
            if self.tail["target"]:
                rig.draw_tail(pr, pad_pos(self.tail["target"]), self.tail["k"],
                              press=1.0 if self.tail["k"] > 0.9 else 0.0)
            else:
                rig.draw_tail(pr)

        over_arms = bool(getattr(rig, "TAIL_OVER_ARMS", False))
        if not over_arms:
            _draw_tail()
        # 5) 手：默认一边一只按在左右两个转盘上，打拍子时抬起来去够别的键
        for sgn, side in ((-1.0, "L"), (1.0, "R")):
            h = self.hands[side]
            rest = pad_pos(h["rest"])
            if h["target"]:
                w = h.get("w", 0.0)
                tgt = pad_pos(h["target"])
                pos = QPointF(rest.x() + (tgt.x() - rest.x()) * w,
                              rest.y() + (tgt.y() - rest.y()) * w)
                press = 1.0 if h.get("press") else 0.0
            else:
                pos = rest
                press = 0.0
            rig.draw_arm(pr, sgn, pos, press)
        if over_arms:
            _draw_tail()

        # 6) 光的余晖：只有柔光，压在爪子上（像光从指缝里漏出来）
        for name, k in list(self.flash.items()):
            self._draw_flash_bleed(pr, name, k)

        pr.end()

    # ---------- 台面装饰件：电平柱 / 屏幕 / 推子 / 旋钮 / 装饰亮键 ----------
    def _ui_avg(self, nx, ny, r=2):
        img = self._deck_img
        cx, cy = int(nx * img.width()), int(ny * img.height())
        acc = [0, 0, 0]
        n = 0
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                x = min(img.width() - 1, max(0, cx + dx))
                y = min(img.height() - 1, max(0, cy + dy))
                c = img.pixelColor(x, y)
                acc[0] += c.red()
                acc[1] += c.green()
                acc[2] += c.blue()
                n += 1
        return QColor(acc[0] // n, acc[1] // n, acc[2] // n)

    def _sample_ui_colors(self):
        """从底图上取色，重绘的件才能和原画一个色调"""
        self._c_panel = self._ui_avg(0.398, 0.560)
        self._c_pan = []
        for f in C.FADERS:
            # 取两条刻度之间的空白，避免把刻度线颜色带进来
            self._c_pan.append((self._ui_avg(f["cx"] - 0.0235, 0.5855, 2),
                                self._ui_avg(f["cx"] + 0.0235, 0.5855, 2)))
        self._c_slot = self._ui_avg(C.FADERS[0]["cx"], 0.558)
        self._c_tick = self._ui_avg(C.FADERS[0]["cx"] - 0.0135, 0.5425, 1)
        self._c_hand = self._ui_avg(C.FADERS[0]["cx"], 0.6330)
        self._c_stripe = self._ui_avg(C.FADERS[0]["cx"], 0.6080, 1)
        self._c_bezel = self._ui_avg(C.BEZEL[0] + 0.0015, C.BEZEL[1] + 0.0015, 1)
        self._led_col = {}
        for side in ("L", "R"):
            x0, x1 = C.LED[side]
            col = []
            for i in range(8):
                y = C.LED["y_top"] + i * C.LED["pitch"] + C.LED["h"] * 0.5
                col.append(self._ui_avg((x0 + x1) * 0.5, y, 1))
            self._led_col[side] = col

    def _decor_items(self):
        """从来不会被按到的亮键（含中间最上面两个蓝键、两条橙灯条）"""
        cache = getattr(self, "_decor_cache", None)
        if cache:
            return cache
        items = []
        w, h = C.DECOR_SIZE
        for row, ys in enumerate(C.DECOR_ROW_Y):
            for i, x in enumerate(C.DECOR_ROW_X[row]):
                items.append((f"b{row}{i}a", x, ys, w, h))
                items.append((f"b{row}{i}b", C.KNOB_MIRROR - x, ys, w, h))
        bx, by, bw, bh = C.DECOR_BAR
        items.append(("bar_a", bx, by, bw, bh))
        items.append(("bar_b", C.KNOB_MIRROR - bx, by, bw, bh))
        for nm in ("C1", "C2"):
            px, py = C.PADS[nm]
            items.append((nm, px, py, C.PAD_SIZE[0], C.PAD_SIZE[1]))
        self._decor_cache = items
        # 亮键配色跟台面一致：蓝 / 粉 / 紫 / 橙，左右对称同色
        pal = [QColor(120, 145, 255), QColor(242, 138, 232),
               QColor(172, 138, 255), QColor(255, 166, 102)]
        self._decor_col = {}
        for name, nx, ny, nw, nh in items:
            if name.startswith("bar"):
                self._decor_col[name] = QColor(255, 150, 70)
                continue
            if name in ("C1", "C2"):
                self._decor_col[name] = QColor(*C.PURPLE)
                continue
            row = 0 if name.startswith("b0") else 1
            col = int(name[2])
            self._decor_col[name] = pal[(col + row * 2) % len(pal)]
        return items
        return items

    def _spark_decor(self, kind):
        items = [it for it in self._decor_items() if not it[0].startswith("bar")]
        n = {"kick": 3, "snare": 2, "hat": 4}.get(kind, 2)
        for it in random.sample(items, min(n, len(items))):
            self.decor[it[0]] = 1.0
        self.decor["bar_a"] = 1.0
        self.decor["bar_b"] = 1.0

    def _draw_deck_ui(self, pr):
        if self.level > 0.02 or any(v > 0.02 for v in self.decor.values()):
            self._draw_led(pr)
            self._draw_faders(pr)
            self._draw_decor(pr, None)
        self._draw_screen(pr)
        self._draw_knobs(pr)

    def _draw_led(self, pr):
        x0 = y0 = 0
        pr.save()
        pr.setPen(Qt.NoPen)
        h = C.LED["h"]
        for side in ("L", "R"):
            lx0, lx1 = C.LED[side]
            # 先用面板底色把原来烘焙进去的灯条盖掉
            pr.setBrush(self._c_panel)
            pr.drawRect(QRectF(lx0 * C.TABLE_W - 1.0,
                               C.DECK_TOP + (C.LED["y_top"] - 0.004) * C.TABLE_H,
                               (lx1 - lx0) * C.TABLE_W + 2.0,
                               (8 * C.LED["pitch"] + 0.008) * C.TABLE_H))
            for i in range(8):
                v = self.led[i]
                ny = C.LED["y_top"] + i * C.LED["pitch"]
                r = QRectF(lx0 * C.TABLE_W, C.DECK_TOP + ny * C.TABLE_H,
                           (lx1 - lx0) * C.TABLE_W, h * C.TABLE_H)
                base = self._led_col[side][i]
                lit = QColor(
                    min(255, int(base.red() + (255 - base.red()) * 0.55 * v)),
                    min(255, int(base.green() + (255 - base.green()) * 0.55 * v)),
                    min(255, int(base.blue() + (255 - base.blue()) * 0.55 * v)),
                    int(255 * (0.16 + 0.84 * v)),
                )
                # 外发光
                pr.setCompositionMode(QPainter.CompositionMode_Plus)
                gl = QColor(base)
                gl.setAlpha(int(90 * v))
                pr.setBrush(gl)
                pr.drawRoundedRect(r.adjusted(-2.0, -1.6, 2.0, 1.6), 3.0, 3.0)
                pr.setCompositionMode(QPainter.CompositionMode_SourceOver)
                pr.setBrush(lit)
                pr.drawRoundedRect(r, 2.2, 2.2)
        pr.restore()

    def _draw_faders(self, pr):
        y0, y1 = C.FADER_TRAVEL
        W, H = C.TABLE_W, C.TABLE_H
        hw = 0.0190          # 手柄半宽
        hh = 0.0500          # 手柄高
        pr.save()
        for idx, f in enumerate(C.FADERS):
            cx = f["cx"]
            # 1) 用左右取样的面板色铺一层，盖掉原图里的旧通道
            c_l, c_r = self._c_pan[idx]
            grad = QLinearGradient(QPointF((cx - 0.026) * W, 0), QPointF((cx + 0.026) * W, 0))
            a_l, a_r = QColor(c_l), QColor(c_r)
            e_l, e_r = QColor(c_l), QColor(c_r)
            e_l.setAlpha(0)
            e_r.setAlpha(0)
            grad.setColorAt(0.00, e_l)
            grad.setColorAt(0.10, a_l)
            grad.setColorAt(0.90, a_r)
            grad.setColorAt(1.00, e_r)
            pr.setPen(Qt.NoPen)
            pr.setBrush(QBrush(grad))
            pr.drawRect(QRectF((cx - 0.026) * W, C.DECK_TOP + (y0 - 0.016) * H,
                               0.052 * W, (y1 - y0 + 0.034) * H))
            # 2) 刻度线
            pen = QPen(QColor(150, 152, 162, 165))
            pen.setWidthF(max(0.7, W * 0.0012))
            pr.setPen(pen)
            for i in range(9):
                ty = C.DECK_TOP + (y0 + (y1 - y0) * i / 8.0) * H
                pr.drawLine(QPointF((cx - 0.0205) * W, ty), QPointF((cx - 0.0042) * W, ty))
                pr.drawLine(QPointF((cx + 0.0042) * W, ty), QPointF((cx + 0.0205) * W, ty))
            # 3) 滑轨
            pr.setPen(Qt.NoPen)
            pr.setBrush(QColor(15, 16, 19))
            pr.drawRoundedRect(QRectF((cx - 0.0028) * W, C.DECK_TOP + (y0 - 0.012) * H,
                                      0.0056 * W, (y1 - y0 + 0.024) * H), 1.2, 1.2)
            # 4) 手柄
            v = self.fader_v
            hy = y1 - (y1 - y0) * v
            hr = QRectF((cx - hw) * W, C.DECK_TOP + (hy - hh * 0.5) * H, hw * 2 * W, hh * H)
            body = QLinearGradient(hr.topLeft(), hr.bottomLeft())
            body.setColorAt(0.00, QColor(34, 35, 40))
            body.setColorAt(0.16, QColor(58, 61, 71))
            body.setColorAt(0.42, QColor(46, 49, 58))
            body.setColorAt(0.86, QColor(30, 31, 36))
            body.setColorAt(1.00, QColor(14, 14, 17))
            pr.setBrush(QBrush(body))
            pr.drawRoundedRect(hr, hw * W * 0.30, hw * W * 0.30)
            # 白色高光条（原画里最亮的一道）
            stripe = QRectF(hr.left() + hr.width() * 0.045,
                            hr.top() + hr.height() * 0.235,
                            hr.width() * 0.91, max(1.2, hr.height() * 0.115))
            pr.setBrush(QColor(238, 239, 244, 235))
            pr.drawRoundedRect(stripe, stripe.height() * 0.45, stripe.height() * 0.45)
            # 上下边缘的暗线
            pen = QPen(QColor(6, 6, 8, 210))
            pen.setWidthF(max(0.7, W * 0.0013))
            pr.setPen(pen)
            pr.setBrush(Qt.NoBrush)
            pr.drawRoundedRect(hr, hw * W * 0.30, hw * W * 0.30)
            pr.drawLine(QPointF(hr.left() + 1.0, hr.bottom() - 0.6),
                        QPointF(hr.right() - 1.0, hr.bottom() - 0.6))
        pr.restore()
        pr.restore()

    def _draw_screen(self, pr):
        x0, y0, x1, y1 = C.SCREEN
        bx0, by0, bx1, by1 = C.BEZEL
        W, H = C.TABLE_W, C.TABLE_H
        X0, X1 = x0 * W, x1 * W
        Y0, Y1 = C.DECK_TOP + y0 * H, C.DECK_TOP + y1 * H
        w, h = X1 - X0, Y1 - Y0
        pr.save()
        # 外框
        pr.setPen(Qt.NoPen)
        pr.setBrush(self._c_bezel.darker(135))
        pr.drawRoundedRect(QRectF(bx0 * W, C.DECK_TOP + by0 * H,
                                  (bx1 - bx0) * W, (by1 - by0) * H), 2.0, 2.0)
        # 屏底
        pr.setBrush(QColor(9, 16, 26))
        pr.drawRoundedRect(QRectF(X0, Y0, w, h), 1.4, 1.4)

        # 顶部一条波形走带
        n = max(6, int(w / 3.2))
        bw = w / n
        for i in range(n):
            ph = self.light_ph * 1.6 + i * 0.7
            amp = (0.16 + 0.84 * self.level) * (0.35 + 0.65 * abs(math.sin(ph)))
            bh = h * 0.20 * amp
            pr.setBrush(QColor(60, 170, 240, 200))
            pr.drawRect(QRectF(X0 + i * bw + bw * 0.18, Y0 + h * 0.10 - bh / 2 + h * 0.10,
                               max(0.8, bw * 0.5), max(1.0, bh)))

        # BPM
        bpm = int(round(self.bpm)) if self.bpm else 0
        txt = f"{bpm:3d}" if bpm else "---"
        f = QFont()
        try:
            f.setFamilies(["Consolas", "Menlo", "Monaco", "Courier New"])
        except Exception:
            f.setFamily("Consolas")
        f.setPixelSize(max(6, int(h * 0.46)))
        f.setBold(True)
        pr.setFont(f)
        pr.setPen(QColor(120, 225, 255))
        pr.drawText(QRectF(X0 + w * 0.05, Y0 + h * 0.34, w * 0.46, h * 0.62),
                    Qt.AlignLeft | Qt.AlignVCenter, txt)
        # 情绪
        mood_txt = {"sleep": "SLP", "chill": "CHL", "groove": "GRV",
                    "bounce": "BNC", "hype": "HYP", "drop": "DRP"}.get(self.mood, "---")
        mc = {"sleep": (150, 180, 210), "chill": (110, 210, 190), "groove": (200, 235, 110),
              "bounce": (255, 215, 110), "hype": (255, 150, 90),
              "drop": (235, 120, 240)}.get(self.mood, (200, 200, 200))
        f3 = QFont()
        try:
            f3.setFamilies(["Consolas", "Menlo", "Monaco", "Courier New"])
        except Exception:
            f3.setFamily("Consolas")
        f3.setPixelSize(max(5, int(h * 0.30)))
        f3.setBold(True)
        pr.setFont(f3)
        pr.setPen(QColor(*mc))
        pr.drawText(QRectF(X0 + w * 0.47, Y0 + h * 0.38, w * 0.50, h * 0.56),
                    Qt.AlignRight | Qt.AlignVCenter, mood_txt)
        pr.restore()

    def _draw_knobs(self, pr):
        rx = C.KNOB_CAP_R[0] * C.TABLE_W
        ry = C.KNOB_CAP_R[1] * C.TABLE_W
        ang = self.knob_ang
        lum = max(0.0, min(1.0, self.knob_lum))
        if lum <= 0.03:
            return
        pr.save()
        pr.setCompositionMode(QPainter.CompositionMode_Plus)
        pr.setBrush(Qt.NoBrush)
        pen = QPen(QColor(235, 230, 255, int(150 * lum)))
        pen.setWidthF(max(0.8, rx * 0.20))
        pen.setCapStyle(Qt.RoundCap)
        pr.setPen(pen)
        for i in range(5):
            cy = C.KNOB_CAP_Y[i]
            # 每个旋钮给个不同的初始角度，看起来才像各自拧在不同位置
            for j, cx in enumerate((C.KNOB_CAP_XL[i], C.KNOB_MIRROR - C.KNOB_CAP_XL[i])):
                c = QPointF(cx * C.TABLE_W, C.DECK_TOP + cy * C.TABLE_H)
                a0 = -1.5708 + (i * 0.55 + j * 1.9) % 2.2 - 1.1
                ca, sa = math.cos(ang + a0), math.sin(ang + a0)
                pr.drawLine(QPointF(c.x() + ca * rx * 0.34, c.y() + sa * ry * 0.34),
                            QPointF(c.x() + ca * rx * 0.90, c.y() + sa * ry * 0.90))
        pr.restore()

    def _draw_decor(self, pr, _):
        W, H = C.TABLE_W, C.TABLE_H
        pr.save()
        pr.setPen(Qt.NoPen)
        for name, nx, ny, nw, nh in self._decor_items():
            v = self.decor.get(name, 0.0)
            if v <= 0.02:
                continue
            rect = QRectF(nx * W - nw * W / 2, C.DECK_TOP + ny * H - nh * H / 2, nw * W, nh * H)
            base = self._decor_col.get(name, QColor(*C.PURPLE))
            pr.setCompositionMode(QPainter.CompositionMode_Plus)
            gl = QColor(base)
            gl.setAlpha(int(78 * v))
            pr.setBrush(gl)
            pr.drawRoundedRect(rect.adjusted(-2.8, -2.4, 2.8, 2.4), 3.2, 3.2)
            pr.setCompositionMode(QPainter.CompositionMode_SourceOver)
            core = QColor(int(base.red() + (255 - base.red()) * 0.34 * v),
                          int(base.green() + (255 - base.green()) * 0.34 * v),
                          int(base.blue() + (255 - base.blue()) * 0.34 * v),
                          int(22 + 105 * v))
            pr.setBrush(core)
            pr.drawRoundedRect(rect, 2.2, 2.2)
        pr.restore()

    def _draw_platters(self, pr):
        """唱片面真正旋转；光从盘面的缝隙/沟槽里漏出来"""
        a = C.JOG_RAD * C.TABLE_W
        sq = C.JOG_SQUASH
        k = ((0.26 + 0.46 * self.halo) * (0.55 + 0.45 * self.pulse)
             * min(1.0, 0.28 + self.level * 2.2) * (0.65 + 0.85 * self.energy))
        for name in ("JOGL", "JOGR"):
            side = "L" if name == "JOGL" else "R"
            nx, ny = C.JOG_C[side]
            c = QPointF(nx * C.TABLE_W, C.DECK_TOP + ny * C.TABLE_H)
            px = self.jog[side]

            # 0) 盘外的一层薄雾（光透出来的余晖）
            if k > 0.02:
                self._disc_bloom(pr, c, a, sq, k)

            # 1) 唱片面自己在转
            pr.save()
            pr.translate(c)
            pr.scale(1.0, sq)
            pr.rotate(math.degrees(self.spin))
            pr.drawPixmap(QRectF(-a, -a, 2 * a, 2 * a), px,
                          QRectF(0, 0, px.width(), px.height()))
            pr.restore()

            # 2) 场景顶光固定照在盘上（盘转，光不转）
            pr.save()
            pr.translate(c)
            disc = QPainterPath()
            disc.addEllipse(QPointF(0, 0), a * 0.995, a * 0.995 * sq)
            pr.setClipPath(disc)
            g2 = QRadialGradient(QPointF(-a * 0.20, -a * 0.80 * sq), a * 1.65)
            g2.setColorAt(0.00, QColor(255, 255, 255, 34))
            g2.setColorAt(0.50, QColor(255, 255, 255, 14))
            g2.setColorAt(1.00, QColor(255, 255, 255, 0))
            pr.fillPath(disc, QBrush(g2))
            pr.restore()

            # 3) 从缝隙里漏出来的光
            if k > 0.02:
                self._disc_seam_light(pr, c, a, sq, k)

    def _disc_bloom(self, pr, c, a, sq, k):
        """光从盘缝漏出来往上扩散的雾（不做环形光圈）"""
        R, G, B = C.PURPLE
        pr.save()
        pr.translate(c)
        pr.setCompositionMode(QPainter.CompositionMode_Plus)
        pr.setPen(Qt.NoPen)

        # 盘边极淡底雾，避免盘和台面脱开
        g0 = QRadialGradient(QPointF(0, 0), a * 1.26)
        g0.setColorAt(0.00, QColor(R, G, B, 0))
        g0.setColorAt(0.76, QColor(R, G, B, 0))
        g0.setColorAt(0.92, QColor(R, G, B, int(14 * k)))
        g0.setColorAt(1.00, QColor(R, G, B, 0))
        pr.setBrush(QBrush(g0))
        pr.drawEllipse(QPointF(0, 0), a * 1.26, a * 1.26 * sq)

        # 整圈盘缝的雾：一圈都亮，不再只有上沿
        g1 = QRadialGradient(QPointF(0, 0), a * 1.34)
        g1.setColorAt(0.00, QColor(R, G, B, 0))
        g1.setColorAt(0.70, QColor(R, G, B, 0))
        g1.setColorAt(0.79, QColor(R, G, B, int(26 * k)))
        g1.setColorAt(0.87, QColor(R, G, B, int(21 * k)))
        g1.setColorAt(1.00, QColor(R, G, B, 0))
        pr.setBrush(QBrush(g1))
        pr.drawEllipse(QPointF(0, 0), a * 1.34, a * 1.34 * sq)

        # 上沿再额外往上拖一团，光才像被"带"起来
        g2 = QRadialGradient(QPointF(0, -a * 1.00 * sq), a * 0.95)
        g2.setColorAt(0.00, QColor(R, G, B, int(34 * k)))
        g2.setColorAt(0.45, QColor(R, G, B, int(13 * k)))
        g2.setColorAt(1.00, QColor(R, G, B, 0))
        pr.setBrush(QBrush(g2))
        pr.drawEllipse(QPointF(0, -a * 1.00 * sq), a * 0.95, a * 0.78 * sq)
        pr.restore()

    def _glow_ring(self, pr, rx, ry, col, width, alpha):
        R, G, B = col
        for i in range(4):
            pen = QPen(QColor(R, G, B, int(alpha * (0.38 ** i))))
            pen.setWidthF(width * (1.0 + i * 2.0))
            pr.setPen(pen)
            pr.setBrush(Qt.NoBrush)
            pr.drawEllipse(QPointF(0, 0), rx, ry)

    def _disc_seam_light(self, pr, c, a, sq, k):
        """从盘面缝隙里往上散出来的紫光（不旋转）"""
        col = C.PURPLE
        R, G, B = col
        pr.save()
        pr.translate(c)
        pr.setCompositionMode(QPainter.CompositionMode_Plus)

        # 1) 缝里的亮线：整圈都有，上沿再叠一层更亮的
        pr.setBrush(Qt.NoBrush)
        pen = QPen(QColor(R, G, B, int(100 * k)))
        pen.setWidthF(0.9)
        pr.setPen(pen)
        pr.drawEllipse(QPointF(0, 0), a * 0.996, a * 0.996 * sq)
        for ar, wd, al in ((0.996, 1.5, 190), (1.012, 3.4, 66), (1.032, 6.6, 22)):
            pen = QPen(QColor(R, G, B, int(al * k)))
            pen.setWidthF(wd)
            pr.setPen(pen)
            r = a * ar
            pr.drawEllipse(QPointF(0, 0), r, r * sq)
        # 上沿溢光更浓一点，整圈不至于太"灯管"
        for ar, wd, al in ((0.998, 2.0, 120), (1.014, 4.2, 40)):
            pen = QPen(QColor(R, G, B, int(al * k)))
            pen.setWidthF(wd)
            pr.setPen(pen)
            r = a * ar
            pr.drawArc(QRectF(-r, -r * sq, 2 * r, 2 * r * sq), int(16 * 16), int(148 * 16))

        # 2) 沿缝往上飘的光丝：整圈都有，越靠顶部越高；越嗨跳得越快、越亮
        ph = self.light_ph
        n = 24
        rise = a * (0.26 + 0.17 * self.energy)
        for i in range(n):
            # 不规则抖动，避免排成梳子
            jt = (math.sin(i * 12.9898) * 43758.5453) % 1.0
            jt2 = (math.sin(i * 78.233) * 12345.6789) % 1.0
            t = (i + 0.55 * jt) / (n - 1.0)
            ang = 2.0 * math.pi * t                 # 整圈
            ux, uy = math.cos(ang), math.sin(ang)
            upf = max(0.0, -uy)                     # 顶部 1，底部 0
            base = QPointF(a * 0.992 * ux, a * 0.992 * sq * uy)
            fl = 0.60 + 0.40 * math.sin(ph * (2.6 + 1.8 * jt) + i * 1.7)
            fl = max(0.42, fl)
            hh = rise * (0.45 + 1.05 * jt2) * (0.58 + 0.42 * upf) * (0.7 + 0.55 * fl)
            # 方向：径向往外 + 往上拽，底部的光也是朝上冒，不是往下滴
            dx, dy = ux * 0.42, uy * 0.42 - 1.00
            dl = math.hypot(dx, dy) or 1.0
            dx, dy = dx / dl, dy / dl
            drift = a * 0.030 * math.sin(ph * 1.7 + i * 0.9)
            top = QPointF(base.x() + dx * hh + drift, base.y() + dy * hh)
            alp = 225 * k * fl

            # 三层：外雾 -> 中层 -> 亮芯，才像从缝里溢出来的气
            for wd, mul in ((a * 0.105, 0.30), (a * 0.052, 0.62), (a * 0.018, 1.0)):
                g2 = QLinearGradient(base, top)
                g2.setColorAt(0.00, QColor(min(255, R + 34), min(255, G + 28), 255, int(alp * mul)))
                g2.setColorAt(0.40, QColor(R, G, B, int(alp * mul * 0.40)))
                g2.setColorAt(1.00, QColor(R, G, B, 0))
                pen = QPen(QBrush(g2), max(1.0, wd))
                pen.setCapStyle(Qt.RoundCap)
                pr.setPen(pen)
                pr.drawLine(base, top)

            # 缝口的一小团亮，让每一缕都有"发源点"
            bgr = QRadialGradient(base, max(1.4, a * 0.055))
            bgr.setColorAt(0.00, QColor(min(255, R + 60), min(255, G + 52), 255, int(alp * 0.85)))
            bgr.setColorAt(1.00, QColor(R, G, B, 0))
            pr.setPen(Qt.NoPen)
            pr.setBrush(QBrush(bgr))
            pr.drawEllipse(base, max(1.4, a * 0.055), max(1.4, a * 0.055))

        # 3) 从缝里飘升的光点：整圈都在往上飘、边升边淡
        pr.setPen(Qt.NoPen)
        m = 14
        for i in range(m):
            jt = (math.sin((i + 3) * 45.164) * 24634.6345) % 1.0
            ang = 2.0 * math.pi * ((i + 0.4 * jt) / m)
            ux, uy = math.cos(ang), math.sin(ang)
            upf = max(0.0, -uy)
            hgt = a * (0.34 + 0.40 * jt) * (0.62 + 0.38 * upf) * (0.75 + 0.45 * self.energy)
            cyc = 0.55 + 0.55 * jt
            p = (ph * cyc * 0.55 + i * 0.41) % 1.0
            bx = ux * a * 0.99
            by = uy * a * 0.99 * sq
            cx = bx + ux * a * 0.03 + a * 0.05 * math.sin(p * 5.0 + i)
            cy = by - hgt * p
            al = int(170 * k * math.sin(math.pi * min(1.0, p)) ** 0.8)
            if al <= 3:
                continue
            gr = QRadialGradient(QPointF(cx, cy), max(1.4, a * 0.058))
            gr.setColorAt(0.00, QColor(min(255, R + 40), min(255, G + 34), 255, al))
            gr.setColorAt(0.45, QColor(R, G, B, int(al * 0.45)))
            gr.setColorAt(1.00, QColor(R, G, B, 0))
            pr.setBrush(QBrush(gr))
            pr.drawEllipse(QPointF(cx, cy), max(1.4, a * 0.058), max(1.4, a * 0.058))
        pr.restore()

    def _draw_flash_core(self, pr, name, k):
        """键本体被点亮：这一层画在爪子下面，会被手掌正常挡住"""
        if name.startswith("JOG"):
            return
        p = pad_pos(name)
        w = C.PAD_SIZE[0] * C.TABLE_W
        h = C.PAD_SIZE[1] * C.TABLE_H
        rad = max(w, h) * (0.55 + 0.35 * k)
        grad = QRadialGradient(p, rad)
        grad.setColorAt(0.0, QColor(255, 255, 235, int(120 * k)))
        grad.setColorAt(0.40, QColor(224, 250, 120, int(70 * k)))
        grad.setColorAt(1.0, QColor(212, 240, 68, 0))
        pr.setPen(Qt.NoPen)
        pr.setBrush(QBrush(grad))
        pr.drawEllipse(p, rad, rad)
        pr.setBrush(QColor(255, 255, 245, int(235 * k)))
        pr.drawRoundedRect(QRectF(p.x() - w / 2, p.y() - h / 2, w, h), 3, 3)
        pen = QPen(QColor(255, 255, 255, int(200 * k)))
        pen.setWidthF(1.0)
        pr.setPen(pen)
        pr.setBrush(Qt.NoBrush)
        pr.drawRoundedRect(QRectF(p.x() - w / 2, p.y() - h / 2, w, h), 3, 3)

    def _draw_flash_bleed(self, pr, name, k):
        """按键四周漏出来的柔光：不含键的实体，所以不会盖在爪子上面"""
        if name.startswith("JOG"):
            return
        p = pad_pos(name)
        w = C.PAD_SIZE[0] * C.TABLE_W
        h = C.PAD_SIZE[1] * C.TABLE_H
        rad = max(w, h) * (0.88 + 0.58 * k)
        grad = QRadialGradient(p, rad)
        # 中间留空，只在爪子边缘漏一圈光，爪子本身不会被染绿
        grad.setColorAt(0.00, QColor(226, 250, 130, 0))
        grad.setColorAt(0.36, QColor(226, 250, 130, int(12 * k)))
        grad.setColorAt(0.64, QColor(212, 240, 68, int(36 * k)))
        grad.setColorAt(1.00, QColor(212, 240, 68, 0))
        pr.setPen(Qt.NoPen)
        pr.setBrush(QBrush(grad))
        pr.drawEllipse(p, rad, rad)

    def _glow(self, pr, name, k):
        p = pad_pos(name)
        w = C.PAD_SIZE[0] * C.TABLE_W
        h = C.PAD_SIZE[1] * C.TABLE_H
        col = QColor(*C.LIME)
        col.setAlphaF(0.55 * k)
        pr.setPen(Qt.NoPen)
        pr.setBrush(col)
        pr.drawRoundedRect(QRectF(p.x() - w / 2, p.y() - h / 2, w, h), 3, 3)

    def closeEvent(self, ev):
        try:
            self.audio.stop()
        except Exception:
            pass
        try:
            if self.tray is not None:
                self.tray.hide()
                self.tray = None
        except Exception:
            pass
        super().closeEvent(ev)