# Going Faster Studio

자동차 유튜버가 **한 편의 기획안에서 FilmCraft 편집본까지** 이어서 작업하는 Windows 제작 키트입니다. 첫 예제는 ‘기어를 내리면 엔진 소리가 왜 달라질까?’입니다. 30초 영상과 원본 편집 프로젝트가 들어 있어 직접 자막을 고치고 3D 장면을 바꿔볼 수 있습니다.

![FilmCraft에서 렌더한 레브매칭 설명 장면](docs/sample.jpg)

## 먼저 30초 편집해 보기

**처음 쓰는 분은 ZIP을 모두 풀고 `Studio.cmd`를 더블클릭하세요.** 1번은 완성 영상 재생, 2번은 FilmCraft 편집 사본, 3번은 새 기획표, 4번은 3D 뷰어입니다. 프로그램이 없는 PC에서는 5번으로 도구를 설치한 뒤 다시 선택하세요. PowerShell 파일 실행이 조직 정책으로 제한된 PC는 관리자 지침을 따르세요.

1. 저장소 ZIP을 전부 풀고 최상위 폴더에서 PowerShell을 엽니다.
2. FilmCraft가 이미 설치되어 있으면 `.\start-demo.ps1`을 실행합니다. 새 작업 사본이 열립니다. 직접 열려면 [starter.fcproj](examples/rev-match/starter.fcproj)와 옆의 `media` 폴더를 함께 복사하세요. [완성 MP4](examples/rev-match/preview.mp4)는 설치 없이 재생할 수 있습니다.
3. 14초로 이동해 맨 위 **한국어 자막** 트랙의 ‘레브매칭이라고 해요.’ 클립을 선택합니다. 텍스트 한 단어를 바꾸고 저장합니다. **Blender · 기어 쌍** 트랙을 숨기면 앞 5.5초의 모형만 사라집니다. 내레이션은 A1에서 독립적으로 음소거할 수 있습니다.
4. 저장한 사본을 닫았다 열어 두 변경이 남았는지 확인합니다.

## 제작 도구 설치

Windows x64를 기준으로 했습니다. PowerShell의 현재 폴더에서 실행합니다.

```powershell
.\setup.ps1 -InstallTools -Transcription
.\start-demo.ps1
```

설치 스크립트는 발견한 도구를 재사용합니다. 누락된 Node.js LTS, FFmpeg, Blender, uv는 Windows 패키지 관리자(winget)에서 설치합니다. FilmCraft 0.21.1은 공식 휴대용 ZIP의 SHA-256을 검사해 프로젝트의 `.tools`에 둡니다. Three.js와 브라우저 제어 모듈은 `npm ci`로 설치하고, 전사용 Python 3.11 환경은 `.venv`에 둡니다. Node 20 이상이 필요합니다. 별도 설치 위치는 `FILMCRAFT_CLI`로 지정할 수 있습니다. 패키지 설치에는 인터넷이 필요하고 환경에 따라 Windows가 설치 승인을 요청합니다.

- 이미 도구가 있으면 `.\setup.ps1`로 웹 모듈을 준비하고 버전을 확인합니다. 전사만 추가하려면 `.\setup.ps1 -Transcription`을 실행합니다.
- 3D 뷰어 캡처에는 Chrome 또는 Edge가 필요합니다. 별도 경로는 `STUDIO_BROWSER`로 지정합니다.
- 예제에는 모델 가중치가 필요 없습니다. 새 영상 전사용 모델과 GPU 런타임은 아래 절차에서 선택합니다. 기본 예제는 API 키나 외부 생성 서비스 없이 작동합니다.

## 내 영상 한 편 만들기

| 단계 | 입력 | 남는 결과 |
|---|---|---|
| 기획·대본 | 주제, 형식, 타깃, 확인한 차량 자료 | 질문·내레이션·근거·촬영표가 들어간 plan.md |
| Blender | 부품 형상, 재질, 조명, 카메라 | 수정 가능한 .blend, GLB, 투명 4K PNG |
| Three.js | 같은 GLB | 브라우저에서 회전·확대할 수 있는 모형, 다른 시점의 4K PNG |
| 한국어 자막 | 편집이 끝난 영상 또는 최종 음성 | 단어 시각 JSON, 자동 SRT, 교정 JSON·SRT |
| FilmCraft | 컷 목록, 원본 미디어, 교정 자막 | 트랙별 편집 프로젝트, 편집기에서 내보낸 영상 |

```powershell
node src/studio.mjs new work/my-review "저속에서 승차감이 달라지는 이유" "시승기"
node src/studio.mjs probe "D:/footage/test-drive.mp4"
node src/studio.mjs assemble work/my-review/episode.json first-cut.fcproj
```

`new`는 시승기·비교·원리 설명 중 선택한 형식에 맞춰 기획표와 편집 가능한 제목 시퀀스를 만듭니다. 차량별 대본은 시청자 질문, 촬영 메모, 출처를 바탕으로 작성합니다. 완성된 예시는 [30초 대본과 촬영표](examples/rev-match/plan.md)에 있습니다. [제작 안내](docs/production.md)에 실제 촬영본 컷의 인·아웃, 분수 프레임률, 엔진음 분리, 그래픽 교체 방법을 정리했습니다.

## Blender와 Three.js에서 같은 부품 보기

```powershell
blender -b --factory-startup --python-exit-code 1 --python tools/gear_scene.py -- work/gear-shot
npm run viewer -- work/gear-shot/gears.glb
```

출력된 로컬 주소를 브라우저에서 엽니다. 드래그로 시점을 바꾸고 휠로 확대합니다. 다른 PowerShell에서 아래 명령을 실행하면 코드에 지정된 시점의 4K 스틸을 따로 저장합니다. 영상 예제의 0–5.5초에는 Blender 스틸, 5.5–11초에는 Three.js 스틸이 들어 있습니다. 모형의 치수와 곡선은 설명용입니다.

```powershell
npm run capture -- work/gear-shot/gears.glb work/gear-shot/web-view.png
```

## 한국어 자막 생성과 교정

예제 영상의 단어 시각·교정 전후 SRT는 [captions](examples/rev-match/captions)에 있습니다. 새 ASR 결과는 모델·설정에 따라 달라집니다. 기본 GPU는 CUDA float16입니다. CUDA 12용 cuBLAS와 호환 cuDNN을 준비하고, DLL을 별도 관리하면 `STUDIO_CUDA_BIN`에 해당 폴더를 지정하세요. CPU에서 실행하려면 `--model small --device cpu`를 선택합니다.

```powershell
.\.venv\Scripts\python.exe tools/captions.py transcribe examples/rev-match/preview.mp4 work/asr --model large-v3 --device cuda --download
```

`--download`는 최초 모델 다운로드를 허용합니다. Hugging Face의 기본 캐시 또는 `HF_HOME` 위치를 사용합니다. 이미 받은 CTranslate2 모델은 `--model "D:/models/large-v3"`처럼 지정하고 `--download`를 생략하세요. 전사 실패 시 출력 폴더를 완성본으로 남기지 않습니다.

생성된 `work/asr/raw.srt`를 영상과 대조합니다. `edits.json`에 **이번 전사의 실제 자막 번호**와 교정할 문장을 넣으세요. 예를 들어 6번이 해당 대사라면 `{"6":"레브매칭이라고 해요."}`입니다. 원문과 시각을 기록한 뒤 아래 명령으로 별도 파일을 만듭니다.

```powershell
.\.venv\Scripts\python.exe tools/captions.py review work/asr/raw.json work/asr/edits.json work/review
```

작업 사본의 `episode.json`에서 `captions` 경로를 교정 SRT로 바꾸고 `assemble`을 새 출력 이름으로 실행합니다. 편집 타임라인이 달라졌으면 최종 컷으로 자막 시각도 다시 맞춥니다.

## Orca·Codex에서 자연어로 사용하기

이 저장소 폴더를 프로젝트로 엽니다. 두 스킬이 `.agents/skills`에 포함되어 있습니다. 설치된 편집기를 CLI로 제어하기 때문에 기본 제작에 MCP 서버 등록은 필요하지 않습니다.

> $automotive-studio 같은 속도에서 기어를 내리면 왜 엔진음이 달라지는지 30초로 기획해줘. 각 문장에 촬영 컷이나 3D 화면을 붙이고, 실측값과 설명용 그래픽을 구분해줘. 예시 편집본의 사본에서 작업해줘.

> $open-subtitle-studio 최종 편집본을 한국어로 받아써줘. 레브매칭과 다운시프트를 확인하고 교정 전후 SRT와 같은 시각의 JSON을 남겨줘.

[검증 범위](docs/verification.md) · [외부 구성 요소와 예제 이용 범위](NOTICE.md) · [코드 라이선스](LICENSE)

