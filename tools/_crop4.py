from PIL import Image
im = Image.open(r"D:\DJPet\tools\_out\desk_full.png")
im.crop((0, 0, 420, 900)).save(r"D:\DJPet\tools\_out\desk_icons_col.png")
print("ok")
