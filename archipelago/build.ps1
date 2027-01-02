param([string]$Godot="godot")
$ErrorActionPreference='Stop'
Push-Location $PSScriptRoot
try {
$out=New-Item -Force -ItemType Directory ../dist/LintasSelat3D
$exe=Join-Path $out.FullName LintasSelat3D.exe
& $Godot --headless --import
if ($LASTEXITCODE) { throw "Impor gagal" }
& $Godot --headless --export-release 'Windows Desktop' $exe
if ($LASTEXITCODE -or !(Test-Path $exe) -or !(Test-Path "$out/LintasSelat3D.pck")) { throw "Ekspor gagal" }
Set-Content "$out/Mainkan.cmd" '@start "" "%~dp0LintasSelat3D.exe"' -Encoding ascii
Set-Content "$out/Mainkan_Laptop_Ringan.cmd" '@start "" "%~dp0LintasSelat3D.exe" --rendering-method gl_compatibility --resolution 1280x720 -- --low' -Encoding ascii
Copy-Item README_3D.md "$out/README.txt"
Copy-Item ASSET_LICENSES.md "$out/KREDIT.txt"
Copy-Item KONTROL.txt $out.FullName
Compress-Archive -Path $out.FullName -DestinationPath ../dist/LintasSelat3D.zip -Force

} finally { Pop-Location }
