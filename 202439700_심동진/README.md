# SafeFrame-CV: 이미지 속 개인정보(얼굴·차량 번호판·화면) 자동 비식별화 CLI

## 1. 프로젝트 개요
블로그·SNS 업로드나 데이터셋 구축 시 사진 속 타인의 얼굴, 차량 번호판 구역, 스마트폰·노트북 화면 등 민감 영역을 자동으로 탐지해 비식별화(모자이크 또는 가우시안 블러)하는 오픈소스 CLI 도구입니다.

- **1단계 — Semantic Object Detection (`Hugging Face Transformers`):** `hustvl/yolos-tiny` 사전학습 모델로 이미지 내 사람(`person`), 차량(`car`, `truck`, `bus`, `motorcycle`), 전자기기(`cell phone`, `laptop`) 영역을 1차 탐지합니다.
- **2단계 — CV Refinement & Anonymization (`OpenCV`):** OpenCV `HOGDescriptor`로 어두운 배경이나 겹침으로 누락된 보행자를 2차 보완 검출한 뒤, `Haar Cascade` 얼굴 검출 및 객체별 비율 보정 로직으로 얼굴·차량 번호판 구역을 특정하여 모자이크(`mosaic`) 또는 가우시안 블러(`blur`) 처리를 수행합니다.
- **3단계 — Visual Verification (`OpenCV`):** 원본 이미지, 탐지 바운딩 박스 오버레이, 최종 비식별화 결과를 한눈에 비교할 수 있는 3단 비교 이미지(`demo_comparison.jpg`)를 자동 생성합니다.

## 2. 실행 데모 (Before / Detection / After)
![SafeFrame-CV Demo](./outputs/demo_comparison.jpg)

## 3. 프로젝트 폴더 구조 (Custom 패키지)
```text
202439700_심동진/
├── README.md                  # 프로젝트 문서 및 실행 데모 안내
├── requirements.txt           # 필수 패키지 및 버전 명세
├── main.py                    # CLI 실행 진입점
├── safeframe/                 # Custom 패키지
│   ├── __init__.py
│   ├── hf_detector.py         # Hugging Face(transformers) 기반 객체 탐지 모듈
│   ├── cv_anonymizer.py       # OpenCV HOG·Haar Cascade 보정 및 모자이크/블러 처리 모듈
│   └── visualizer.py          # 탐지 결과 오버레이 및 3단 비교 배너 생성 모듈
├── samples/                   # 입력 테스트 이미지 디렉토리
│   └── sample.jpg
└── outputs/                   # 비식별화 결과 및 데모 이미지 출력 디렉토리
    └── demo_comparison.jpg
```

## 4. 사용한 패키지 및 버전
Python 3.10 이상 환경에서 아래 패키지를 사용합니다.

| 패키지명 | 권장 버전 | 용도 |
| :--- | :--- | :--- |
| `torch` | `>= 2.1.0` | Hugging Face 모델 추론 백엔드 |
| `transformers` | `>= 4.40.0` | `hustvl/yolos-tiny` 객체 탐지 파이프라인 |
| `opencv-python` | `>= 4.9.0` | HOG 보행자·Haar Cascade 얼굴 검출, 모자이크/블러 및 비교 배너 생성 |
| `Pillow` | `>= 10.2.0` | 이미지 포맷 변환 |
| `numpy` | `>= 1.26.0` | 배열 연산 및 비교 배너 합성 |

### 설치 방법
```bash
pip install -r requirements.txt
```

## 5. 실행 방법
### 기본 실행 (모자이크 모드)
```bash
python main.py --input samples/sample.jpg --output outputs/anonymized.jpg --demo outputs/demo_comparison.jpg
```

### 가우시안 블러 모드 및 옵션 조정 실행
```bash
python main.py --input samples/sample.jpg --mode blur --block-size 16 --threshold 0.50
```

### 주요 CLI 옵션
- `--input`: 입력 이미지 경로 (필수)
- `--output`: 비식별화 결과 이미지 저장 경로 (기본값: `outputs/anonymized.jpg`)
- `--demo`: 3단 비교 데모 이미지 저장 경로 (기본값: `outputs/demo_comparison.jpg`)
- `--mode`: 비식별화 방식 선택 (`mosaic` 또는 `blur`, 기본값: `mosaic`)
- `--block-size`: 모자이크 픽셀 블록 크기 (기본값: `14`)
- `--threshold`: 비인물 객체 탐지 신뢰도 임계값 (기본값: `0.45`)

## 6. 참고 자료
- Hugging Face `hustvl/yolos-tiny` Model Card: https://huggingface.co/hustvl/yolos-tiny
- Hugging Face Transformers Object Detection Documentation: https://huggingface.co/docs/transformers/tasks/object_detection
- OpenCV Cascade Classifier Documentation: https://docs.opencv.org/4.x/db/d28/tutorial_cascade_classifier.html
- OpenCV `HOGDescriptor` Pedestrian Detection Documentation: https://docs.opencv.org/4.x/d5/d33/structcv_1_1HOGDescriptor.html
- Sample Test Image Source: Unsplash Free License Photography (https://unsplash.com)