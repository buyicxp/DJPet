import numpy as np, wave, time

sr = 44100
bpm = 128.0
beat = 60.0 / bpm
dur = 12.0
n = int(sr * dur)
y = np.zeros(n, dtype=np.float32)

def put(start, sig, gain=1.0):
    i = int(start * sr)
    if i >= n:
        return
    m = min(len(sig), n - i)
    y[i:i + m] += sig[:m] * gain

t = np.arange(int(0.28 * sr)) / sr
kick = np.sin(2 * np.pi * (52 + 70 * np.exp(-t * 26)) * t) * np.exp(-t * 9.0)
t2 = np.arange(int(0.16 * sr)) / sr
snare = (np.random.RandomState(7).randn(len(t2)) * 0.55 +
         np.sin(2 * np.pi * 210 * t2) * 0.45) * np.exp(-t2 * 22)
t3 = np.arange(int(0.05 * sr)) / sr
hat = np.random.RandomState(9).randn(len(t3)) * np.exp(-t3 * 70) * 0.5

k = 0
while k * beat <= dur:
    ts = k * beat
    put(ts, kick, 0.95)
    if k % 2 == 1:
        put(ts, snare, 0.55)
    put(ts + beat * 0.5, hat, 0.35)
    put(ts, hat, 0.28)
    k += 1

notes = [55.0, 55.0, 65.4, 73.4]
for i in range(int(dur / (beat * 0.5))):
    ts = i * beat * 0.5
    f = notes[(i // 4) % 4]
    td = np.arange(int(beat * 0.45 * sr)) / sr
    bass = np.sin(2 * np.pi * f * td) * np.exp(-td * 4.0) * 0.5
    put(ts, bass, 0.55)

y = y / max(1e-6, np.abs(y).max()) * 0.55
pcm = (y * 32767).astype(np.int16)
path = r"D:\DJPet\assets\_beat2.wav"
with wave.open(path, 'wb') as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes(pcm.tobytes())
print(path, len(pcm))