import io
p = r'src\audio_engine.py'
s = io.open(p, encoding='utf-8').read()

# 记录通道数
s = s.replace('''        self._stop = False
        self._rate = 48000''',
'''        self._stop = False
        self._rate = 48000
        self._channels = 1''')

s = s.replace('''        if dev is not None:
            self._rate = int(dev["defaultSampleRate"])
            self._init_dsp()
            return pa.open(
                format=pyaudio.paFloat32,
                channels=min(2, max(1, int(dev["maxInputChannels"]))),''',
'''        if dev is not None:
            self._rate = int(dev["defaultSampleRate"])
            self._channels = min(2, max(1, int(dev["maxInputChannels"])))
            self._init_dsp()
            return pa.open(
                format=pyaudio.paFloat32,
                channels=self._channels,''')

s = s.replace('''        mic = pa.get_device_info_by_index(info["defaultInputDevice"])
        self._rate = int(mic["defaultSampleRate"])
        self._init_dsp()''',
'''        mic = pa.get_device_info_by_index(info["defaultInputDevice"])
        self._rate = int(mic["defaultSampleRate"])
        self._channels = 1
        self._init_dsp()''')

# 正确拆立体声（原来把 L/R 交错当成单声道了，这是之前乱触发的根源）
old = '''            x = np.frombuffer(raw, dtype=np.float32)
            if x.size == 0:
                continue
            if x.ndim > 1:
                x = x.reshape(-1, x.shape[-1]).mean(axis=0)
            self._process(x)'''
new = '''            x = np.frombuffer(raw, dtype=np.float32)
            if x.size == 0:
                continue
            ch = self._channels
            if ch > 1 and x.size >= ch:
                x = x.reshape(-1, ch).mean(axis=1)
            self._process(x)'''
assert old in s
s = s.replace(old, new, 1)
io.open(p, 'w', encoding='utf-8').write(s)
print('ok')