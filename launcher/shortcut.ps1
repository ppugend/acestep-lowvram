# Creates a desktop shortcut to start.bat. With -Check: exit 1 if that shortcut already exists.
param([switch]$Check)
$start = Join-Path (Split-Path $PSScriptRoot) 'start.bat'
$path = Join-Path ([Environment]::GetFolderPath('Desktop')) 'ACE-Step lowvram.lnk'
$link = (New-Object -ComObject WScript.Shell).CreateShortcut($path)
if ($Check) { exit [int]((Test-Path -LiteralPath $path) -and $link.TargetPath -eq $start) }
$link.TargetPath = $start
$link.WorkingDirectory = Split-Path $start
try { $link.Save(); 'Created "ACE-Step lowvram" on the desktop.' } catch { "Could not create the shortcut: $_" }
