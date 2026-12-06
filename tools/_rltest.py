"""验证自动重启用的 cmd 命令能真的把新进程拉起来（用 bat 打标记，不碰真程序）。"""
import os
import subprocess
import sys
import time

out = r"D:\DJPet\tools\_out"
os.makedirs(out, exist_ok=True)
mark = os.path.join(out, "_rl_mark.txt")
bat = os.path.join(out, "_rlmark.bat")
if os.path.exists(mark):
    os.remove(mark)
with open(bat, "w", encoding="gbk") as f:
    f.write('@echo off\r\necho ok> "%s"\r\n' % mark)

cmd = 'ping -n 3 127.0.0.1 >nul & start "" "%s"' % bat
subprocess.Popen(cmd, shell=True, creationflags=0x08000000)
t0 = time.time()
while time.time() - t0 < 8:
    if os.path.exists(mark):
        break
    time.sleep(0.3)
print("标记文件:", os.path.exists(mark), "耗时=%.1fs" % (time.time() - t0))
sys.exit(0 if os.path.exists(mark) else 1)

