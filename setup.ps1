[CmdletBinding()]
param([switch]$InstallTools,[switch]$Transcription)
$ErrorActionPreference='Stop'
Push-Location $PSScriptRoot
try {
    $packages=@{'node'='OpenJS.NodeJS.LTS';'ffmpeg'='Gyan.FFmpeg';'blender'='BlenderFoundation.Blender'}
    if($Transcription){$packages['uv']='astral-sh.uv'}
    if($InstallTools){& (Join-Path $PSScriptRoot 'tools/get-filmcraft.ps1')}
    foreach($tool in $packages.Keys){
        if(!(Get-Command $tool -ErrorAction SilentlyContinue) -and $InstallTools){
            & winget install --id $packages[$tool] --exact --source winget
            if($LASTEXITCODE){throw "winget failed for $tool"}
        }
    }
    $env:Path += ';'+[Environment]::GetEnvironmentVariable('Path','Machine')+';'+[Environment]::GetEnvironmentVariable('Path','User')
    if(!(Get-Command npm.cmd -ErrorAction SilentlyContinue)){throw 'Install Node.js LTS, reopen PowerShell, and retry setup.'}
    & npm.cmd ci --ignore-scripts --no-audit --no-fund
    if($LASTEXITCODE){throw 'npm ci failed'}
    if($Transcription){
        if(!(Test-Path -LiteralPath '.venv/Scripts/python.exe')){
            & uv venv --python 3.11 .venv
            if($LASTEXITCODE){throw 'Could not prepare Python 3.11'}
        }
        & uv pip install --python .venv/Scripts/python.exe -r requirements.txt
        if($LASTEXITCODE){throw 'Could not install transcription dependencies'}
    }
    & node src/studio.mjs doctor
    if($LASTEXITCODE){throw 'Could not run diagnostics'}
} finally {Pop-Location}
