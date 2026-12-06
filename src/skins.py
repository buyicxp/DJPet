"""皮肤注册表：一套行为，多套外形。

新增皮肤只需要：
1. 写一个 CatRig 的子类（改配色 / 覆盖 draw_body、draw_arm、draw_tail）
2. 在 SKINS 里加一行
"""
from catrig import CatRig
from dogrig import ShibaRig

FUR_AKA = (245, 168, 82)      # 赤柴


class AkaShibaRig(ShibaRig):
    """赤柴"""
    FUR = FUR_AKA
    CREAM_C = (250, 240, 222)
    NOSE_C = (46, 36, 34)
    OUTLINE_C = (62, 40, 28)


# key -> (面板上的名字, 类)
SKINS = [
    ("cat", "黑猫", CatRig),
    ("shiba", "赤柴", AkaShibaRig),
]

DEFAULT_SKIN = "cat"


def norm_skin(key):
    key = str(key or "").strip().lower()
    for k, _label, _cls in SKINS:
        if k == key:
            return k
    return DEFAULT_SKIN


def make_rig(key):
    key = norm_skin(key)
    for k, _label, cls in SKINS:
        if k == key:
            return cls()
    return CatRig()
