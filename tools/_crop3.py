from PIL import Image
im = Image.open(r"D:\DJPet\tools\_out\screen.png")
im.crop((1600, 1200, 2560, 1440)).save(r"D:\DJPet\tools\_out\_desk_br.png")
print("ok")
