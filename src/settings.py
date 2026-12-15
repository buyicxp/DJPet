"""黑色风格设置面板：拖滑块实时改大小。"""
from PySide6.QtCore import Qt, QPoint, QPointF, QRectF, QSize, QTimer
from PySide6.QtGui import QColor, QFont, QIcon, QImage, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (QButtonGroup, QCheckBox, QComboBox, QDialog, QHBoxLayout,
                               QLabel, QPushButton, QSlider, QVBoxLayout, QWidget)

import config as C
from skins import SKINS, norm_skin, make_rig

try:
    import platform_audio as PA
except Exception:  # pragma: no cover
    PA = None


def _alpha_bbox(img, probe=90):
    """用缩略图找 alpha 包围盒（够快够用），再换算回原图坐标。"""
    k = img.width() / float(probe)
    s = img.scaled(probe, max(1, int(img.height() / k)),
                   Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
    x0, y0, x1, y1 = s.width(), s.height(), -1, -1
    for y in range(s.height()):
        for x in range(s.width()):
            if s.pixelColor(x, y).alpha() > 12:
                x0 = min(x0, x); x1 = max(x1, x)
                y0 = min(y0, y); y1 = max(y1, y)
    if x1 < 0:
        return img.rect()
    pad = 2
    from PySide6.QtCore import QRect
    x, y = max(0, int(x0 * k) - pad), max(0, int(y0 * k) - pad)
    x2, y2 = min(img.width(), int((x1 + 1) * k) + pad), min(img.height(), int((y1 + 1) * k) + pad)
    return QRect(x, y, max(1, x2 - x), max(1, y2 - y))


def _paint_lock(pr, w, h):
    """在缩略图右下角压一个小小的荧光绿挂锁，表示这个形象还没解锁。"""
    pr.setCompositionMode(QPainter.CompositionMode_SourceOver)
    pr.setPen(Qt.NoPen)
    pr.setBrush(QColor(16, 15, 18, 70))          # 整体压暗一点，一眼看出是锁着的
    pr.drawRoundedRect(QRectF(0, 0, w, h), 7, 7)
    cx, cy, r = w - 17.0, h - 17.0, 13.5
    dark = QColor(22, 21, 25)
    pr.setBrush(QColor(212, 240, 68))            # 绿底 + 深色锁，缩小也不糊
    pr.drawEllipse(QPointF(cx, cy), r, r)
    # 锁钩
    pr.setBrush(Qt.NoBrush)
    pr.setPen(QPen(dark, 2.7, Qt.SolidLine, Qt.RoundCap))
    pr.drawArc(QRectF(cx - 5.4, cy - 8.4, 10.8, 10.8), 0, 180 * 16)
    # 锁体
    pr.setPen(Qt.NoPen)
    pr.setBrush(dark)
    pr.drawRoundedRect(QRectF(cx - 6.8, cy - 3.0, 13.6, 10.2), 2.4, 2.4)
    pr.setBrush(QColor(212, 240, 68))
    pr.drawEllipse(QPointF(cx, cy + 1.6), 1.5, 1.5)


def skin_thumb(key, w=32, h=36, glasses=None, locked=False):
    """离屏把某个形象渲染成小图标（含 alpha 裁边 + 浅色底片），给面板上的形象按钮用。"""
    rig = make_rig(key)
    rig.u = C.U
    if glasses is not None:
        rig.glasses = bool(glasses)
    rig.breath, rig.sway, rig.lean, rig.tilt, rig.energy = 0.5, 0.0, 0.0, 0.0, 0.5
    rig.eye_open, rig.pupil = 1.0, 1.0
    rig.ear_droop, rig.ear_perk, rig.ear_l, rig.ear_r = 0.0, 0.0, 0.0, 0.0
    rig.gaze = (0.0, 0.0)
    rig.eye_arc = rig.blink = rig.wink = 0.0
    S = C.U
    W, H = int(240 * S), int(260 * S)
    img = QImage(W, H, QImage.Format_ARGB32_Premultiplied)
    img.fill(Qt.transparent)
    pr = QPainter(img)
    pr.setRenderHint(QPainter.Antialiasing, True)
    pr.setRenderHint(QPainter.SmoothPixmapTransform, True)
    pr.translate(W * 0.5 - C.CX, H - int(14 * S) - C.BASE_Y)
    try:
        rig.draw_body(pr)
    finally:
        pr.end()
    box = _alpha_bbox(img)
    cut = img.copy(box)

    out = QImage(int(w * 2), int(h * 2), QImage.Format_ARGB32_Premultiplied)
    out.fill(Qt.transparent)
    pr = QPainter(out)
    pr.setRenderHint(QPainter.Antialiasing, True)
    pr.setRenderHint(QPainter.SmoothPixmapTransform, True)
    # 浅色底片：黑猫在深色面板上也看得清
    pr.setPen(Qt.NoPen)
    pr.setBrush(QColor(238, 235, 226, 240))
    pr.drawRoundedRect(QRectF(0, 0, out.width(), out.height()), 7, 7)
    s = cut.scaled(int(out.width() * 0.86), int(out.height() * 0.86),
                   Qt.KeepAspectRatio, Qt.SmoothTransformation)
    pr.drawImage((out.width() - s.width()) // 2, (out.height() - s.height()) // 2 + 1, s)
    if locked:
        _paint_lock(pr, out.width(), out.height())
    pr.end()
    pm = QPixmap.fromImage(out)
    pm.setDevicePixelRatio(2.0)
    return pm

QSS = """
QDialog { background: #141314; }
QLabel#title { color: #f2f2ee; font-size: 13px; font-weight: 600; }
QLabel#hint  { color: #8b8d92; font-size: 11px; }
QLabel#val   { color: #d4f044; font-size: 12px; font-weight: 600; }
QLabel#name  { color: #d8d8d2; font-size: 12px; }
QSlider::groove:horizontal {
    height: 4px; background: #2b2b30; border-radius: 2px;
}
QSlider::sub-page:horizontal {
    background: #d4f044; border-radius: 2px;
}
QSlider::handle:horizontal {
    background: #f7f7f4; width: 14px; height: 14px;
    margin: -6px 0; border-radius: 7px;
}
QSlider::handle:horizontal:hover { background: #d4f044; }
QWidget#head { background: #141314; }
QCheckBox { color: #d8d8d2; font-size: 12px; spacing: 9px; }
QCheckBox::indicator {
    width: 15px; height: 15px; border-radius: 4px;
    border: 1px solid #3b3b42; background: #212126;
}
QCheckBox::indicator:hover { border: 1px solid #d4f044; }
QCheckBox::indicator:checked { background: #d4f044; border: 1px solid #d4f044; }
QPushButton#skin {
    color: #d8d8d2; font-size: 11px; padding: 3px 2px;
    background: #212126; border: 1px solid #3b3b42; border-radius: 5px;
}
QPushButton#skin:hover { border: 1px solid #d4f044; }
QPushButton#skin:checked { background: #d4f044; border: 1px solid #d4f044; color: #141314; font-weight: 600; }
QWidget#ov { background: rgba(9, 9, 11, 200); }
QWidget#card { background: #202024; border: 1px solid #3d3d45; border-radius: 10px; }
QLabel#ask { color: #f0efe8; font-size: 12px; }
QPushButton#askA {
    background: #d4f044; color: #141314; border: none; border-radius: 6px;
    font-size: 12px; font-weight: 600; padding: 5px 12px;
}
QPushButton#askA:hover { background: #e3ff62; }
QPushButton#askB {
    background: #2a2a30; color: #c6c6c0; border: 1px solid #45454d; border-radius: 6px;
    font-size: 12px; padding: 5px 12px;
}
QPushButton#askB:hover { border-color: #d4f044; color: #f2f2ee; }
"""

# 音源按钮 + 它弹出的设备菜单（单独挂，免得影响别的按钮）
QSS_SRC = """
QPushButton {
    color: #d8d8d2; font-size: 11px; text-align: left; padding: 2px 8px;
    background: #212126; border: 1px solid #3b3b42; border-radius: 5px;
}
QPushButton:hover { border: 1px solid #d4f044; }
QPushButton:pressed { background: #2b2b30; }
QMenu {
    background: #1d1d21; color: #d8d8d2; border: 1px solid #3d3d45;
    font-size: 11px; padding: 4px;
}
QMenu::item { padding: 6px 22px 6px 10px; border-radius: 4px; }
QMenu::item:selected { background: #d4f044; color: #141314; }
QMenu::indicator { width: 9px; height: 9px; }
"""


class SettingsDialog(QDialog):
    def __init__(self, pet):
        super().__init__(None)
        self.pet = pet
        self._drag = None
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground, False)
        self.setStyleSheet(QSS)
        self.setFixedSize(300, 336)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(18, 14, 18, 14)
        lay.setSpacing(9)

        head = QHBoxLayout()
        title = QLabel("设置")
        title.setObjectName("title")
        head.addWidget(title)
        head.addStretch(1)
        self.lbl_val = QLabel("")
        self.lbl_val.setObjectName("val")
        head.addWidget(self.lbl_val)
        close = QLabel("✕")
        close.setObjectName("hint")
        close.setCursor(Qt.PointingHandCursor)
        close.mousePressEvent = lambda e: self.close()
        head.addSpacing(6)
        head.addWidget(close)
        lay.addLayout(head)

        row = QHBoxLayout()
        name = QLabel("大小")
        name.setObjectName("name")
        name.setFixedWidth(34)
        row.addWidget(name)
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(int(C.SIZE_MIN), int(C.SIZE_MAX))
        self.slider.setSingleStep(4)
        self.slider.setPageStep(24)
        self.slider.setValue(int(C.TABLE_W))
        self.slider.valueChanged.connect(self._on_change)
        row.addWidget(self.slider, 1)
        lay.addLayout(row)

        row2 = QHBoxLayout()
        name2 = QLabel("节奏")
        name2.setObjectName("name")
        name2.setFixedWidth(34)
        row2.addWidget(name2)
        self.slider2 = QSlider(Qt.Horizontal)
        self.slider2.setRange(0, 200)
        self.slider2.setSingleStep(5)
        self.slider2.setPageStep(20)
        self.slider2.setValue(int(round(getattr(pet, "beat_lat", C.BEAT_LAT) * 1000)))
        self.slider2.valueChanged.connect(self._on_beat)
        row2.addWidget(self.slider2, 1)
        self.lbl_beat = QLabel("")
        self.lbl_beat.setObjectName("val")
        self.lbl_beat.setFixedWidth(58)
        self.lbl_beat.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        row2.addWidget(self.lbl_beat)
        lay.addLayout(row2)

        row3 = QHBoxLayout()
        self.chk_glasses = QCheckBox("猫耳墨镜")
        self.chk_glasses.setChecked(bool(getattr(pet.rig, "glasses", True)))
        self.chk_glasses.setCursor(Qt.PointingHandCursor)
        self.chk_glasses.stateChanged.connect(self._on_glasses)
        row3.addWidget(self.chk_glasses)
        row3.addStretch(1)
        self.lbl_glasses = QLabel("")
        self.lbl_glasses.setObjectName("val")
        self.lbl_glasses.setFixedWidth(58)
        self.lbl_glasses.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        row3.addWidget(self.lbl_glasses)
        lay.addLayout(row3)

        # 形象：黑猫 / 赤柴 / 奶龙
        row4 = QHBoxLayout()
        row4.setSpacing(6)
        name4 = QLabel("形象")
        name4.setObjectName("name")
        name4.setFixedWidth(34)
        row4.addWidget(name4)
        self.skin_group = QButtonGroup(self)
        self.skin_group.setExclusive(True)
        self.skin_btns = {}
        for key, label, _cls in SKINS:
            btn = QPushButton(label)
            btn.setObjectName("skin")
            btn.setCheckable(True)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setFocusPolicy(Qt.NoFocus)
            btn.setIconSize(QSize(30, 34))
            btn.setMinimumHeight(46)
            btn.setIcon(self._skin_icon(key))
            btn.clicked.connect(lambda _c=False, k=key: self._on_skin(k))
            self.skin_group.addButton(btn)
            self.skin_btns[key] = btn
            row4.addWidget(btn, 1)
        lay.addLayout(row4)

        # 音源：一般"跟随系统默认"就够；播放器单独指定输出时才需要手动挑
        row5 = QHBoxLayout()
        row5.setSpacing(6)
        name5 = QLabel("音源")
        name5.setObjectName("name")
        name5.setFixedWidth(34)
        row5.addWidget(name5)
        self.btn_src = QPushButton("跟随系统默认")
        self.btn_src.setObjectName("src")
        self.btn_src.setCursor(Qt.PointingHandCursor)
        self.btn_src.setFocusPolicy(Qt.NoFocus)
        self.btn_src.setMinimumHeight(26)
        self.btn_src.setStyleSheet(QSS_SRC)
        self.btn_src.setToolTip("桌宠抓这台设备上正在播放的声音；\n"
                                + (PA.hint() if PA is not None else ""))
        self._src_names = []
        self._fill_sources()
        self.btn_src.clicked.connect(self._pick_source)
        row5.addWidget(self.btn_src, 1)
        self.lbl_src = QLabel("●")
        self.lbl_src.setFixedWidth(14)
        self.lbl_src.setAlignment(Qt.AlignCenter)
        self.lbl_src.setToolTip("亮绿色 = 正在收到声音")
        self._paint_src_dot(False)
        row5.addWidget(self.lbl_src)
        lay.addLayout(row5)

        self._src_timer = QTimer(self)
        self._src_timer.setInterval(250)
        self._src_timer.timeout.connect(self._poll_level)
        self._src_timer.start()

        # 游戏模式：勾上就把整只桌宠收起来（默认勾选），托盘图标能唤回
        row6 = QHBoxLayout()
        self.chk_game = QCheckBox("游戏模式")
        self.chk_game.setChecked(bool(getattr(pet, "game_mode", False)))
        self.chk_game.setCursor(Qt.PointingHandCursor)
        self.chk_game.setFocusPolicy(Qt.NoFocus)
        self.chk_game.setToolTip("勾选后桌宠隐藏，动画和声音采集一起停掉；\n"
                                 "想唤回来点右下角托盘图标就行。")
        self.chk_game.stateChanged.connect(self._on_game)
        row6.addWidget(self.chk_game)
        row6.addStretch(1)
        self.lbl_game = QLabel("")
        self.lbl_game.setObjectName("val")
        self.lbl_game.setFixedWidth(58)
        self.lbl_game.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        row6.addWidget(self.lbl_game)
        lay.addLayout(row6)

        # 再来一只：勾上就同时开第二只（两只不同形象同屏），取消就把它收掉
        row7 = QHBoxLayout()
        self.chk_dual = QCheckBox("再来一只")
        self.chk_dual.setChecked(bool(pet.dual_state() == "dual") if hasattr(pet, "dual_state") else False)
        self.chk_dual.setCursor(Qt.PointingHandCursor)
        self.chk_dual.setFocusPolicy(Qt.NoFocus)
        self.chk_dual.setToolTip("勾选后再开一只，两只不同形象同时跳；\n"
                                 "第二只单独调皮肤和音源，互不影响。")
        self.chk_dual.stateChanged.connect(self._on_dual)
        row7.addWidget(self.chk_dual)
        row7.addStretch(1)
        self.lbl_dual = QLabel("")
        self.lbl_dual.setObjectName("val")
        self.lbl_dual.setFixedWidth(58)
        self.lbl_dual.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        row7.addWidget(self.lbl_dual)
        lay.addLayout(row7)
        if getattr(pet, "slot", 1) > 1:
            # 第二只自己不提供这个开关，避免套娃
            self.chk_dual.setEnabled(False)
            self.chk_dual.setToolTip("这一只是被主实例叫起来的，\n要关就在主实例的设置里取消勾选。")

        hint = QLabel("节拍补偿：往右 = 爪子按得更早（觉得拖拍就往右调）")
        hint.setObjectName("hint")
        lay.addWidget(hint)
        hint2 = QLabel("左键拖动小猫换位置 · 右键打开本面板")
        hint2.setObjectName("hint")
        lay.addWidget(hint2)
        lay.addStretch(1)

        self._sync_label(int(C.TABLE_W))
        self._sync_beat(self.slider2.value())
        self._sync_glasses(self.chk_glasses.isChecked())
        self._sync_game(bool(getattr(pet, "game_mode", False)))
        self._sync_dual()
        self.sync_skin(norm_skin(getattr(pet, "skin", "cat")))
        self.slider.setFocusPolicy(Qt.NoFocus)
        self.slider2.setFocusPolicy(Qt.NoFocus)
        self.chk_glasses.setFocusPolicy(Qt.NoFocus)

        self._lock_key = None
        self._build_overlay()

    # ---------- 解锁彩蛋用的小弹层 ----------
    def _build_overlay(self):
        ov = QWidget(self)
        ov.setObjectName("ov")
        ov.setAttribute(Qt.WA_StyledBackground, True)
        ov.setGeometry(self.rect())
        ov.mousePressEvent = lambda e: e.accept()      # 挡住底下所有控件，别让人边弹边点
        ov.mouseReleaseEvent = lambda e: e.accept()
        ov.mouseMoveEvent = lambda e: e.accept()

        outer = QVBoxLayout(ov)
        outer.setContentsMargins(22, 22, 22, 22)
        outer.addStretch(1)
        card = QWidget(ov)
        card.setObjectName("card")
        card.setAttribute(Qt.WA_StyledBackground, True)
        card.setFixedWidth(238)
        cl = QVBoxLayout(card)
        cl.setContentsMargins(14, 14, 14, 12)
        cl.setSpacing(11)
        self._ask_lbl = QLabel("")
        self._ask_lbl.setObjectName("ask")
        self._ask_lbl.setWordWrap(True)
        self._ask_lbl.setAlignment(Qt.AlignHCenter | Qt.AlignVCenter)
        self._ask_lbl.setMinimumHeight(34)
        cl.addWidget(self._ask_lbl)
        self._ask_row = QHBoxLayout()
        self._ask_row.setSpacing(8)
        cl.addLayout(self._ask_row)
        outer.addWidget(card, 0, Qt.AlignHCenter)
        outer.addStretch(1)

        self._ov = ov
        self._ov.hide()

        self._unlock_timer = QTimer(self)
        self._unlock_timer.setSingleShot(True)
        self._unlock_timer.timeout.connect(self._finish_unlock)

    def _ask(self, text, opts):
        """opts = [(按钮文字, 回调, 是否主按钮), ...]，传空列表就是只显示一句话。"""
        self._ask_lbl.setText(text)
        while self._ask_row.count():
            it = self._ask_row.takeAt(0)
            w = it.widget()
            if w is not None:
                w.setParent(None)
                w.deleteLater()
        self._ask_row.addStretch(1)
        for label, cb, primary in opts:
            b = QPushButton(label)
            b.setObjectName("askA" if primary else "askB")
            b.setCursor(Qt.PointingHandCursor)
            b.setFocusPolicy(Qt.NoFocus)
            b.setMinimumHeight(28)
            b.clicked.connect(cb)
            self._ask_row.addWidget(b)
        self._ask_row.addStretch(1)
        self._ov.show()
        self._ov.raise_()

    def _start_unlock(self, key):
        self._lock_key = norm_skin(key)
        self._ask("可以关注作者吗？", [("可以的", self._unlock_yes, True),
                                     ("不可以", self._unlock_no, False)])

    def _unlock_no(self):
        self._ov.hide()

    def _unlock_yes(self):
        self._ask("真的吗？不准骗我\n我检测不到", [("真的没骗你", self._unlock_real, True),
                                               ("骗你的", self._unlock_lie, False)])

    def _unlock_real(self):
        self._finish_unlock()

    def _unlock_lie(self):
        self._ask("555 创作不易，球球啦", [])
        self._unlock_timer.start(1000)          # 这句话 1 秒后自己消失，然后就解锁了

    def _finish_unlock(self):
        self._unlock_timer.stop()
        self._ov.hide()
        key = norm_skin(self._lock_key or "shiba")
        try:
            self.pet.unlock_skin(key)
        except Exception:
            pass
        self._refresh_icon(key)
        self.sync_skin(key)
        try:
            self.pet.set_skin(key)
        except Exception:
            pass
        self.sync_glasses(bool(getattr(self.pet, "glasses_on", True)))

    # ---------- 音源 ----------
    def _fill_sources(self):
        cur = self._cur_src()
        try:
            self._src_names = PA.list_playback_devices() if PA is not None else []
        except Exception:
            self._src_names = []
        self._update_src_text()

    def _cur_src(self):
        try:
            return str(getattr(self.pet, "audio_src", "") or "")
        except Exception:
            return ""

    def _src_default_label(self):
        if PA is not None and PA.IS_MAC:
            # macOS 没有"跟随默认"这回事，自动挑虚拟声卡
            return "自动（BlackHole 等）"
        return "跟随系统默认"

    def _update_src_text(self):
        cur = self._cur_src()
        txt = cur or self._src_default_label()
        w = max(70, self.btn_src.width() - 32)
        txt = self.btn_src.fontMetrics().elidedText(txt, Qt.ElideRight, w)
        self.btn_src.setText(txt + "  ▼")

    def _pick_source(self):
        from PySide6.QtWidgets import QMenu
        self._fill_sources()                     # 每次点开都重新枚举，插拔过也准
        cur = self._cur_src()
        menu = QMenu(self)
        menu.setStyleSheet(QSS_SRC)
        opts = [(self._src_default_label(), "")] + [(n, n) for n in self._src_names]
        if cur and cur not in self._src_names:
            opts.append((cur + "（未连接）", cur))
        for label, val in opts:
            act = menu.addAction(label)
            act.setCheckable(True)
            act.setChecked(val == cur)
            act.triggered.connect(lambda _c=False, v=val: self._on_source(v))
        if PA is not None and PA.IS_MAC and not self._src_names:
            menu.addSeparator()
            act = menu.addAction("没检测到虚拟声卡：装 BlackHole 后重开")
            act.setEnabled(False)
        menu.exec(self.btn_src.mapToGlobal(QPoint(0, self.btn_src.height() + 2)))

    def _on_source(self, val):
        try:
            self.pet.set_audio_source(val or "")
        except Exception:
            pass
        self._update_src_text()

    def _paint_src_dot(self, on):
        self.lbl_src.setStyleSheet("color: %s; font-size: 13px;"
                                   % ("#d4f044" if on else "#3b3b42"))

    def _poll_level(self):
        """音源右边那个小圆点：亮起来说明这台设备真的在出声、桌宠收到了。"""
        lv = 0.0
        try:
            a = getattr(self.pet, "audio", None)
            if a is not None:
                lv = float(a.snapshot()[0])
        except Exception:
            lv = 0.0
        self._paint_src_dot(lv > 0.02)
        # 顺带把「再来一只」的状态跟真实进程对齐（窗口开关、进程被外部关掉都能反映）
        self._dual_tick = getattr(self, "_dual_tick", 0) + 1
        if self._dual_tick % 8 == 0:
            try:
                self._sync_dual()
            except Exception:
                pass

    # ---------- 其它 ----------
    def _sync_label(self, v):
        self.lbl_val.setText("%d px" % v)

    def _sync_beat(self, v):
        self.lbl_beat.setText("%d ms" % v)

    def _on_change(self, v):
        self._sync_label(v)
        self.pet.apply_size(v)

    def _on_beat(self, v):
        self._sync_beat(v)
        self.pet.beat_lat = v / 1000.0
        try:
            self.pet.cfg.setValue("beat_lat", float(self.pet.beat_lat))
        except Exception:
            pass

    def _sync_glasses(self, on):
        self.lbl_glasses.setText("开着" if on else "关掉")

    def _on_glasses(self, _state):
        on = self.chk_glasses.isChecked()
        self._sync_glasses(on)
        self.pet.set_glasses(on)
        self._refresh_icon(norm_skin(getattr(self.pet, "skin", "cat")))

    def _sync_game(self, on):
        self.lbl_game.setText("隐藏中" if on else "运行中")
        self.lbl_game.setStyleSheet("color: %s;" % ("#8b8d92" if on else "#d4f044"))

    def _on_game(self, _state):
        on = self.chk_game.isChecked()
        try:
            self.pet.set_game_mode(on)
            on = bool(getattr(self.pet, "game_mode", on))
        except Exception:
            pass
        if self.chk_game.isChecked() != on:      # 没有托盘可用时会拒绝隐藏
            self.chk_game.blockSignals(True)
            self.chk_game.setChecked(on)
            self.chk_game.blockSignals(False)
        self._sync_game(on)

    def _sync_dual(self, state=None):
        if state is None:
            try:
                state = self.pet.dual_state()
            except Exception:
                state = "single"
        txt, col = {
            "second": ("副宠", "#8b8d92"),
            "dual": ("同屏中", "#d4f044"),
            "starting": ("启动中", "#c9a227"),
            "stopping": ("关闭中", "#c9a227"),
            "single": ("单独一只", "#8b8d92"),
        }.get(state, ("单独一只", "#8b8d92"))
        self.lbl_dual.setText(txt)
        self.lbl_dual.setStyleSheet("color: %s;" % col)
        if state == "second":
            return
        want = state in ("dual", "starting")
        if self.chk_dual.isChecked() != want:
            self.chk_dual.blockSignals(True)
            self.chk_dual.setChecked(want)
            self.chk_dual.blockSignals(False)

    def _on_dual(self, _state):
        on = self.chk_dual.isChecked()
        try:
            self.pet.set_dual(on)
        except Exception:
            pass
        self._sync_dual()

    def _skin_icon(self, key):
        """形象按钮上的缩略图：按该形象当前的墨镜开关渲染，关掉墨镜图标也跟着变。"""
        key = norm_skin(key)
        try:
            gm = getattr(self.pet, "glasses_map", {}) or {}
            try:
                locked = bool(self.pet.skin_locked(key))
            except Exception:
                locked = False
            return QIcon(skin_thumb(key, glasses=gm.get(key, True), locked=locked))
        except Exception:
            return QIcon()

    def _refresh_icon(self, key):
        btn = self.skin_btns.get(norm_skin(key))
        if btn is not None:
            btn.setIcon(self._skin_icon(key))

    def sync_skin(self, key):
        btn = self.skin_btns.get(norm_skin(key))
        if btn is not None and not btn.isChecked():
            btn.setChecked(True)

    def sync_glasses(self, on):
        """换形象时把复选框和文字一起跟过去"""
        if self.chk_glasses.isChecked() != bool(on):
            self.chk_glasses.blockSignals(True)
            self.chk_glasses.setChecked(bool(on))
            self.chk_glasses.blockSignals(False)
        self._sync_glasses(bool(on))

    def _on_skin(self, key):
        key = norm_skin(key)
        try:
            locked = bool(self.pet.skin_locked(key))
        except Exception:
            locked = False
        if locked:
            # 锁着的形象：别把按钮选上，弹一句话问问
            self.sync_skin(norm_skin(getattr(self.pet, "skin", "cat")))
            self._start_unlock(key)
            return
        self.sync_skin(key)
        self.pet.set_skin(key)

    # 无边框面板自己拖
    def showEvent(self, ev):
        super().showEvent(ev)
        # 打开面板时以主窗口为准，避免两边状态不一致
        try:
            self._ov.hide()
            self._unlock_timer.stop()
            self.sync_skin(norm_skin(getattr(self.pet, "skin", "cat")))
            self.sync_glasses(bool(getattr(self.pet, "glasses_on", True)))
            self._sync_game(bool(getattr(self.pet, "game_mode", False)))
            for k in list(self.skin_btns):
                self._refresh_icon(k)
            self._fill_sources()
        except Exception:
            pass

    def mousePressEvent(self, ev):
        if ev.button() == Qt.LeftButton:
            self._drag = ev.globalPosition().toPoint() - self.frameGeometry().topLeft()
            ev.accept()

    def mouseMoveEvent(self, ev):
        if self._drag is not None and ev.buttons() & Qt.LeftButton:
            self.move(ev.globalPosition().toPoint() - self._drag)
            ev.accept()

    def mouseReleaseEvent(self, ev):
        self._drag = None


