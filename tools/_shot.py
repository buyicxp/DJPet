from PIL import ImageGrab
im = ImageGrab.grab(all_screens=True)
im.save(r"D:\DJPet\assets\_shot.png")
print(im.size)
