# 배포 범위와 출처

루트 MIT 라이선스는 제작 코드, 도구 사용 문서, 레브매칭 기어 예제의 직접 작성한 대본·자막과 기어 모형에 적용합니다.

## 고잉패스터 채널 자료

힐앤토 예제에는 고잉패스터 본편의 실제 음성, 대사와 자막, 3D 모형·동작, 그래픽과 편집 구성이 포함됩니다. 이 자료와 두 예제의 로고·간판, 이를 포함한 렌더와 스크린샷은 MIT 적용 대상에서 제외합니다. 키트 내 재생과 로컬 편집 실습에 사용하세요. 음성·영상·모형의 별도 재배포, 채널 브랜딩 사용과 다른 콘텐츠에의 공개 사용은 권리자에게 먼저 문의하세요. 새 영상에는 자신의 녹음, 모형, 로고와 간판을 사용하세요.

힐앤토의 효과음은 Freesound의 [Rae_chuuu 페달](https://freesound.org/people/Rae_chuuu/sounds/797974/)과 [craigsmith 레버](https://freesound.org/people/craigsmith/sounds/675264/) 소리를 편집해 사용했습니다. 두 원음은 [CC0](https://creativecommons.org/publicdomain/zero/1.0/)입니다. 본편의 외부 주행 영상과 엔진음, 배경음악은 포함하지 않습니다.

레브매칭 기어 예제의 해설은 Supertonic 3 한국어 M5로 합성했습니다. 두 예제의 그래픽은 실차 계측 결과를 나타내지 않습니다. 모델 가중치, 시스템 글꼴, CUDA DLL, 편집기 설치 파일은 ZIP에 포함하지 않습니다.

## 도구

| 구성 요소 | 설치·사용 방식 | 출처 |
|---|---|---|
| FilmCraft | 기존 설치본 또는 공식 Windows portable 0.21.1 | [공식 릴리스](https://github.com/storytold/filmcraft/releases/tag/v0.21.1) |
| Blender | 기존 설치본 또는 winget. 예제 생성은 bpy를 Blender 내부에서 실행 | [Blender](https://www.blender.org/download/) |
| Three.js | npm 잠금 파일로 설치, MIT | [Three.js](https://github.com/mrdoob/three.js) |
| playwright-core | 로컬 Chrome·Edge를 사용한 스틸 캡처, Apache-2.0 | [Playwright](https://github.com/microsoft/playwright) |
| FFmpeg / FFprobe | 기존 프로그램 또는 winget 배포 빌드 | [FFmpeg](https://ffmpeg.org/download.html) |
| Faster-Whisper | 전사 선택 시 Python 환경에 설치 | [Faster-Whisper](https://github.com/SYSTRAN/faster-whisper) |
| Supertonic 3 | 합성 음성 예제의 출처, 모델은 Open RAIL-M | [모델 카드와 라이선스](https://huggingface.co/Supertone/supertonic-3) |

프로그램·모델을 별도로 설치하면 각 배포처의 조건이 적용됩니다. 썸네일이나 개인 촬영본, 계정 설정, 인증 정보는 사용자 작업 폴더에서 관리하세요.
