# 배포 범위와 출처

저장소의 제작 코드, 문서, 예제 대본, 직접 생성한 기어 모형(.blend·GLB)과 자막에는 루트 MIT 라이선스를 적용합니다. 예제의 GOING FASTER 채널 로고·간판은 채널 제공 자산입니다. 번들 예제를 실행·검토할 때 사용할 수 있으며, 다른 채널의 상표 사용·재라이선스 권리는 부여하지 않습니다. 자기 채널 영상에서는 해당 트랙의 이미지를 자신의 로고·간판으로 교체하세요. 로고가 포함된 예제 렌더·스크린샷에도 같은 범위가 적용됩니다.

내레이션은 예제 대본을 Supertonic 3 한국어 M5로 합성한 결과입니다. 실제 출연자 녹음이나 실차 계측 자료는 포함하지 않습니다. 모델 가중치, 시스템 글꼴, CUDA DLL, 편집기 설치 파일은 ZIP에 포함하지 않습니다.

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

