"""抓系统正在播放的声音（WASAPI loopback），做 HPSS 频段瞬态 + 音高/音级分析。

比上一版多做三件事：
1. 谐波/打击分离（HPSS，时间轴中值滤波）——贝斯、人声这种持续音不会再被当成鼓
2. 谱通量 + 中值/MAD 自适应阈值——鼓点判定随音量自适应，安静段不会乱触发
3. 高分辨率频谱（2048 窗 + 16384 补零）做贝斯基频、旋律基频、12 音级 chroma
   ——可以按音高选键、按低音甩尾巴
"""
import collections
import math
import os
import queue
import sys
import tempfile
import threading
import time

import numpy as np

# Windows 用 PyAudioWPatch（带 WASAPI loopback），macOS 用官方 PyAudio —— 接口一致
if sys.platform == "darwin":  # pragma: no cover - 在 Mac 上才走
    try:
        import pyaudio
    except Exception:
        pyaudio = None
else:
    try:
        import pyaudiowpatch as pyaudio
    except Exception:
        pyaudio = None

try:
    import platform_audio as PA
except Exception:  # pragma: no cover
    PA = None

N = 1024          # 瞬态分析帧
NF = 2048         # 音高分析窗（50% 重叠）
NFFT_FINE = 16384
UI_BANDS = 8      # 台面电平柱段数（每列）
BANDS = {"kick": (30.0, 120.0), "snare": (160.0, 950.0), "hat": (3800.0, 11000.0)}
# 每档：(阈值系数, 冷却秒, 绝对地板)  —— 用合成音轨网格搜索调出来的
BAND_CFG = {"kick": (0.65, 0.22, 0.004),
            "snare": (0.70, 0.16, 0.014),
            "hat": (0.40, 0.11, 0.010)}


class _OpenTimeout(Exception):
    """开流超时：PortAudio 的死锁信号。"""


class AudioEngine(threading.Thread):
    daemon = True

    def __init__(self, source=""):
        super().__init__(daemon=True)
        self.lock = threading.Lock()
        self.level = 0.0
        self.bass = 0.0
        self.mid = 0.0
        self.high = 0.0
        self.bpm = 0.0
        self.pitch_midi = -1.0
        self.events = queue.Queue(maxsize=256)
        self.mode = "starting"
        self._stop = False
        self._rate = 48000
        self._channels = 1
        # 音频来源："" = 跟着系统默认播放设备走；否则钉死某台设备的友好名
        self.source = (source or "").strip()
        self._src_gen = 0
        self._paused = False
        self.last_tick = time.time()   # 采集线程心跳，供看门狗判断是否卡死
        self._stuck = 0                # 连续开流超时次数
        self.need_relaunch = False     # 底层反复卡死，请 UI 重启程序
        self.bound_name = None
        self._init_dsp()

    def set_source(self, name):
        """设置音频来源（空串=跟随默认）。会立刻重建采集，不用重启程序。"""
        name = (name or "").strip()
        if name == self.source:
            return
        self.source = name
        self._src_gen += 1
        self._log("source -> %s" % (name or "(跟随系统默认)"))

    # ---------- DSP 初始化 ----------
    def _init_dsp(self):
        sr = float(self._rate)
        self._win = np.hanning(N)
        f = np.fft.rfftfreq(N, 1.0 / sr)
        self._freqs = f
        self._band_mask = {k: (f >= lo) & (f < hi) for k, (lo, hi) in BANDS.items()}
        self._spec_hist = collections.deque(maxlen=17)
        self._flux_hist = {k: collections.deque(maxlen=45) for k in BANDS}
        self._prev_e = {k: 0.0 for k in BANDS}
        self._last_hit = {k: 0.0 for k in BANDS}
        self._level_s = 0.0

        # 音高用的长窗
        self._buf = np.zeros(NF)
        self._win_long = np.hanning(NF)
        self._ff = np.fft.rfftfreq(NFFT_FINE, 1.0 / sr)
        self._df = sr / NFFT_FINE
        self._pitch_tick = 0

        self._bass_hist = collections.deque(maxlen=7)
        self._mel_hist = collections.deque(maxlen=7)
        self._bass_note = None
        self._last_bass = 0.0
        self._last_note = 0.0
        self._mel_pc = -1
        self._chord_pc = -1
        self._chord_cand = -1
        self._chord_since = 0.0
        self._last_chord = 0.0
        self._beats = collections.deque(maxlen=12)
        self._bpm_s = 0.0

        # 音级 -> 精频谱索引
        self._pc_idx = {i: [] for i in range(12)}
        for i, fr in enumerate(self._ff):
            if 65.0 <= fr <= 2000.0:
                midi = 69.0 + 12.0 * math.log2(fr / 440.0)
                self._pc_idx[int(round(midi)) % 12].append(i)
        self._pc_idx = {k: np.array(v, dtype=np.int32) for k, v in self._pc_idx.items()}

        # 台面 LED 电平柱用的 8 段对数频谱
        edges = np.geomspace(45.0, 12000.0, UI_BANDS + 1)
        self._ui_masks = [(f >= edges[i]) & (f < edges[i + 1]) for i in range(UI_BANDS)]
        self._ui_peak = np.full(UI_BANDS, 1e-4)
        self.bands = np.zeros(UI_BANDS)

    # ---------- 调试日志（采集出问题时看这个，只有几十行） ----------
    def _log(self, msg):
        try:
            slot = os.environ.get("DJPET_SLOT", "1")
            name = "djpet_audio.log" if slot in ("", "1") else "djpet_audio_%s.log" % slot
            p = os.path.join(tempfile.gettempdir(), name)
            if os.path.exists(p) and os.path.getsize(p) > 64 * 1024:
                os.remove(p)
            with open(p, "a", encoding="utf-8") as f:
                f.write("%s %s\n" % (time.strftime("%m-%d %H:%M:%S"), msg))
        except Exception:
            pass

    # ---------- 打开采集 ----------
    def pause(self):
        """暂停采集（游戏模式用）：流会被关掉，线程留着，随时能醒。"""
        self._paused = True
        try:
            with self.lock:
                self._level_s = 0.0
                self.level = 0.0
                self.bass = 0.0
                self.mid = 0.0
                self.high = 0.0
                self.bands = np.zeros(UI_BANDS)
        except Exception:
            pass
        self._log("paused")

    def resume(self):
        self._paused = False
        self._log("resumed")

    def _open_stream(self, pa):
        if PA is not None and PA.IS_MAC:
            return self._open_stream_mac(pa)
        return self._open_stream_win(pa)

    # ---------- Windows：WASAPI loopback ----------
    def _open_stream_win(self, pa):
        info = pa.get_host_api_info_by_type(pyaudio.paWASAPI)
        key = int(info["defaultOutputDevice"])
        want = (self.source or (PA.default_playback_name()
                                if PA is not None else "") or "").strip()
        pinned = bool(self.source)
        dev = None
        if want:
            w = want.strip().lower()
            for lb in pa.get_loopback_device_info_generator():
                if lb["name"].replace("[Loopback]", "").strip().lower() == w:
                    dev = lb
                    break
        stale = False
        if dev is None:
            if pinned:
                self._log("pin: 找不到设备 %s，先退回默认" % want)
            spk = pa.get_device_info_by_index(key)
            if spk.get("isLoopbackDevice"):
                dev = spk
            else:
                for lb in pa.get_loopback_device_info_generator():
                    if spk["name"] in lb["name"]:
                        dev = lb
                        break
            stale = True
        if dev is not None:
            self._rate = int(dev["defaultSampleRate"])
            self._channels = min(2, max(1, int(dev["maxInputChannels"])))
            self._init_dsp()
            bound = dev["name"].replace("[Loopback]", "").strip()
            self.bound_name = bound
            self._log("open loopback [%d] %s rate=%d ch=%d%s" %
                      (int(dev["index"]), bound, self._rate, self._channels,
                       " (pinned)" if pinned else ""))
            if not pinned and want and want.strip().lower() != bound.lower():
                # 新设备不在 PyAudio 缓存的列表里（热插拔），没辙，先别来回折腾
                self._log("note: want %s, bound %s -> stop following" % (want, bound))
                bound = None
            return pa.open(
                format=pyaudio.paFloat32,
                channels=self._channels,
                rate=self._rate,
                frames_per_buffer=N,
                input=True,
                input_device_index=int(dev["index"]),
            ), "loopback", ("out", bound, pinned, self._src_gen)
        return self._open_mic(pa, info)

    # ---------- macOS：虚拟声卡当输入采集 ----------
    def _open_stream_mac(self, pa):
        want = (self.source or "").strip()
        pinned = bool(want)
        dev = PA.pick_capture_device(pa, want) if PA is not None else None
        if dev is None:
            self._log("mac: 没找到虚拟声卡%s，退回麦克风（装 BlackHole 后可抓系统声音）"
                      % (" " + want if pinned else ""))
            return self._open_mic(pa)
        self._rate = int(dev["defaultSampleRate"])
        self._channels = min(2, max(1, int(dev["maxInputChannels"])))
        self._init_dsp()
        bound = str(dev["name"]).strip()
        self.bound_name = bound
        self._log("open capture [%d] %s rate=%d ch=%d%s" %
                  (int(dev["index"]), bound, self._rate, self._channels,
                   " (pinned)" if pinned else ""))
        return pa.open(
            format=pyaudio.paFloat32,
            channels=self._channels,
            rate=self._rate,
            frames_per_buffer=N,
            input=True,
            input_device_index=int(dev["index"]),
        ), "loopback", ("out", bound, pinned, self._src_gen)

    def _open_mic(self, pa, info=None):
        dev = None
        if info is not None:
            try:
                dev = pa.get_device_info_by_index(int(info["defaultInputDevice"]))
            except Exception:
                dev = None
        if dev is None and PA is not None:
            dev = PA.microphone(pa)
        if dev is None:
            raise RuntimeError("no input device")
        mic_key = int(dev["index"])
        self._rate = int(dev["defaultSampleRate"])
        self._channels = 1
        self._init_dsp()
        self._log("open mic [%d] %s rate=%d" % (mic_key, dev["name"], self._rate))
        return pa.open(
            format=pyaudio.paFloat32,
            channels=1,
            rate=self._rate,
            frames_per_buffer=N,
            input=True,
            input_device_index=mic_key,
        ), "mic", ("in", mic_key, False, self._src_gen)

    @staticmethod
    def _default_key(pa, kind):
        """当前系统默认端点（out=默认播放，in=默认录音）。
        坑：PyAudio 实例会把"默认设备"缓存住，同一个实例里查永远是启动时那个，
        所以这里每次都开一个临时实例去看最新的。"""
        probe = pyaudio.PyAudio()
        try:
            info = probe.get_host_api_info_by_type(pyaudio.paWASAPI)
            return int(info["defaultOutputDevice" if kind == "out" else "defaultInputDevice"])
        finally:
            try:
                probe.terminate()
            except Exception:
                pass

    @staticmethod
    def _close_stream(stream):
        """关流放到后台线程里：设备休眠/拔掉时 stop_stream 会一直不返回，
        在采集线程里直接关会把整个采集卡死（表现就是换设备后再也没反应）。"""
        err = []

        def _do():
            try:
                stream.stop_stream()
            except Exception as e:
                err.append(repr(e))
            try:
                stream.close()
            except Exception as e:
                err.append(repr(e))

        th = threading.Thread(target=_do, daemon=True)
        th.start()
        th.join(1.0)
        return th.is_alive(), err

    def run(self):
        if pyaudio is None:
            self._fallback()
            return
        pa = None
        fails = 0
        # 复用同一个 PyAudio 实例：以前每次切音源都 terminate 再新建，
        # PortAudio 偶尔会卡死在 terminate/全局状态里，整条采集线程就再也不动了。
        while not self._stop:
            if self._paused:              # 游戏模式：不占音频端点，也不折腾 CPU
                time.sleep(0.2)
                continue
            self.last_tick = time.time()
            if pa is None:
                try:
                    pa = pyaudio.PyAudio()
                except Exception as e:
                    self._log("PyAudio 初始化失败 %r" % (e,))
                    pa = None
                    time.sleep(1.0)
                    continue
            try:
                stream, mode, key = self._open_timed(pa, 4.0)
            except _OpenTimeout:
                # PortAudio 偶发死锁：pa.open() 会永远不返回，整条线程就废了。
                # 超时先把这条线程和实例一起丢弃，多次仍不行就请上层重启程序。
                self._stuck += 1
                self._log("open 超时(%d)，丢弃当前 PyAudio 实例" % self._stuck)
                self._retire(pa)
                pa = None
                if self._stuck >= 3:
                    self._log("音频底层反复卡死，请求重启程序")
                    self.need_relaunch = True
                    self._fallback()
                    return
                time.sleep(0.6)
                continue
            except Exception as e:
                fails += 1
                self._log("open 失败(%d) %r" % (fails, e))
                time.sleep(0.3 if fails < 3 else 0.6)
                if fails >= 3:
                    fails = 0
                    self._retire(pa)      # 连续开不起来，才换新实例（后台退出，不挡线程）
                    pa = None
                continue
            fails = 0
            self._stuck = 0
            self.mode = mode
            switch = False
            try:
                switch = self._loop_stream(stream, key)
            except Exception:
                switch = True
            hung, errs = self._close_stream(stream)
            if hung:
                self._log("close timeout, 丢掉旧流继续")
                self._retire(pa)          # 旧实例已不可信，一起丢掉
                pa = None
            elif errs:
                self._log("close err %s" % errs)
            self.last_tick = time.time()
            if switch and not self._stop:
                time.sleep(0.25)          # 等系统把旧端点放开再重开
        self._retire(pa)

    def _open_timed(self, pa, timeout):
        """带超时地开流：PortAudio 的 open 可能永久阻塞，不能让它拖死采集线程。"""
        box = {}

        def _do():
            try:
                box["r"] = self._open_stream(pa)
            except Exception as e:      # noqa: BLE001
                box["e"] = e

        th = threading.Thread(target=_do, daemon=True)
        th.start()
        th.join(timeout)
        if th.is_alive():
            raise _OpenTimeout()
        if "e" in box:
            raise box["e"]
        return box["r"]

    @staticmethod
    def _retire(pa):
        """PyAudio.terminate() 可能永久阻塞，必须丢到后台线程并限时等待。"""
        if pa is None:
            return
        def _do():
            try:
                pa.terminate()
            except Exception:
                pass
        th = threading.Thread(target=_do, daemon=True)
        th.start()
        th.join(0.8)

    def _fallback(self):
        self.mode = "demo"
        beat = 0
        while not self._stop:
            time.sleep(0.5)
            beat += 1
            with self.lock:
                self.level = 0.45
                self.bass = 0.5
                self.mid = 0.35
                self.high = 0.25
                self.bpm = 120.0
            if beat % 2 == 1:
                self._push(("kick", None))
            else:
                self._push(("snare", None))
            if beat % 4 == 3:
                self._push(("hat", None))

    def _push(self, ev):
        try:
            self.events.put_nowait(ev)
        except queue.Full:
            pass

    # ---------- 单帧分析（离线测试可直接喂数据） ----------
    def _process(self, x, now=None):
        if x.size < N:
            return
        if now is None:
            now = time.time()
        x = x[:N].astype(np.float64)

        rms = float(np.sqrt(np.mean(x * x)) + 1e-9)
        self._level_s = self._level_s * 0.82 + min(1.0, rms * 9.0) * 0.18

        # --- HPSS + 频段瞬态 ---
        spec = np.abs(np.fft.rfft(x * self._win)) / 256.0
        self._spec_hist.append(spec)
        S = np.maximum(spec, 1e-9)
        if len(self._spec_hist) >= 5:
            H = np.median(np.asarray(self._spec_hist), axis=0)
        else:
            H = S
        P = np.maximum(S - H, 0.0)

        band_energy = {}
        for k, m in self._band_mask.items():
            e = float(P[m].sum())
            band_energy[k] = e
            fl = max(0.0, e - self._prev_e[k])
            self._prev_e[k] = e
            hist = self._flux_hist[k]
            hist.append(fl)
            if len(hist) >= 10:
                arr = np.asarray(hist)
                med = float(np.median(arr))
                mad = float(np.median(np.abs(arr - med))) + 1e-9
                p90 = float(np.percentile(arr, 90))
                factor, cool, floor = BAND_CFG[k]
                thr = max(med + 4.0 * mad, factor * p90, floor)
                if fl > thr and now - self._last_hit[k] > cool and self._level_s > 0.05:
                    self._last_hit[k] = now
                    if now - getattr(self, "_last_any", 0.0) > 0.09:
                        self._last_any = now
                        self._push((k, None))
                        if k == "kick":
                            with self.lock:
                                self._beats.append(now)

        # --- 音高 / 音级（2048 长窗，每 2 帧算一次） ---
        self._buf = np.concatenate((self._buf[N:], x))
        self._pitch_tick += 1
        if self._pitch_tick % 2 == 0 and self._level_s > 0.045:
            fine = np.abs(np.fft.rfft(self._buf * self._win_long, NFFT_FINE)) / 512.0

            fb, pb = self._peak(fine, 40.0, 260.0)
            if fb and pb > 3.0:
                midi = 69.0 + 12.0 * math.log2(fb / 440.0)
                self._bass_hist.append(midi)
                if len(self._bass_hist) >= 5:
                    m = float(np.median(self._bass_hist))
                    if now - self._last_bass > 0.30 and (
                            self._bass_note is None or abs(m - self._bass_note) > 0.7):
                        self._bass_note = m
                        self._last_bass = now
                        self._push(("bass", {"midi": int(round(m)), "pc": int(round(m)) % 12}))

            fm, pm = self._peak(fine, 200.0, 1400.0)
            if fm and pm > 3.6:
                midi = 69.0 + 12.0 * math.log2(fm / 440.0)
                self._mel_hist.append(midi)
                if len(self._mel_hist) >= 5:
                    m = float(np.median(self._mel_hist))
                    pc = int(round(m)) % 12
                    self.pitch_midi = m
                    if pc != self._mel_pc and now - self._last_note > 0.30:
                        self._mel_pc = pc
                        self._last_note = now
                        self._push(("note", {"pc": pc, "midi": int(round(m))}))

            chroma = np.zeros(12)
            for k in range(12):
                idx = self._pc_idx[k]
                if idx.size:
                    chroma[k] = float(fine[idx].sum())
            tot = chroma.sum()
            if tot > 1e-6:
                chroma /= tot
                top = int(np.argmax(chroma))
                if chroma[top] > 0.16:
                    if top != self._chord_cand:
                        self._chord_cand = top
                        self._chord_since = now
                    elif (top != self._chord_pc and now - self._chord_since > 0.8
                          and now - self._last_chord > 1.6):
                        self._chord_pc = top
                        self._last_chord = now
                        self._push(("chord", {"pc": top}))

        # --- 台面电平柱：8 段对数频谱，自适应归一化 + 快起慢落 ---
        uiv = np.array([float(spec[m].mean()) if m.any() else 0.0 for m in self._ui_masks])
        self._ui_peak = np.maximum(uiv, self._ui_peak * 0.995)
        norm = np.clip(uiv / np.maximum(self._ui_peak, 1e-6), 0.0, 1.0) ** 0.7
        bands_s = np.maximum(norm, self.bands * 0.86)

        with self.lock:
            self.level = self._level_s
            self.bass = float(min(1.0, band_energy.get("kick", 0.0) * 55.0))
            self.mid = float(min(1.0, band_energy.get("snare", 0.0) * 45.0))
            self.high = float(min(1.0, band_energy.get("hat", 0.0) * 40.0))
            self.bpm = self._bpm_s
            self.bands = bands_s

    def _peak(self, spec, lo, hi):
        m = (self._ff >= lo) & (self._ff < hi)
        idx = np.flatnonzero(m)
        if idx.size < 3:
            return None, 0.0
        seg = spec[idx]
        j = int(np.argmax(seg))
        top = float(seg[j])
        base = float(np.median(seg)) + 1e-9
        if top < 1e-5:
            return None, 0.0
        delta = 0.0
        if 0 < j < seg.size - 1:
            a, b, c = float(seg[j - 1]), top, float(seg[j + 1])
            den = a - 2.0 * b + c
            if abs(den) > 1e-12:
                delta = float(np.clip(0.5 * (a - c) / den, -0.5, 0.5))
        return float((idx[j] + delta) * self._df), top / base

    def _update_bpm(self):
        if len(self._beats) >= 6:
            arr = np.asarray(self._beats)
            ivs = np.diff(arr)
            if ivs.size < 5:
                return
            iv = float(np.median(ivs))
            spread = float(np.median(np.abs(ivs - iv))) / max(iv, 1e-6)
            if spread > 0.22:           # 拍子不稳就不更新
                return
            while iv < 0.40:            # 太快多半是数重了
                iv *= 2.0
            bpm = 60.0 / iv
            if 60.0 <= bpm <= 185.0:
                self._bpm_s = bpm if self._bpm_s <= 0 else self._bpm_s * 0.85 + bpm * 0.15

    def _loop_stream(self, stream, key=None):
        last_chk = time.time()
        last_log = last_chk
        last_data = last_chk
        last_decay = 0.0
        nf, peak = 0, 0.0
        while not self._stop:
            # 不能死等 read：设备没声音时（比如用户在别的端点上放歌）read 会一直阻塞，
            # 那样就永远查不到"默认播放设备被换掉了"。所以先看有没有够一帧的数据。
            try:
                avail = stream.get_read_available()
            except Exception:
                avail = N
            raw = b""
            if avail >= N:
                try:
                    raw = stream.read(N, exception_on_overflow=False)
                except Exception:
                    return True      # 设备拔掉 / 端点失效 -> 让外面重开
            else:
                time.sleep(0.008)
            if raw:
                x = np.frombuffer(raw, dtype=np.float32)
                if x.size:
                    ch = self._channels
                    if ch > 1 and x.size >= ch:
                        x = x.reshape(-1, ch).mean(axis=1)
                    nf += 1
                    peak = max(peak, float(np.abs(x).max()))
                    self._process(x)
                    self._update_bpm()
                    last_data = time.time()
            now = time.time()
            self.last_tick = now
            if self._paused:
                return True          # 游戏模式开了，先关流
            # 设备不发声时 loopback 可能干脆不给数据（frames=0），电平就一直是老值，
            # 桌宠会一直举着爪子。静默超过 0.3s 就按时间慢慢往下放。
            if now - last_data > 0.30 and now - last_decay >= 0.08:
                last_decay = now
                with self.lock:
                    self._level_s *= 0.35
                    self.level = self._level_s
                    self.bass *= 0.45
                    self.mid *= 0.45
                    self.high *= 0.45
                    self.bands = self.bands * 0.5
            if now - last_log >= 5.0:
                last_log = now
                self._log("5s frames=%d peak=%.3f level=%.2f av=%d" %
                          (nf, peak, self.level, avail))
                nf, peak = 0, 0.0
            if key is not None and len(key) > 3 and key[3] != self._src_gen:
                self._log("source changed, reopen")
                return True          # 设置面板里换了"音源"
            if key is not None and key[0] == "out":
                pinned = bool(key[2])
                if pinned:
                    if not key[1] and now - last_chk >= 10.0:
                        last_chk = now
                        return True  # 上次没找到指定设备（热插拔），过一会儿再找
                elif key[1] and now - last_chk >= 2.0:
                    last_chk = now
                    try:
                        cur = PA.default_playback_name() if PA is not None else None
                    except Exception as e:
                        self._log("probe err %r" % (e,))
                        cur = None
                    if cur and cur.strip().lower() != key[1].strip().lower():
                        self._log("switch: default %s -> %s, reopen" % (key[1], cur))
                        return True  # 用户把默认播放设备换成音箱/耳机了
        return False

    # ---------- 对外 ----------
    def snapshot(self):
        with self.lock:
            return self.level, self.bass, self.mid, self.high

    def tempo(self):
        with self.lock:
            return self.bpm

    def beat_state(self):
        """(最近一次判定到 kick 的时间, 当前 bpm)。给拍点时钟做相位对齐用"""
        with self.lock:
            t = self._beats[-1] if self._beats else 0.0
            return t, self.bpm

    def spectrum(self):
        """8 段电平（0..1），给台面 LED 柱用"""
        with self.lock:
            return [float(v) for v in self.bands]

    def drain(self):
        out = []
        while True:
            try:
                out.append(self.events.get_nowait())
            except queue.Empty:
                break
        return out

    def stop(self):
        self._stop = True