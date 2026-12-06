"""长时间循环放音，用于观察采集是否持续有信号。用法: _tonelong.py <设备索引> [秒]"""
import sys

import numpy as np
import pyaudiowpatch as pyaudio

dev = int(sys.argv[1]) if len(sys.argv) > 1 else 15
secs = float(sys.argv[2]) if len(sys.argv) > 2 else 20.0
rate = 48000
pa = pyaudio.PyAudio()
st = pa.open(format=pyaudio.paFloat32, channels=2, rate=rate, output=True,
             frames_per_buffer=1024, output_device_index=dev)
block = int(rate * 0.5)
n = 0
total = int(secs / 0.5)
while n < total:
    t = (np.arange(block) + n * block) / rate
    amp = 0.32 * (0.5 + 0.5 * np.sin(2 * np.pi * 2.0 * t))
    x = (amp * np.sin(2 * np.pi * 110 * t)).astype(np.float32)
    st.write(np.repeat(x.reshape(-1, 1), 2, axis=1).tobytes())
    n += 1
st.stop_stream()
st.close()
pa.terminate()