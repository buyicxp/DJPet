Add-Type @"
using System;
using System.Runtime.InteropServices;
public class W {
  [DllImport("user32.dll")] public static extern IntPtr FindWindowEx(IntPtr p, IntPtr c, string cls, string win);
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc cb, IntPtr l);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  public struct RECT { public int L, T, R, B; }
}
"@
$p = Get-Process DJPet
$targets = @()
$cb = [W+EnumProc]{ param($h, $l) $pid2 = 0; [W]::GetWindowThreadProcessId($h, [ref]$pid2) | Out-Null; if ($pid2 -eq $p.Id) { $script:targets += $h }; return $true }
[W]::EnumWindows($cb, [IntPtr]::Zero) | Out-Null
"windows: $($targets.Count)"
foreach ($h in $targets) { $r = New-Object W+RECT; [W]::GetWindowRect($h, [ref]$r) | Out-Null; "  $h  $($r.L),$($r.T) - $($r.R),$($r.B)" }
$main = $targets | Select-Object -First 1
[W]::PostMessage($main, 0x0204, [IntPtr]0x2, [IntPtr]0x00200020) | Out-Null
Start-Sleep -Milliseconds 80
[W]::PostMessage($main, 0x0205, [IntPtr]0x0, [IntPtr]0x00200020) | Out-Null
Start-Sleep 2
"posted"
