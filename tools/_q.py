import pyaudiowpatch as pyaudio, numpy as np, threading, time, ctypes, subprocess
from ctypes import wintypes
u32 = ctypes.WinDLL("user32")
h = int(subprocess.run(["powershell","-NoProfile","-Command","(Get-Process DJPet).MainWindowHandle"],capture_output=True,text=True).stdout.strip().splitlines()[-1])
r = wintypes.RECT(); u32.GetWindowRect(h, ctypes.byref(r))
from PIL import ImageGrab
img = ImageGrab.grab(bbox=(r.left, r.top, r.right, r.bottom))
img.save(r"D:\DJPet\tools\_out\q_before.png")

pa = pyaudio.PyAudio()
rate = 48000
def play():
    st = pa.open(format=pyaudio.paFloat32, channels=2, rate=rate, output=True,
                 frames_per_buffer=1024, output_device_index=15)
    t = np.arange(int(rate*2.6))/rate
    amp = 0.30*(0.5+0.5*np.sin(2*np.pi*2.2*t))       # 2.2Hz 颤音，模拟鼓点
    x = (amp*np.sin(2*np.pi*110*t)).astype(np.float32)
    st.write(np.repeat(x.reshape(-1,1),2,axis=1).tobytes())
    st.stop_stream(); st.close()
th = threading.Thread(target=play); th.start()
time.sleep(1.0)
ImageGrab.grab(bbox=(r.left, r.top, r.right, r.bottom)).save(r"D:\DJPet\tools\_out\q_on1.png")
time.sleep(0.7)
ImageGrab.grab(bbox=(r.left, r.top, r.right, r.bottom)).save(r"D:\DJPet\tools\_out\q_on2.png")
th.join(); pa.terminate()
print("ok")
