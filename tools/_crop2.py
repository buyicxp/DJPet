from PIL import Image
im = Image.open(r"D:\DJPet\tools\_out\screen.png")
im.crop((2232, 668, 2560, 986)).save(r"D:\DJPet\tools\_out\panel_src.png")
print("ok")
