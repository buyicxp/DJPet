import time, pyaudiowpatch as pyaudio
pa = pyaudio.PyAudio()
def d():
    i = pa.get_host_api_info_by_type(pyaudio.paWASAPI)
    return i["defaultOutputDevice"], pa.get_device_info_by_index(i["defaultOutputDevice"])["name"][:22]
for k in range(6):
    print(k, d(), flush=True)
    time.sleep(2)
pa.terminate()
