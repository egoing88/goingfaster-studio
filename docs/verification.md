# Windows 공개 후보 검증 기록

시승기 영상 대신 직접 작성한 대본과 합성음, 직접 만든 개념 기어 모형으로 시험했습니다. 사용 환경은 Windows x64, Node 24.19.0, Blender 5.2.5 LTS, FilmCraft 0.21.1, FFmpeg 8.1.2, Three.js 0.180.0, Faster-Whisper 1.2.1입니다.

- Blender 백그라운드에서 기어 두 개, 카메라, 조명으로 편집 소스를 생성하고 GLB와 투명 3840×2160 PNG를 출력했습니다. 설치된 Chrome에서 Three.js GLTFLoader로 동일 GLB를 로드해 두 번째 4K PNG를 캡처했습니다.
- FilmCraft 프로젝트를 생성하고 재개방한 뒤 트랙마다 클립 수와 프레임 범위를 원래 컷 목록과 대조했습니다. 실제 FilmCraft 내보내기로 만든 preview.mp4의 영상 스트림은 H.264, 3840×2160, 60/1fps, 1,800프레임, 30초입니다. 오디오는 AAC입니다.
- 예제 대본과 GPU 전사에서 ‘레브 매칭 → 레브매칭’, ‘그래프에 → 그래프의’ 교정 이력을 보관했습니다. before.srt와 corrected.srt는 단어 시각으로 재분할한 11개 블록이며 모든 표시 경계가 같습니다. raw.srt는 최초 전사의 문장 단위 출력입니다. 예제 레이아웃은 최종 편집자의 선택이므로 새 자동 분할 결과와 자막 번호가 달라질 수 있습니다.
- 새 Python 3.11 가상환경에서 GPU 가속에 필요한 cuBLAS DLL이 기본 경로에서 발견되지 않는 문제를 재현했습니다. STUDIO_CUDA_BIN으로 설치된 CUDA 12 DLL 폴더를 지정한 뒤 테스트 영상의 한국어 전사가 완료됐습니다.
- 도구와 GPU 드라이버가 이미 설치된 한 대의 Windows PC에서 시험했습니다. 빈 Windows VM의 winget 설치, ARM64, 다른 OS, 모든 GPU 조합은 검증 범위 밖입니다.
- ZIP을 다른 한글·공백 경로에 풀고 새 기획표와 편집본 생성, 미디어 재연결 없는 프레임 렌더, Three.js 캡처를 확인했습니다. 별도 FilmCraft 데스크톱 세션에서 6번 자막 수정, Blender 트랙 숨김, 내레이션 음소거를 저장한 뒤 다시 열어 세 변경이 유지되는지 검사했습니다.
- 프로젝트 전용 FilmCraft x64 휴대용 설치 경로도 시험했습니다. 공식 ZIP을 내려받아 기록된 해시를 검증하고 압축을 푼 다음 CLI 0.21.1이 실행됐습니다.

## 재현

1. ZIP을 새 폴더에 풉니다. 기존 저장소의 node_modules나 절대 경로를 복사할 필요가 없습니다.
2. README의 setup 및 demo를 실행합니다. 브라우저 없이도 starter.fcproj와 preview.mp4를 열 수 있습니다.
3. tools/captions.py review에 examples/rev-match/captions/before.json과 edits.json, 새 출력 폴더를 전달합니다. 결과 SRT의 6·7번 문장과 시각을 기대 파일 corrected.srt와 비교합니다.
4. FilmCraft에서 사본을 열어 한 줄을 수정하고 다른 트랙을 숨긴 뒤 저장·재개방합니다. 오류 신고에는 단계와 도구 버전을 적습니다.

