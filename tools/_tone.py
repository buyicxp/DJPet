import sys, pyaudiowpatch as pyaudio, numpy as np
dev = int(sys.argv[1]) if len(sys.argv) > 1 else 15
pa = pyaudio.PyAudio()
rate = 48000
st = pa.open(format=pyaudio.paFloat32, channels=2, rate=rate, output=True,
             frames_per_buffer=1024, output_device_index=dev)
t = np.arange(int(rate*3.2))/rate
amp = 0.30*(0.5+0.5*np.sin(2*np.pi*2.2*t))
x = (amp*np.sin(2*np.pi*110*t)).astype(np.float32)
st.write(np.repeat(x.reshape(-1,1),2,axis=1).tobytes())
st.stop_stream(); st.close(); pa.terminate()
