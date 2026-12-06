Add-Type -AssemblyName System.Windows.Forms
Add-Type @"
using System;using System.Runtime.InteropServices;
public class M3 {
 [DllImport("user32.dll")] public static extern bool SetCursorPos(int X,int Y);
 [DllImport("user32.dll")] public static extern void mouse_event(uint f,uint x,uint y,uint d,int e);
 public const uint LEFTDOWN=0x02, LEFTUP=0x04;
}
"@
[M3]::SetCursorPos(2056, 698); Start-Sleep -Milliseconds 300
[M3]::mouse_event([M3]::LEFTDOWN,0,0,0,0); Start-Sleep -Milliseconds 200
for($x=2070;$x -le 2190;$x+=12){ [M3]::SetCursorPos($x,698); Start-Sleep -Milliseconds 60 }
[M3]::mouse_event([M3]::LEFTUP,0,0,0,0); Start-Sleep -Milliseconds 600
