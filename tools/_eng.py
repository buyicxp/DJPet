import sys, time
sys.path.insert(0, r"D:\DJPet\src")
import audio_engine as AE
eng = AE.AudioEngine()
eng.start()
time.sleep(1.5)
print("mode", eng.mode, "level", round(eng.level,3))
time.sleep(3.0)
print("last level", round(eng.level,3))
eng.stop(); time.sleep(0.3)
