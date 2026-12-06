import time, pyaudiowpatch as pyaudio
ts = []
for i in range(5):
    t0 = time.time()
    pa = pyaudio.PyAudio()
    info = pa.get_host_api_info_by_type(pyaudio.paWASAPI)
    _ = info["defaultOutputDevice"]
    pa.terminate()
    ts.append((time.time()-t0)*1000)
print("probe ms:", [round(x,1) for x in ts])
