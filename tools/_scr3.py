from PIL import ImageGrab, Image
im = ImageGrab.grab()
im.save(r"D:\DJPet\tools\_out\desk_full.png")
im.resize((1280, 720)).save(r"D:\DJPet\tools\_out\desk_full_small.png")
print(im.size)
