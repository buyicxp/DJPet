import sys
from PIL import ImageGrab
img = ImageGrab.grab()
img.save(r"D:\DJPet\tools\_out\screen.png")
print(img.size)
