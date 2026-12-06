import sys
sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtWidgets import QApplication
app = QApplication(sys.argv)
import config as C
C.apply_scale(820.0)
import settings as S

class MacPA:
    IS_MAC = True
    IS_WIN = False
    @staticmethod
    def list_playback_devices(): return []
    @staticmethod
    def hint(): return "mac hint"
    @staticmethod
    def backend_name(): return "coreaudio"

S.PA = MacPA

class P:
    skin="cat"; beat_lat=0.085; glasses_on=True; glasses_map={"cat":True}
    audio_src=""; audio=None; game_mode=False
    class rig: glasses=True
    class cfg:
        @staticmethod
        def value(_k,d=None): return d
        @staticmethod
        def setValue(*a,**k): pass
    def skin_locked(self,k): return False
    def unlock_skin(self,k): pass
    def apply_size(self,*a): pass
    def set_glasses(self,*a): pass
    def set_skin(self,k): self.skin=k
    def set_audio_source(self,n): self.audio_src=n
    def set_game_mode(self,on): self.game_mode=bool(on)

d = S.SettingsDialog(P())
print("mac 按钮文案:", repr(d.btn_src.text()))
print("mac 菜单首项:", repr(d._src_default_label()))
print("tooltip:", repr(d.btn_src.toolTip()))
