param([switch]$Exercise,[switch]$Gears)
$ErrorActionPreference='Stop'
Push-Location $PSScriptRoot
try{
    $candidates=@($env:FILMCRAFT_CLI,(Join-Path $PSScriptRoot '.tools/filmcraft/filmcraft-cli.exe'),(Join-Path $env:LOCALAPPDATA 'Programs/ArtCraft/FilmCraft/filmcraft-cli.exe'),(Join-Path $env:ProgramFiles 'ArtCraft/FilmCraft/filmcraft-cli.exe'))
    $fromPath=Get-Command filmcraft-cli -ErrorAction SilentlyContinue
    if($fromPath){$candidates+=@($fromPath.Source)}
    $editor=$null
    foreach($p in $candidates){
        if($p -and (Test-Path -LiteralPath $p)){
            $desktop=Join-Path (Split-Path $p -Parent) 'filmcraft.exe'
            if(Test-Path -LiteralPath $desktop){$editor=$desktop;break}
        }
    }
    if(!$editor){throw 'Run .\setup.ps1 -InstallTools or set FILMCRAFT_CLI first.'}
    $work=New-Item -Type Directory -Force -Path (Join-Path $PSScriptRoot 'work')
    $example=if($Gears){'rev-match'}else{'heel-toe'}
    $folder=Join-Path $work.FullName ($example+'-'+(Get-Date -Format 'yyyyMMdd-HHmmss-fff'))
    if(Test-Path -LiteralPath $folder){throw 'Demo folder already exists'}
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot "examples/$example") -Destination $folder -Recurse
    $project=Join-Path $folder 'starter.fcproj'
    if($Exercise -and !$Gears){$project=Join-Path $folder 'exercise.fcproj'}
    Start-Process -FilePath $editor -ArgumentList ('"'+$project+'"')
    Write-Output $project
}finally{Pop-Location}

