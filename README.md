# T1-5 Multi-track Video-to-Audio Description Agent


핵심 목표는 “영상에서 바로 고품질 오디오를 생성한다”가 아니라, 경진대회에서 안정적으로 보여줄 수 있는 **멀티트랙 오디오 디스크립션 생성·검증·제출 패키지**를 만드는 것입니다.


## 주요 기능

- 영상 장면 JSON 입력 파싱
- 시각 이벤트 기반 SFX 프롬프트 생성
- 장면 유형 기반 ambience 생성
- 영상 스타일 기반 music bed 생성
- 텍스트 오버레이 기반 speech/narration 생성
- 움직임 객체 기반 foley 생성
- speech/SFX 우선순위에 따른 ducking 규칙 적용
- 멀티트랙 타임라인 JSON 제출 파일 생성
- SRT 형태의 사람이 읽는 타임라인 생성
- 자동 평가 리포트 생성
- 단위 테스트 포함

## 프로젝트 구조

```text
t1_5_multitrack_v2a_agent/
├── data/
│   └── sample_video.json              # 샘플 입력
├── outputs/                           # 실행 결과 저장
├── scripts/
│   └── run_demo.sh                    # 데모 실행 스크립트
├── src/v2a_multitrack/
│   ├── cli.py                         # CLI 진입점
│   ├── evaluator.py                   # 평가 지표 계산
│   ├── io.py                          # JSON/SRT 입출력
│   ├── pipeline.py                    # 전체 파이프라인
│   ├── planner.py                     # 멀티트랙 cue 생성
│   ├── resolver.py                    # 충돌 방지/ducking
│   └── schemas.py                     # 데이터 구조
├── tests/
│   └── test_pipeline.py               # 단위 테스트
├── pyproject.toml
└── README.md
```

## 실행 방법

```bash
cd t1_5_multitrack_v2a_agent
PYTHONPATH=src python -m v2a_multitrack.cli \
  --input data/sample_video.json \
  --outdir outputs \
  --prefix demo_uiq_001
```

또는:

```bash
./scripts/run_demo.sh
```

## 테스트 방법

```bash
cd t1_5_multitrack_v2a_agent
PYTHONPATH=src python -m unittest discover -s tests -p 'test_*.py'
```

## 출력 파일

- `outputs/demo_uiq_001_submission.json`
  - 경진대회 제출용 멀티트랙 cue + 평가 리포트
- `outputs/demo_uiq_001_timeline.srt`
  - 사람이 검토하기 쉬운 타임라인

## 입력 JSON 예시

```json
{
  "video_id": "demo_uiq_001",
  "title": "Rainy office sprint demo",
  "duration": 18.0,
  "language": "ko-KR",
  "style": "documentary",
  "segments": [
    {
      "start": 0.0,
      "end": 5.0,
      "scene_type": "street",
      "camera_motion": "tracking",
      "objects": ["person", "vehicle"],
      "visual_events": ["rain", "footsteps", "car_pass"],
      "text_overlay": "비 오는 아침, 출근길"
    }
  ]
}
```

## 본 프로젝트의 차별점

이 프로젝트는 단순히 “영상 설명문을 생성한다”가 아닙니다. 영상의 시각 정보를 트랙별 오디오 의도(intent)로 분해하고, 각 트랙의 우선순위와 시간 충돌을 조정한 뒤, 자동 평가 점수를 산출하는 **Multi-track V2A Planning Agent**입니다.

발표에서는 다음 흐름으로 설명하면 좋습니다.

1. 기존 Video-to-Audio는 하나의 통합 프롬프트에 의존해 효과음, 배경음, 음악, 음성의 충돌을 제어하기 어렵다.
2. 본 시스템은 영상을 장면 단위로 나누고 speech/SFX/ambience/music/foley 트랙으로 분리한다.
3. speech와 중요한 SFX에는 높은 우선순위를 주고, music/ambience는 자동으로 ducking하여 혼선을 줄인다.
4. 결과를 JSON/SRT로 내보내므로 실제 생성 모델 또는 심사 서버에 쉽게 연결할 수 있다.
5. 자동 평가 리포트를 통해 coverage, diversity, conflict를 정량화하므로 연구형 과제와 구현형 데모를 동시에 만족한다.

## 고도화 아이디어(개선사항)

- 실제 비디오 입력: PySceneDetect, OpenCV로 장면 분할
- 객체/행동 인식: YOLO, Grounding DINO, VideoMAE, InternVideo
- 텍스트 인식: OCR로 text_overlay 자동 추출
- 오디오 생성: AudioLDM, Tango, MusicGen, Bark/TTS 연동
- 평가 고도화: CLAP score, AudioCaps similarity, human preference ranking
- UI: Streamlit으로 업로드 → 타임라인 → 평가 리포트 시각화
