from PIL import Image

W0 = H0 = None
frames = []
for i in range(24):
    im = Image.open(r"D:\DJPet\assets\_f%02d.png" % i).convert("RGB")
    if W0 is None:
        W0, H0 = im.size
    box = (int(W0 * 0.01), int(H0 * 0.60), int(W0 * 0.99), int(H0 * 0.97))
    frames.append(im.crop(box).resize(((box[2] - box[0]) * 3, (box[3] - box[1]) * 3), Image.LANCZOS))

frames[0].save(r"D:\DJPet\assets\_spin.gif", save_all=True, append_images=frames[1:],
               duration=58, loop=0, optimize=True)
print("gif", frames[0].size)

grid = Image.new("RGB", (frames[0].width * 2 + 24, frames[0].height * 2 + 24), (24, 25, 28))
for k, idx in enumerate((0, 6, 12, 18)):
    x = 8 + (k % 2) * (frames[0].width + 8)
    y = 8 + (k // 2) * (frames[0].height + 8)
    grid.paste(frames[idx], (x, y))
grid.save(r"D:\DJPet\assets\_spin4.png")
print("grid", grid.size)