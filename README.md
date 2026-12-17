# Going Faster Studio

Built by an automotive YouTuber. Explore a real 30-second heel-and-toe lesson, inspect the footwork in 3D, and edit the Korean captions, pedal animation, gauges and sound on separate FilmCraft tracks. The Windows toolkit also includes episode planning, Blender sources, a Three.js viewer and local transcription. Code is MIT licensed. [Sample media terms](NOTICE.md) apply separately.

[Windows kit · 전체 ZIP](https://github.com/egoing88/goingfaster-studio/releases/download/v0.2.0/goingfaster-studio-v0.2.0.zip) · [Offline 3D · 다운로드 후 브라우저에서 열기](https://github.com/egoing88/goingfaster-studio/releases/download/v0.2.0/goingfaster-heel-toe-3d.html) · [4K MP4](https://github.com/egoing88/goingfaster-studio/releases/download/v0.2.0/preview.mp4)

**브레이크를 밟은 채 어떻게 액셀까지 밟을까?** 고잉패스터가 만든 〈힐앤토, 왜 해야 할까?〉의 30초를 직접 편집해 보세요. 해설이 나오는 순간에 오른발을 다른 각도로 돌려 보고, 자막을 고치고, 기어 레버만 화면에서 빼 볼 수 있습니다.

[30초 영상](examples/heel-toe/preview.mp4) · [대본과 장면 구성](examples/heel-toe/plan.md) · [교정 전후 비교](examples/heel-toe/captions/edits.json) · [사용 범위](NOTICE.md)

![힐앤토 동작과 페달 입력을 함께 보여주는 30초 편집본의 21.25초 화면](docs/heel-toe.jpg)

이 Windows 키트에는 시승기 기획표, 촬영 컷 구성 도구, Blender 소스, Three.js 뷰어, 한국어 전사·교정 도구, FilmCraft 편집 프로젝트가 들어 있습니다. 힐앤토 예제는 실제 채널의 내레이션과 3D 설명 장면을 사용했습니다. 계기판 수치와 부품의 형상은 원리 설명용입니다.

## 첫 편집

ZIP을 전부 풀고 **Studio.cmd**를 엽니다. 1번 영상은 별도 제작 도구 없이 볼 수 있습니다. FilmCraft나 Node.js가 설치되어 있지 않다면 5번을 선택하세요. 이미 설치되어 있다면 웹 뷰어용 모듈은 아래의 `setup.ps1`로 준비합니다.

| 메뉴 | 직접 해 볼 일 |
|---|---|
| 1. 힐앤토 30초 영상 보기 | 19초부터 브레이크를 유지하는 발 앞쪽과 돌아가는 뒤꿈치를 봅니다. |
| 6. 자막 교정 실습 | 2초 위치에서 V6의 두 번째 자막 ‘오른발로 엑셀까지 조작해서’를 ‘오른발로 액셀까지 조작해서’로 고칩니다. 저장하고 다시 열어 봅니다. |
| 2. FilmCraft에서 힐앤토 편집하기 | 교정본의 21.25초에서 V3 기어 레버와 V4 계기판을 각각 숨겨 보고, A2 효과음만 음소거해 봅니다. |
| 4. 브라우저에서 오른발 동작 돌려보기 | 마우스로 시점을 바꿉니다. 재생 막대를 클릭한 뒤 좌우 방향키로 245프레임을 하나씩 볼 수 있습니다. 종료는 콘솔에서 Ctrl+C입니다. |
| 3. 내 영상 기획 시작 | 주제와 시승기·비교·원리 설명 중 하나를 입력해 기획표와 첫 타임라인 구성을 만듭니다. |
| 7. 레브매칭 기어 예제 열기 | 별도의 [기어 예제](examples/rev-match/plan.md)에서 JSON 컷 목록으로 편집본을 만드는 과정을 살펴봅니다. |

2·6·7번은 매번 `work` 아래 새 사본을 만듭니다. [교정 실습](examples/heel-toe/exercise.fcproj)과 [편집 완료본](examples/heel-toe/starter.fcproj)을 수동으로 옮긴다면 옆의 `media` 폴더도 함께 복사하세요. 글꼴과 3D 화면 재제작 방법은 [장면별 안내](examples/heel-toe/plan.md)를 참고하세요.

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

`new`는 시승기·비교·원리 설명 중 선택한 형식에 맞춰 기획표와 편집 가능한 제목 시퀀스를 만듭니다. 차량별 대본은 시청자 질문, 촬영 메모, 출처를 바탕으로 작성합니다. 편집 예시는 [힐앤토 30초 대본과 장면 구성](examples/heel-toe/plan.md)에 있습니다. [제작 안내](docs/production.md)에 실제 촬영본 컷의 인·아웃, 분수 프레임률, 엔진음 분리, 그래픽 교체 방법을 정리했습니다.

## Blender와 Three.js에서 같은 부품 보기

`npm run viewer`로 힐앤토의 오른발 동작을 확인합니다. [Controls.blend](examples/heel-toe/blender/Controls.blend)에서 같은 장면을 직접 고칠 수 있습니다. 다음 명령은 기어 모형을 처음부터 만드는 별도 예제입니다.

```powershell
blender -b --factory-startup --python-exit-code 1 --python tools/gear_scene.py -- work/gear-shot
npm run viewer -- work/gear-shot/gears.glb
```

출력된 로컬 주소를 브라우저에서 엽니다. 드래그로 시점을 바꾸고 휠로 확대합니다. 다른 PowerShell에서 아래 명령을 실행하면 코드에 지정된 시점의 4K 스틸을 따로 저장합니다. 기어 예제의 0–5.5초에는 Blender 스틸, 5.5–11초에는 Three.js 스틸이 들어 있습니다. 모형의 치수와 곡선은 설명용입니다.

```powershell
npm run capture -- work/gear-shot/gears.glb work/gear-shot/web-view.png
```

## 한국어 자막 생성과 교정

힐앤토의 [전사·교정 파일](examples/heel-toe/captions)로 교정을 재현할 수 있습니다. 기존 대사의 단어 시각을 편집 순서에 맞춰 배치한 17개 블록 중 8개가 바뀝니다.

```powershell
.\.venv\Scripts\python.exe tools/captions.py review examples/heel-toe/captions/before.json examples/heel-toe/captions/edits.json work/heel-review
```

 새 ASR 결과는 모델·설정에 따라 달라집니다. 기본 GPU는 CUDA float16입니다. CUDA 12용 cuBLAS와 호환 cuDNN을 준비하고, DLL을 별도 관리하면 `STUDIO_CUDA_BIN`에 해당 폴더를 지정하세요. CPU에서 실행하려면 `--model small --device cpu`를 선택합니다.

```powershell
.\.venv\Scripts\python.exe tools/captions.py transcribe examples/heel-toe/preview.mp4 work/asr --model large-v3 --device cuda --download
```

`--download`는 최초 모델 다운로드를 허용합니다. Hugging Face의 기본 캐시 또는 `HF_HOME` 위치를 사용합니다. 이미 받은 CTranslate2 모델은 `--model "D:/models/large-v3"`처럼 지정하고 `--download`를 생략하세요. 전사 실패 시 출력 폴더를 완성본으로 남기지 않습니다.

생성된 `work/asr/raw.srt`를 영상과 대조합니다. `edits.json`에 **이번 전사의 실제 자막 번호**와 교정할 문장을 넣으세요. 예를 들어 2번이 해당 대사라면 `{"2":"오른발로 액셀까지 조작해서"}`입니다. 원문과 시각을 기록한 뒤 아래 명령으로 별도 파일을 만듭니다.

```powershell
.\.venv\Scripts\python.exe tools/captions.py review work/asr/raw.json work/asr/edits.json work/review
```

힐앤토 실습은 FilmCraft의 V6 텍스트를 직접 수정합니다. `review`는 SRT와 JSON을 쓰고 기존 프로젝트는 유지합니다. 새 기획이나 기어 예제에서는 작업 사본의 `episode.json`에서 `captions` 경로를 교정 SRT로 바꾸고 `assemble`을 새 출력 이름으로 실행합니다. 편집 타임라인이 달라졌으면 최종 컷으로 자막 시각도 다시 맞춥니다.

## Orca·Codex에서 자연어로 사용하기

이 저장소 폴더를 프로젝트로 엽니다. 두 스킬이 `.agents/skills`에 포함되어 있습니다. 설치된 편집기를 CLI로 제어하기 때문에 기본 제작에 MCP 서버 등록은 필요하지 않습니다.

> $automotive-studio 힐앤토 예제를 복제하고 페달에 집중하는 편집본을 만들어줘. 31번 장면의 기어 레버를 숨기고 A2 효과음을 꺼줘. 원래 해설과 자막은 유지해줘.

> $open-subtitle-studio 최종 편집본을 한국어로 받아써줘. 레브매칭과 다운시프트를 확인하고 교정 전후 SRT와 같은 시각의 JSON을 남겨줘.

[검증 범위](docs/verification.md) · [외부 구성 요소와 예제 이용 범위](NOTICE.md) · [코드 라이선스](LICENSE)
