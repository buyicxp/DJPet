Add-Type -AssemblyName System.Windows.Forms
Add-Type @"
using System;using System.Runtime.InteropServices;
public class M {
 [DllImport("user32.dll")] public static extern bool SetCursorPos(int X,int Y);
 [DllImport("user32.dll")] public static extern void mouse_event(uint f,uint x,uint y,uint d,int e);
 public const uint LEFTDOWN=0x02, LEFTUP=0x04, RIGHTDOWN=0x08, RIGHTUP=0x10;
}
"@
$r = [System.Windows.Forms.Screen]::PrimaryScreen.WorkingArea
$px = $r.Right - 24 - 186
$py = $r.Bottom - 8 - 200
[M]::SetCursorPos($px, $py); Start-Sleep -Milliseconds 300
[M]::mouse_event([M]::LEFTDOWN,0,0,0,0); Start-Sleep -Milliseconds 200
for($i=1;$i -le 12;$i++){ [M]::SetCursorPos($px-25*$i, $py-18*$i); Start-Sleep -Milliseconds 40 }
[M]::mouse_event([M]::LEFTUP,0,0,0,0); Start-Sleep -Milliseconds 400
Write-Output "dragged to $($px-300),$($py-216)"
Start-Sleep -Milliseconds 500
[M]::mouse_event([M]::RIGHTDOWN,0,0,0,0); [M]::mouse_event([M]::RIGHTUP,0,0,0,0)
Start-Sleep -Milliseconds 700
