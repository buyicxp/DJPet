"""并排对比：左=用户给的参考图，右=现在这套骨架画出来的"""
from PIL import Image

REF = r"C:\Users\Administrator\AppData\Local\Doubao\User Data\ClipboardTemp\4b7cf0d2-2297-47eb-a19c-2fc49e3709bf.png"
MINE = r"D:\DJPet\tools\_out\skin_shiba.png"
OUT = r"D:\DJPet\tools\_out\cmp_new.png"

H = 760
ref = Image.open(REF).convert("RGB").crop((470, 310, 1140, 1050))
ref = ref.resize((int(ref.width * H / ref.height), H), Image.LANCZOS)

mine = Image.open(MINE).convert("RGB").crop((190, 60, 660, 700))
mine = mine.resize((int(mine.width * H / mine.height), H), Image.LANCZOS)

W = ref.width + mine.width + 24
canvas = Image.new("RGB", (W, H), (255, 255, 255))
canvas.paste(ref, (0, 0))
canvas.paste(mine, (ref.width + 24, 0))
canvas.save(OUT)
print("ok", OUT, canvas.size)