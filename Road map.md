### 단계별 로드맵

## 1 이미지 AI 탐지
- 우선 개발
- 프로젝트 환경 구축, 파일 업로드, 사전 학습 모델 연동, 탐지 점수 출력
## 2 디지털 포렌식
- 메타데이터, 파일 해시, 주파수 분석, C2PA 검증
## 3 GUI 개발
- 다크 모드 보안 대시보드, 분석 화면, 이력 관리
## 4 동영상 딥 페이크 탐지
- 프레임 추출, 얼굴 합성 탐지, 시간적 특징 분석
## 5 오디오 AI 탐지
- 합성 음성 및 음성 복제 탐지
## 6 텍스트 AI 탐지
- 한국어 및 영어 AI 생성 문서 분석
## 7 자체 AI 모델 개발
- 데이터셋 구축, 모델 학습, 성능 평가 및 최적화
## 8 최종배포
- PDF 보고서, 실행 파일 패키징, 보안 테스트



#### 활용할 오픈 소스

## UniversalFakeDetect
- https://github.com/WisconsinAIVision/UniversalFakeDetect

## Genimage
- https://github.com/GenImage-Dataset/GenImage

## IPAL
- https://github.com/liyih/IAPL

## C2PA Python
- http://github.com/C2PA-python


# 디렉터리 구조

<code>\ deepfake-detective/
├── main.py
├── requirements.txt
├── README.md
├── config/
│   └── settings.yaml
├── core/
│   ├── file_handler.py
│   ├── detection_engine.py
│   └── decision_engine.py
├── detectors/
│   ├── image_detector.py
│   ├── video_detector.py
│   ├── audio_detector.py
│   └── text_detector.py
├── forensics/
│   ├── metadata.py
│   ├── frequency.py
│   ├── noise.py
│   ├── provenance.py
│   └── file_hash.py
├── models/
│   ├── image/
│   ├── video/
│   ├── audio/
│   └── text/
├── gui/
│   ├── main_window.py
│   ├── dashboard.py
│   └── styles.qss
├── reports/
│   └── report_generator.py
├── database/
├── datasets/
├── tests/
├── assets/
└── utils/
    └── logger.py </code>