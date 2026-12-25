param($exe,$out)
Add-Type -AssemblyName System.Drawing
Add-Type 'using System;using System.Runtime.InteropServices;public class Capture{[DllImport("user32.dll")]public static extern bool PrintWindow(IntPtr w, IntPtr h,uint flags);[DllImport("user32.dll")]public static extern bool GetWindowRect(IntPtr w,int[] r);}'
$p=Start-Process -FilePath $exe -PassThru
try {
 Start-Sleep 16
 $p.Refresh()
 $w=$p.MainWindowHandle
 "pid $($p.Id) hwnd $w exited $($p.HasExited)"
 if ($w -ne 0) {
  $r=New-Object int[] 4
  [Capture]::GetWindowRect($w,$r)
  $b=[Drawing.Bitmap]::new(($r[2]-$r[0]),($r[3]-$r[1]))
  $g=[Drawing.Graphics]::FromImage($b)
  $h=$g.GetHdc()
  [Capture]::PrintWindow($w,$h,2)
  $g.ReleaseHdc($h)
  $b.Save("$out/window.png")
 }
} finally { if (!$p.HasExited) { Stop-Process -Id $p.Id } }
