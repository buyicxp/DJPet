from PIL import Image

W0 = H0 = None
frames = []
for i in range(0, 24, 1):
    im = Image.open(r"D:\DJPet\assets\_f%02d.png" % i).convert("RGB")
    if W0 is None:
        W0, H0 = im.size
    box = (int(W0 * 0.01), int(H0 * 0.60), int(W0 * 0.99), int(H0 * 0.97))
    f = im.crop(box).resize((820, int(820 * (box[3] - box[1]) / (box[2] - box[0]))), Image.LANCZOS)
    frames.append(f.convert("P", palette=Image.ADAPTIVE, colors=96))

frames[0].save(r"D:\DJPet\assets\_spin.gif", save_all=True, append_images=frames[1:],
               duration=58, loop=0, optimize=True)
print("gif", frames[0].size)

import os
print("bytes", os.path.getsize(r"D:\DJPet\assets\_spin.gif"))

stills = [Image.open(r"D:\DJPet\assets\_f%02d.png" % i).convert("RGB") for i in (0, 6, 12, 18)]
box = (int(W0 * 0.02), int(H0 * 0.63), int(W0 * 0.50), int(H0 * 0.96))
tiles = [s.crop(box).resize(((box[2] - box[0]) * 3, (box[3] - box[1]) * 3), Image.LANCZOS) for s in stills]
w, h = tiles[0].size
grid = Image.new("RGB", (w * 2 + 24, h * 2 + 24), (24, 25, 28))
for k, t in enumerate(tiles):
    grid.paste(t, (8 + (k % 2) * (w + 8), 8 + (k // 2) * (h + 8)))
grid.save(r"D:\DJPet\assets\_spin4.png")
print("grid", grid.size)