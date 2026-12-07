"""全局配置：尺寸、配色、按键表。全部尺寸以打碟机底图为基准推导。"""
import json
import os

import sys
if getattr(sys, "frozen", False):
    ROOT = sys._MEIPASS
else:
    ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
TABLE_IMG = os.path.join(ASSETS, "dj_table.png")
PADS_JSON = os.path.join(ASSETS, "pads.json")
GLASSES_IMG = os.path.join(ASSETS, "glasses.png")

# --- 画布 ---
TABLE_ASPECT = 1925.0 / 791.0       # 底图原始比例
HIDDEN = 0.12                       # 身体有 12% 藏在台面后
CAT_PER_TABLE = 216.0 / 372.0       # 猫高 / 台面宽 的固定比例
TOP_PAD_RATIO = 40.0 / 216.0        # 头顶留白占猫高的比例

SIZE_MIN = 220.0                    # 设置面板可调的最小台面宽
SIZE_MAX = 820.0                    # 最大台面宽

TABLE_W = 372.0                     # 打碟机在窗口里的宽度
CH = TABLE_W * CAT_PER_TABLE        # 猫的总高
U = CH / 226.0                      # 1 单位 = KuroCat 设计稿里的 1px
TABLE_H = TABLE_W / TABLE_ASPECT
WIN_H = TABLE_H + CH * (1.0 - HIDDEN) + CH * TOP_PAD_RATIO
WIN_W = TABLE_W
DECK_TOP = WIN_H - TABLE_H
BASE_Y = DECK_TOP + CH * HIDDEN
CX = TABLE_W * 0.5


def apply_scale(table_w):
    """按台面宽度整体缩放：猫、台面、窗口一起变，比例不变。"""
    global TABLE_W, CH, U, TABLE_H, WIN_H, WIN_W, DECK_TOP, BASE_Y, CX
    TABLE_W = float(max(SIZE_MIN, min(SIZE_MAX, table_w)))
    CH = TABLE_W * CAT_PER_TABLE
    U = CH / 226.0
    TABLE_H = TABLE_W / TABLE_ASPECT
    WIN_H = TABLE_H + CH * (1.0 - HIDDEN) + CH * TOP_PAD_RATIO
    WIN_W = TABLE_W
    DECK_TOP = WIN_H - TABLE_H
    BASE_Y = DECK_TOP + CH * HIDDEN
    CX = TABLE_W * 0.5
    return TABLE_W

# --- 配色（纯平涂，KuroCat 黑猫只有一种黑） ---
BLACK = (20, 19, 20)
LIME = (212, 240, 68)
PURPLE = (178, 140, 255)         # 转盘缝隙光
WHITE = (247, 247, 244)
CAP_GREY = (112, 116, 122)
CAP_DARK = (72, 76, 82)
WHISKER = (205, 208, 214, 150)
NOSE = (240, 158, 168)
GLASS_FRAME = (46, 44, 52)
GLASS_EDGE = (92, 89, 100)
LENS = (240, 150, 78)
HILIGHT = (255, 255, 255)

# --- 键位（归一化到台面 0..1，按底图实测） ---
_L_COLS = [0.135, 0.183, 0.231, 0.277]
_R_COLS = [0.686, 0.728, 0.770, 0.812]
_C_COLS = [0.484, 0.524]
_FRONT_Y = [0.672, 0.744]
_CENTER_Y = [0.262, 0.312, 0.362, 0.412]

PADS = {}
for _i, _x in enumerate(_L_COLS):
    PADS[f"L{_i + 1}"] = (_x, _FRONT_Y[0])
    PADS[f"L{_i + 5}"] = (_x, _FRONT_Y[1])
for _i, _x in enumerate(_R_COLS):
    PADS[f"R{_i + 1}"] = (_x, _FRONT_Y[0])
    PADS[f"R{_i + 5}"] = (_x, _FRONT_Y[1])
for _r, _y in enumerate(_CENTER_Y):
    PADS[f"C{_r * 2 + 1}"] = (_C_COLS[0], _y)
    PADS[f"C{_r * 2 + 2}"] = (_C_COLS[1], _y)

JOG_L = (0.235, 0.318)
JOG_R = (0.762, 0.318)
JOG_C = {"L": (0.2346, 0.3534), "R": (0.7725, 0.3577)}   # 唱片面真实圆心
JOG_RAD = 0.09455           # 唱片面半径（相对台面宽）
JOG_SQUASH = 0.659          # 俯视透视的纵向压缩比
JOG_IMG = {"L": os.path.join(ASSETS, "jog_l.png"),
           "R": os.path.join(ASSETS, "jog_r.png")}
PAD_SIZE = (0.042, 0.052)           # 归一化按键视觉尺寸

# 手能够到的最近的几个键（按侧别），用来做"顺手"的击打
LEFT_TARGETS = ["L1", "L2", "L3", "L4", "L5", "L6", "L7", "L8", "C5", "C6"]
RIGHT_TARGETS = ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8", "C7", "C8"]
TAIL_TARGETS = ["R5", "R6", "R7", "R8", "C3", "C4"]

PRESS_TIME = 0.16                   # 一次击打的按下时长（秒）

# 拍点补偿：从"声音真的响"到"引擎判定出 kick"的延迟（秒）。
# 数值越大爪子按得越早。默认略微提前一点点，听感上"抢拍"比"拖拍"舒服。
BEAT_LAT = 0.085

# --- 台面上的"装饰件"实测坐标（归一化，底图 1925x791 上量出来的）---
SCREEN = (0.4732, 0.0657, 0.5397, 0.1378)      # x0,y0,x1,y1：LCD 显示区
BEZEL = (0.4692, 0.0600, 0.5437, 0.1438)       # 外框

# 电平柱：8 段，从下往上
LED = {"L": (0.4906, 0.5003),                  # 左列 x0,x1
       "R": (0.5107, 0.5205),                  # 右列 x0,x1
       "y_top": 0.5605, "pitch": 0.01594, "h": 0.0105}

# 竖推子：中心 x / 行程 / 手柄静止位置
FADERS = [{"cx": 0.4334, "y_rest": 0.6215},
          {"cx": 0.5734, "y_rest": 0.6215}]
FADER_TRAVEL = (0.545, 0.694)     # 手柄中心的行程（下 -> 上）
FADER_BOX = (0.0205, 0.036, 0.038)   # 通道半宽 / 手柄高 / 手柄宽（归一化 x 单位）

# 旋钮：帽心坐标（左列 5 个，右列按对称轴镜像）
KNOB_CAP_Y = [0.0569, 0.1447, 0.2343, 0.3151, 0.3941]
KNOB_CAP_XL = [0.4397, 0.4382, 0.4375, 0.4365, 0.4353]
KNOB_MIRROR = 1.0096 - 0.0        # 右侧 = KNOB_MIRROR - 左侧 x
KNOB_CAP_R = (0.00935, 0.00675)    # 帽椭圆半径（都按台面宽归一化）

# 从来不会被按到的装饰亮键（顶排 4 + 第二排 4，左右镜像）+ 两条橙灯条
DECOR_ROW_Y = (0.0613, 0.1148)
DECOR_ROW_X = ([0.2028, 0.2439, 0.2855, 0.3288],
               [0.1960, 0.2410, 0.2840, 0.3266])
DECOR_SIZE = (0.030, 0.020)
DECOR_BAR = (0.140, 0.1615, 0.026, 0.0075)   # 橙灯条：cx, cy, w, h

# --- 多开 ---
# 单实例锁 + 唤回管道名。slot 1 用原名，slot N 加 _sN 后缀，
# 这样每一只都各有一把锁、一条管道，互不干扰。
SINGLE_KEY = "DJPet_Single_b7c2"
WAKE_PIPE = "DJPet_Wake_b7c2"


def slot_names(slot):
    if slot <= 1:
        return SINGLE_KEY, WAKE_PIPE
    return "%s_s%d" % (SINGLE_KEY, slot), "%s_s%d" % (WAKE_PIPE, slot)