from PIL import Image
im = Image.open(r"D:\DJPet\tools\_out\screen.png")
# 桌宠窗口区域附近裁一块看面板
im.crop((2000, 800, 2560, 1440)).save(r"D:\DJPet\tools\_out\screen_crop.png")
print("ok")
