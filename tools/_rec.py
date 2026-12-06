"""录 12 秒系统声音，存成 wav，用来离线校准"""
import sys, wave
import numpy as np
import pyaudiowpatch as pyaudio

SEC = 12
pa = pyaudio.PyAudio()
info = pa.get_host_api_info_by_type(pyaudio.paWASAPI)
spk = pa.get_device_info_by_index(info["defaultOutputDevice"])
dev = spk if spk.get("isLoopbackDevice") else None
if dev is None:
    for lb in pa.get_loopback_device_info_generator():
        if spk["name"] in lb["name"]:
            dev = lb
            break
print("device:", dev["name"], "rate:", dev["defaultSampleRate"])
rate = int(dev["defaultSampleRate"])
st = pa.open(format=pyaudio.paFloat32, channels=2, rate=rate,
             frames_per_buffer=1024, input=True, input_device_index=int(dev["index"]))
frames = []
need = int(rate * SEC)
got = 0
while got < need:
    raw = st.read(1024, exception_on_overflow=False)
    x = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).mean(axis=1)
    frames.append(x)
    got += x.size
st.stop_stream(); st.close(); pa.terminate()
sig = np.concatenate(frames)[:need]
sig = sig / (np.abs(sig).max() + 1e-9) * 0.95
with wave.open(r"D:\DJPet\assets\_rec.wav", "wb") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(rate)
    f.writeframes((sig * 32767).astype(np.int16).tobytes())
print("saved", rate, sig.size)