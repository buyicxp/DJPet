import time, numpy as np, pyaudiowpatch as pyaudio
pa = pyaudio.PyAudio()
info = pa.get_host_api_info_by_type(pyaudio.paWASAPI)
d = pa.get_device_info_by_index(info["defaultOutputDevice"])
for lb in pa.get_loopback_device_info_generator():
    if d["name"] in lb["name"]:
        target = lb; break
st = pa.open(format=pyaudio.paFloat32, channels=2, rate=48000, frames_per_buffer=1024,
             input=True, input_device_index=int(target["index"]))
print("main stream on", target["name"])
for i in range(4):
    t0 = time.time()
    p2 = pyaudio.PyAudio()
    idx = p2.get_host_api_info_by_type(pyaudio.paWASAPI)["defaultOutputDevice"]
    p2.terminate()
    got = 0
    t1 = time.time()
    while time.time() - t1 < 0.4:
        if st.get_read_available() >= 1024:
            st.read(1024, exception_on_overflow=False); got += 1
        else:
            time.sleep(0.005)
    print("probe", i, "default", idx, "probe_ms %.0f" % ((time.time()-t0)*1000), "blocks", got)
st.stop_stream(); st.close(); pa.terminate()
print("done")
