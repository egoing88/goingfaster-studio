$ErrorActionPreference='Stop'
$studio=Split-Path $PSScriptRoot -Parent
$localTool=Join-Path $studio '.tools/filmcraft'
$candidates=@($env:FILMCRAFT_CLI,(Join-Path $localTool 'filmcraft-cli.exe'),(Join-Path $env:LOCALAPPDATA 'Programs/ArtCraft/FilmCraft/filmcraft-cli.exe'),(Join-Path $env:ProgramFiles 'ArtCraft/FilmCraft/filmcraft-cli.exe'))
if(Get-Command filmcraft-cli -ErrorAction SilentlyContinue){return}
foreach($p in $candidates){if($p -and (Test-Path -LiteralPath $p -PathType Leaf)){return}}
if(Test-Path -LiteralPath $localTool){throw 'Existing .tools/filmcraft directory is incomplete. Set FILMCRAFT_CLI to a working installation.'}
$arch=[Runtime.InteropServices.RuntimeInformation]::OSArchitecture.ToString().ToLowerInvariant()
$hashes=@{x64='f30e9b77f48a443ad7a226b2a61e7eae12cb72a7cfa242213a768f46f6a14890';arm64='2b9a8466bf4b1710b3a3729a2426036050f550fac41f2a0481790a37a314484d'}
if(!$hashes.ContainsKey($arch)){throw 'A Windows x64 or ARM64 installation is required.'}
$parent=New-Item -ItemType Directory -Force -Path (Join-Path $studio '.tools')
$temp=New-Item -ItemType Directory -Path (Join-Path $parent.FullName ([guid]::NewGuid().ToString('N')))
$zip=Join-Path $temp.FullName 'filmcraft.zip'
Invoke-WebRequest -UseBasicParsing -Uri "https://github.com/storytold/filmcraft/releases/download/v0.21.1/filmcraft-0.21.1-windows-$arch-portable.zip" -OutFile $zip
if((Get-FileHash -Algorithm SHA256 -LiteralPath $zip).Hash -ne $hashes[$arch]){throw 'FilmCraft checksum mismatch'}
Expand-Archive -LiteralPath $zip -DestinationPath (Join-Path $temp.FullName 'unpacked')
$found=@(Get-ChildItem (Join-Path $temp.FullName 'unpacked') -Recurse -Filter filmcraft-cli.exe)
if($found.Count -ne 1){throw 'Unexpected FilmCraft archive layout'}
if(!(Test-Path (Join-Path $found[0].DirectoryName 'filmcraft.exe'))){throw 'FilmCraft desktop not found'}
if(!(($found[0].Directory.FullName+'\').StartsWith($temp.FullName+'\',[StringComparison]::OrdinalIgnoreCase))){throw 'Unexpected extraction path'}
Move-Item -LiteralPath $found[0].DirectoryName -Destination $localTool
Remove-Item -LiteralPath $zip

