$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
while($true){
    Write-Host ""
    Write-Host "Going Faster Studio"
    Write-Host "1. 30초 완성 영상 보기"
    Write-Host "2. FilmCraft 편집 사본 열기"
    Write-Host "3. 내 영상 기획 시작"
    Write-Host "4. 브라우저에서 3D 모형 보기"
    Write-Host "5. 제작 도구 설치 또는 확인"
    Write-Host "0. 끝내기"
    $choice=Read-Host '선택'
    try{
        switch($choice){
            '0'{return}
            '1'{Invoke-Item -LiteralPath 'examples/rev-match/preview.mp4'}
            '2'{& .\start-demo.ps1}
            '3'{
                $topic=Read-Host '영상의 주제'
                $format=Read-Host '형식 (시승기, 비교, 원리 설명)'
                $folder=Join-Path 'work' ('episode-'+(Get-Date -Format 'yyyyMMdd-HHmmss'))
                & node src/studio.mjs new $folder $topic $format
                if($LASTEXITCODE){throw '기획 폴더를 생성하지 못했습니다.'}
                Invoke-Item -LiteralPath $folder
            }
            '4'{& node web/server.mjs --open}
            '5'{& .\setup.ps1 -InstallTools -Transcription}
        }
    }catch{Write-Host $_.Exception.Message -ForegroundColor Yellow}
}

