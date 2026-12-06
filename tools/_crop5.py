from PIL import Image
im = Image.open(r"D:\DJPet\tools\_out\desk_icons_col.png")
im.crop((150, 292, 214, 356)).resize((256, 256), Image.NEAREST).save(r"D:\DJPet\tools\_out\desk_icon_zoom.png")
print("ok")
