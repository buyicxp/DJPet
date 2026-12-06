import pyaudiowpatch as pyaudio
pa = pyaudio.PyAudio()
info = pa.get_host_api_info_by_type(pyaudio.paWASAPI)
print("defaultOutputDevice idx =", info["defaultOutputDevice"])
spk = pa.get_device_info_by_index(info["defaultOutputDevice"])
print("default out:", spk["name"], "| loopback?", spk.get("isLoopbackDevice"))
print("---- WASAPI 输出设备 ----")
for i in range(pa.get_device_count()):
    d = pa.get_device_info_by_index(i)
    if d.get("isLoopbackDevice"):
        print(" [LB] %2d %-55s ch=%d sr=%d" % (i, d["name"], d["maxInputChannels"], d["defaultSampleRate"]))
print("---- 所有输出端点 ----")
for i in range(pa.get_device_count()):
    d = pa.get_device_info_by_index(i)
    if d["maxOutputChannels"] > 0 and not d.get("isLoopbackDevice"):
        print(" [OUT] %2d %-55s ch=%d sr=%d" % (i, d["name"], d["maxOutputChannels"], d["defaultSampleRate"]))
pa.terminate()
