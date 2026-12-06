import io
p = r'src\audio_engine.py'
s = io.open(p, encoding='utf-8').read()

# 1) 频段改成带调好的参数
old = 'BANDS = {"kick": (28.0, 145.0), "snare": (160.0, 950.0), "hat": (3800.0, 11000.0)}'
new = ('BANDS = {"kick": (30.0, 120.0), "snare": (160.0, 950.0), "hat": (3800.0, 11000.0)}\n'
       '# 每档：(阈值系数, 冷却秒, 绝对地板)  —— 用合成音轨网格搜索调出来的\n'
       'BAND_CFG = {"kick": (0.65, 0.17, 0.004),\n'
       '            "snare": (0.55, 0.17, 0.010),\n'
       '            "hat": (0.35, 0.09, 0.008)}')
assert old in s
s = s.replace(old, new, 1)

# 2) 判定用每档参数
old2 = '''                p90 = float(np.percentile(arr, 90))
                thr = max(med + 4.0 * mad, 0.55 * p90, 0.006)
                if fl > thr and now - self._last_hit[k] > 0.15:'''
new2 = '''                p90 = float(np.percentile(arr, 90))
                factor, cool, floor = BAND_CFG[k]
                thr = max(med + 4.0 * mad, factor * p90, floor)
                if fl > thr and now - self._last_hit[k] > cool:'''
assert old2 in s
s = s.replace(old2, new2, 1)
io.open(p, 'w', encoding='utf-8').write(s)
print('ok')