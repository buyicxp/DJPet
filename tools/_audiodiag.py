import pyaudiowpatch as pyaudio, numpy as np, threading, time
pa = pyaudio.PyAudio()
info = pa.get_host_api_info_by_type(pyaudio.paWASAPI)
di = info["defaultOutputDevice"]
print("默认输出 idx=%d  %s" % (di, pa.get_device_info_by_index(di)["name"]))
print()
lbs = [pa.get_device_info_by_index(i) for i in range(pa.get_device_count())
       if pa.get_device_info_by_index(i).get("isLoopbackDevice")]
outs = [pa.get_device_info_by_index(i) for i in range(pa.get_device_count())
        if pa.get_device_info_by_index(i)["maxOutputChannels"] > 0
        and not pa.get_device_info_by_index(i).get("isLoopbackDevice")
        and pa.get_device_info_by_index(i)["hostApi"] == info["index"]]

def tone(rate, sec=1.4):
    t = np.arange(int(rate * sec)) / rate
    return (0.35 * np.sin(2 * np.pi * 440.0 * t)).astype(np.float32)

for lb in lbs:
    base = lb["name"].replace("[Loopback]", "").strip()
    cand = [o for o in outs if o["name"].strip() == base]
    print("== loopback %d %s | 输出端点 %s" % (lb["index"], base, [(o["index"], o["defaultSampleRate"]) for o in cand]))
    if not cand:
        print("   没有匹配的输出端点，跳过")
        continue
    o = sorted(cand, key=lambda d: abs(d["defaultSampleRate"] - lb["defaultSampleRate"]))[0]
    rate = int(min(o["defaultSampleRate"], lb["defaultSampleRate"]))
    peak = [0.0]
    err = []
    def play():
        try:
            st = pa.open(format=pyaudio.paFloat32, channels=2, rate=rate, output=True,
                         frames_per_buffer=1024, output_device_index=int(o["index"]))
            buf = tone(rate)
            st.write(np.repeat(buf.reshape(-1, 1), 2, axis=1).tobytes())
            st.stop_stream(); st.close()
        except Exception as e:
            err.append(repr(e))
    th = threading.Thread(target=play); th.start()
    try:
        cap = pa.open(format=pyaudio.paFloat32, channels=2, rate=rate, input=True,
                      frames_per_buffer=1024, input_device_index=int(lb["index"]))
        t0 = time.time()
        while time.time() - t0 < 1.6:
            av = cap.get_read_available()
            if av >= 1024:
                raw = cap.read(1024, exception_on_overflow=False)
                x = np.frombuffer(raw, dtype=np.float32)
                if x.size: peak[0] = max(peak[0], float(np.abs(x).max()))
            else:
                time.sleep(0.005)
        cap.stop_stream(); cap.close()
    except Exception as e:
        print("   采集失败:", repr(e))
    th.join()
    print("   峰值 %.4f  输出错误 %s" % (peak[0], err))
pa.terminate()
