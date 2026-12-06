import io
p = r'src\audio_engine.py'
s = io.open(p, encoding='utf-8').read()

s = s.replace('self._bass_hist = collections.deque(maxlen=5)',
              'self._bass_hist = collections.deque(maxlen=7)')
s = s.replace('self._mel_hist = collections.deque(maxlen=5)',
              'self._mel_hist = collections.deque(maxlen=7)')

s = s.replace('''                if len(self._bass_hist) >= 3:
                    m = float(np.median(self._bass_hist))
                    if now - self._last_bass > 0.25 and (''',
'''                if len(self._bass_hist) >= 5:
                    m = float(np.median(self._bass_hist))
                    if now - self._last_bass > 0.30 and (''')

s = s.replace('''                if len(self._mel_hist) >= 3:
                    m = float(np.median(self._mel_hist))
                    pc = int(round(m)) % 12
                    self.pitch_midi = m
                    if pc != self._mel_pc and now - self._last_note > 0.16:''',
'''                if len(self._mel_hist) >= 5:
                    m = float(np.median(self._mel_hist))
                    pc = int(round(m)) % 12
                    self.pitch_midi = m
                    if pc != self._mel_pc and now - self._last_note > 0.30:''')
io.open(p, 'w', encoding='utf-8').write(s)
print('ok')