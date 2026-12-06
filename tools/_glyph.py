import sys
sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtWidgets import QApplication, QLabel
from PySide6.QtGui import QFont
app = QApplication(sys.argv)
for ch in ["\u25be", "\u25bc", "\u2304", "\u02c5", "v"]:
    f = QFont(); f.setPixelSize(11)
    fm = QLabel(); fm.setFont(f)
    print(repr(ch), fm.fontMetrics().inFont(ord(ch)), fm.fontMetrics().horizontalAdvance(ch))
