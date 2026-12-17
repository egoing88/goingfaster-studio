---
name: open-subtitle-studio
description: 최종 컷의 한국어 오디오를 로컬에서 단어 시각과 함께 전사하고 교정 전후 SRT·JSON을 별도로 제공한다.
---

기존 전사가 영상과 일치하면 재사용한다. 새 전사는 tools/captions.py transcribe로 생성한다. 설정된 GPU를 우선하고 CPU는 사용자가 선택했을 때 사용한다. 모델 다운로드가 필요한 경우 모델·위치를 먼저 안내한다. 화자나 트랙이 섞이면 먼저 올바른 오디오 믹스를 확인한다.
교정할 때 원음·앞뒤 문맥·채널 용어를 대조하고 20자 이내로 의미 단위를 보존한다. 숫자·부정 표현·의미가 애매하면 보류 시각과 후보를 사용자에게 보여준다. 자동 전사 raw.json과 raw.srt를 보존한다. edits.json에 번호와 교정할 문구를 쓰고 review를 실행한다. 교정 전후 시각이 같은지 확인하고 최종 컷에 다시 연결한다. 힐앤토 실습에서는 examples/heel-toe/captions/before.json과 edits.json을 함께 쓴다. recheck.srt는 독립 재전사 결과이므로 위의 자막 번호를 그대로 적용하지 않는다. 기어 예제는 examples/rev-match/captions에 있다.
