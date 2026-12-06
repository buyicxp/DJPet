import io
p = r'src\audio_engine.py'
s = io.open(p, encoding='utf-8').read()

# 1) 冷却更宽一点，且加总闸
s = s.replace('BAND_CFG = {"kick": (0.65, 0.17, 0.004),\n'
              '            "snare": (0.65, 0.15, 0.012),\n'
              '            "hat": (0.35, 0.09, 0.008)}',
              'BAND_CFG = {"kick": (0.65, 0.22, 0.004),\n'
              '            "snare": (0.70, 0.16, 0.014),\n'
              '            "hat": (0.40, 0.11, 0.010)}')

# 2) 事件节流：整体每秒最多 9 个音头，超了直接丢
old = '''                if fl > thr and now - self._last_hit[k] > cool:
                    self._last_hit[k] = now
                    self._push((k, None))
                    if k in ("kick", "snare"):
                        self._beats.append(now)'''
new = '''                if fl > thr and now - self._last_hit[k] > cool and self._level_s > 0.05:
                    self._last_hit[k] = now
                    if now - getattr(self, "_last_any", 0.0) > 0.09:
                        self._last_any = now
                        self._push((k, None))
                        if k == "kick":
                            self._beats.append(now)'''
assert old in s
s = s.replace(old, new, 1)

# 3) BPM：只用底鼓、要连续 6 拍、夹在 60~185
old2 = '''    def _update_bpm(self):
        if len(self._beats) >= 4:
            arr = np.asarray(self._beats)
            iv = float(np.median(np.diff(arr)))
            if 0.20 < iv < 1.6:
                bpm = 60.0 / iv
                self._bpm_s = bpm if self._bpm_s <= 0 else self._bpm_s * 0.85 + bpm * 0.15'''
new2 = '''    def _update_bpm(self):
        if len(self._beats) >= 6:
            arr = np.asarray(self._beats)
            ivs = np.diff(arr)
            if ivs.size < 5:
                return
            iv = float(np.median(ivs))
            spread = float(np.median(np.abs(ivs - iv))) / max(iv, 1e-6)
            if spread > 0.22:           # 拍子不稳就不更新
                return
            while iv < 0.32:            # 太快多半是数重了
                iv *= 2.0
            bpm = 60.0 / iv
            if 60.0 <= bpm <= 185.0:
                self._bpm_s = bpm if self._bpm_s <= 0 else self._bpm_s * 0.85 + bpm * 0.15'''
assert old2 in s
s = s.replace(old2, new2, 1)

io.open(p, 'w', encoding='utf-8').write(s)
print('ok')