# PhotoSketch — 사진을 그림으로

**Group 65 · 202439690 심영진 · GitHub ID: gkgkggg · 팀원별 개별 개발 프로젝트**

OpenCV를 활용해 사진을 **연필 스케치, 펜화, 카툰**으로 바꾸는 로컬 프로그램입니다.
브라우저에서 사진과 설정을 선택하고 원본·결과를 비교한 다음 PNG를 저장합니다.
외부 AI API나 모델 다운로드 없이 실행되며 CLI도 같은 변환 모듈을 사용합니다.

![PhotoSketch 실행 화면](docs/app_desktop.jpg)

## 주요 기능

- JPG, PNG, WebP, BMP 이미지 읽기와 한글 파일 경로 지원
- 3가지 변환 스타일과 선 강도·질감 조절
- 비교 막대로 원본과 변환 결과를 같은 위치에서 확인
- 결과만 PNG로 저장, 원본 파일 보존
- 샘플 사진과 CLI 제공
- 잘못된 파일·설정·용량 초과 오류 안내
- 최대 20MB, 디코딩 이미지 최대 2,400만 픽셀, 긴 변 2200px로 축소 후 처리

## 설치와 실행

개발 및 검증 환경: **Windows, Python 3.12**.
저장소를 내려받고 PowerShell에서 다음을 실행합니다.

```powershell
cd sw-term-project\202439690_심영진
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

브라우저에서 **http://127.0.0.1:5065** 를 엽니다.
처음에는 포함된 오리 사진을 연필 스케치로 변환합니다.
사진 선택 → 스타일 및 강도 선택 → **그림으로 변환** → 비교 → **PNG 저장** 순서입니다.
설정을 바꾼 뒤에는 변환 버튼을 다시 눌러야 적용됩니다.
저장 버튼은 현재 표시된 결과를 저장합니다. 서버 종료는 실행한 터미널에서 `Ctrl+C`입니다.

포트가 사용 중이면 `python app.py --port 5066`처럼 지정합니다.
가상환경을 활성화하지 않아도 위의 전체 실행 경로로 사용할 수 있습니다.
Flask 개발 서버를 로컬 사용 목적으로 실행하며 인터넷 공개 배포용 서버는 제공하지 않습니다.
Python이 설치되지 않았다면 [Python 공식 웹사이트](https://www.python.org/downloads/)에서 설치하세요.

### CLI 실행

아래 명령은 현재 폴더가 `202439690_심영진`이고 `.venv`를 위 설명대로 만든 경우입니다.

```powershell
.\.venv\Scripts\python.exe cli.py samples\ducks.jpg --style pencil --strength 65 --texture 45 -o exports\ducks_pencil.png
.\.venv\Scripts\python.exe cli.py samples\ducks.jpg --style ink -o exports\ducks_ink.png
.\.venv\Scripts\python.exe cli.py samples\ducks.jpg --style cartoon -o exports\ducks_cartoon.png
```

기존 결과 파일 덮어쓰기는 `--overwrite`를 명시해야 합니다.
원본과 같은 경로에 저장할 수 없고 출력 형식은 PNG입니다.

## 패키지와 버전

| 패키지 | 검증 버전 | 용도 |
|---|---|---|
| Flask | 3.1.3 | 로컬 웹 화면과 이미지 처리 API |
| opencv-python-headless | 4.14.0.94 | 이미지 디코딩, 필터, 윤곽선, PNG 인코딩 |
| NumPy | 2.5.5 | 픽셀 배열 및 명암·색상 연산 |

`requirements.txt`의 버전을 설치하면 됩니다. `headless` 버전은 OpenCV 별도 창 없이
브라우저로 결과를 보여주는 구성에 사용했습니다. `cv2`를 별도 패키지명으로 설치하지 않습니다.

## 변환 원리와 직접 구현한 부분

`photosketch/core.py`를 공통 모듈로 만들고 웹과 CLI에서 함께 호출합니다.

| 스타일 | 처리 흐름 | 조절 값의 역할 |
|---|---|---|
| 연필 | 회색조 → bilateral 잡음 완화 → 반전 → Gaussian blur → 색상 나눗셈 → 감마 보정 | 질감은 blur 커널, 선 강도는 연필 선의 진하기 |
| 펜화 | 회색조 → median blur → adaptive threshold | 질감은 주변 영역 크기, 선 강도는 이진화 보정 상수 |
| 카툰 | bilateral filter → HSV 명암·채도 보정 → 색상 단계 반올림 → 윤곽선 명암 결합 | 질감은 평활화·색상 단계, 선 강도는 윤곽선의 수와 진하기 |

연필 스케치는 미세 잡음을 완화한 뒤 감마 보정으로 흐린 선을 더 또렷하게 만듭니다.
카툰은 어두운 영역을 조금 밝히고 채도를 소폭 높입니다. 색상 단계를 반올림해
전체가 어두워지는 편향을 줄였으며, 외곽선을 완전한 검정으로 덮는 대신 원래 색을
어둡게 표시해 그림자와 세부 색상이 덜 뭉개지도록 했습니다.

라이브러리의 기본 연산을 조합해 변환 파이프라인을 구성했습니다.
설정 검증, Unicode 경로 입출력, 공통 모듈, CLI, 로컬 API, 비교 화면과 저장 흐름을 작성했습니다.
신경망을 학습하거나 생성형 AI로 그림을 만드는 방식은 아닙니다.

## 실행 결과 예시

사용자가 제공한 **오리·하늘 풍경·기차역 사진**으로 실행한 예시입니다.
각 표의 첫 번째 열은 원본이며, 뒤의 세 열은 같은 원본에서 변환한 결과입니다.
모든 결과는 **선 강도 50, 질감 50**을 사용했습니다. 이미지를 누르면 크게 볼 수 있습니다.
추가한 하늘 풍경·기차역 원본은 전달받은 JPG 파일을 재압축하지 않고 그대로 보관했습니다.

### 하천의 오리

| 원본 | 연필 스케치 | 펜화 | 카툰 |
|---|---|---|---|
| ![오리 원본](samples/ducks.jpg) | ![오리 연필 스케치](docs/demo_pencil.png) | ![오리 펜화](docs/demo_ink.png) | ![오리 카툰](docs/demo_cartoon.png) |

### 하늘과 풀밭 풍경

| 원본 | 연필 스케치 | 펜화 | 카툰 |
|---|---|---|---|
| ![하늘 풍경 원본](samples/landscape.jpg) | ![하늘 풍경 연필 스케치](docs/examples/landscape_pencil.png) | ![하늘 풍경 펜화](docs/examples/landscape_ink.png) | ![하늘 풍경 카툰](docs/examples/landscape_cartoon.png) |

### 기차역의 기관차

| 원본 | 연필 스케치 | 펜화 | 카툰 |
|---|---|---|---|
| ![기차역 원본](samples/train.jpg) | ![기차역 연필 스케치](docs/examples/train_pencil.png) | ![기차역 펜화](docs/examples/train_ink.png) | ![기차역 카툰](docs/examples/train_cartoon.png) |

사진은 과제 데모용으로 포함하며, 소스 코드의 MIT 라이선스 적용 대상에서는 제외합니다.

사진에 따라 배경 무늬가 강하게 남거나 세부 윤곽선이 사라질 수 있습니다.
두 슬라이더를 조절해서 결과를 비교하세요. 큰 사진은 처리 크기를 줄이므로
저장된 PNG는 원본과 해상도가 다를 수 있으며 화면에 실제 처리 해상도를 표시합니다.
PNG 투명도는 유지하지 않고 일반 컬러 이미지로 변환합니다.

## 구조

```text
202439690_심영진/
├── app.py                  # 로컬 Flask 서버
├── cli.py                  # 명령줄 변환
├── photosketch/core.py      # 공통 변환 알고리즘
├── templates/index.html    # 한국어 웹 화면
├── static/                 # 스타일, 비교·저장 동작
├── samples/                # 오리·풍경·기차역 원본
├── docs/                   # 실행 화면과 변환 예시 이미지
├── tests/                  # 변환 및 API 검증
└── requirements.txt
```

## 검증

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

변환별 크기·자료형·원본 보존, 설정 변화, PNG 왕복 인코딩, 한글 경로, 큰 이미지 축소,
세 스타일 API와 잘못된 업로드·설정 처리를 확인합니다.
연필 강도를 높였을 때 선이 진해지는지, 카툰의 균일한 어두운 영역이 잡음 없이 밝아지는지,
카툰 강도를 높이면 선이 진해지는지도 포함해 총 11개 테스트를 실행합니다.

## 참고 자료와 출처

직접 참고한 문서입니다. 완성된 타인의 프로젝트 코드를 복사한 프로젝트는 아닙니다.

- [OpenCV: Smoothing Images](https://docs.opencv.org/4.x/d4/d13/tutorial_py_filtering.html) — Gaussian, median, bilateral filter
- [OpenCV: Image Thresholding](https://docs.opencv.org/4.x/d7/d4d/tutorial_py_thresholding.html) — adaptive threshold
- [Flask: Uploading Files](https://flask.palletsprojects.com/en/stable/patterns/fileuploads/) — 업로드와 크기 제한
- [NumPy 공식 문서](https://numpy.org/doc/) — 배열 연산
- 코드 작성 및 검증 보조: OpenAI Codex. 제출자는 코드의 동작을 이해하고 수업의 AI 사용 지침을 확인해야 합니다.

## 라이선스

새로 작성한 프로그램 소스는 [MIT License](LICENSE)로 제공합니다.
샘플 사진과 해당 사진의 변환 결과는 MIT 소스 라이선스의 대상에 포함하지 않습니다.
OpenCV, NumPy, Flask는 각각의 원래 라이선스를 따릅니다.
