param($path)
$s=New-Object -ComObject Shell.Application
$box=$s.Namespace(10)
foreach ($item in $box.Items()) {
 if ($item.Name -like 'AJK-selftest-847315*' -and $box.GetDetailsOf($item,1) -eq (Split-Path $path)) {
  "matched"
  $item.InvokeVerb('undelete')
  Start-Sleep 3
  if (!(Test-Path $path)) { $s.Namespace((Split-Path $path)).MoveHere($item,20); Start-Sleep 3 }
 }
}
Test-Path $path
