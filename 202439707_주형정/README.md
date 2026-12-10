# QuickEDA — CSV 자동 탐색적 데이터 분석 리포트

> 202439707 주형정 · 오픈소스SW 텀프로젝트 (Group 65) · 팀 저장소: [gkgkggg/Open_Source_SW_term_project](https://github.com/gkgkggg/Open_Source_SW_term_project)

CSV 파일 하나를 넣으면 **탐색적 데이터 분석(EDA) 결과를 HTML 리포트 한 장**으로 만들어 주는 명령행 도구입니다.
데이터 분석을 시작할 때 매번 반복하는 `shape`, `info()`, `describe()`, 결측치 확인, 분포·상관관계 시각화를 명령어 한 줄로 끝낼 수 있습니다.

![리포트 미리보기](docs/report_preview.png)

## 주요 기능

| 구분 | 내용 |
|---|---|
| 데이터 개요 | 행·열 수, 중복 행, 메모리 사용량, 컬럼별 dtype·분류(numeric/categorical 등)·고유값 수 |
| 결측치 | 컬럼별 결측 개수·비율, 전체 결측 비율, 결측 비율 막대그래프 (20% 이상은 빨간색 강조) |
| 기술통계 | 평균, 표준편차, 최소, Q1, 중앙값, Q3, 최대, 왜도, **IQR 기준 이상치 개수** |
| 범주형 요약 | 고유값 수, 상위 5개 값과 빈도 |
| 분포 시각화 | 숫자형은 히스토그램, 범주형은 상위 값 막대그래프 (고유값 50개 초과 컬럼은 ID로 보고 제외) |
| 상관관계 | 피어슨 상관 히트맵, 기준값(기본 0.5) 이상인 변수 쌍 목록 |
| 편의 기능 | UTF-8 / UTF-8-BOM / CP949 자동 인식(엑셀에서 저장한 한글 CSV 지원), 구분자 지정, 한글 폰트 자동 설정 |

리포트는 그래프가 base64로 포함된 **단일 HTML 파일**이라 파일 하나만 공유하면 어디서든 열 수 있습니다.

## 설치

Python 3.11 이상을 권장합니다. (pandas 3.x 요구사항)

```bash
cd 202439707_주형정
python -m venv .venv
# Windows: .venv\Scripts\activate   /   macOS·Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## 실행 방법

```bash
# 기본 실행 → samples/students_report.html 생성
python cli.py samples/students.csv

# 옵션 사용
python cli.py data.csv -o out/report.html --title "내 데이터 분석" --corr 0.6
python cli.py data.tsv --sep "\t"
```

| 옵션 | 설명 | 기본값 |
|---|---|---|
| `csv` | 분석할 CSV 파일 경로 | (필수) |
| `-o, --output` | 리포트 저장 경로 | `<파일명>_report.html` |
| `-t, --title` | 리포트 제목 | `<파일명> EDA 리포트` |
| `-s, --sep` | 구분자 | `,` |
| `--corr` | 강한 상관관계로 표시할 \|r\| 기준 (0~1) | `0.5` |

실행 결과 예시:

```
[QuickEDA] students.csv: 200행 x 8열, 결측 2.44%
[QuickEDA] 리포트 저장 완료 -> samples/students_report.html
```

### 파이썬 코드에서 사용

```python
from quickeda.loader import load_csv
from quickeda.report import analyze, save_report

df = load_csv("samples/students.csv")
result = analyze(df)                 # 분석 결과 dict
print(result["strong_pairs"])        # [{'a': 'study_hours', 'b': 'math', 'r': 0.628}]
save_report(df, "report.html")
```

## 샘플 데이터

`samples/students.csv`는 `scripts/make_sample.py`로 만든 **가상 학생 성적 데이터**(200명, 난수 생성)입니다. 실제 개인정보는 들어 있지 않습니다.
공부 시간과 수학 점수 사이에 상관관계가 생기도록 만들었고, 일부 컬럼에는 결측치를 일부러 넣었습니다.
`samples/students_report.html`은 이 데이터로 생성한 리포트 결과물입니다.

```bash
python scripts/make_sample.py   # 샘플 데이터 다시 생성
```

## 테스트

```bash
python -m pytest -q
```

CSV 로드(CP949 포함), 개요, 결측치, 기술통계·이상치, 범주형 요약, 상관관계, HTML 렌더링, CLI 종료 코드를 검사하는 테스트 10개가 있습니다.

## 프로젝트 구조

```
202439707_주형정/
├── cli.py                    # 명령행 진입점
├── quickeda/
│   ├── loader.py             # CSV 로드(인코딩 자동 인식), 데이터 개요
│   ├── missing.py            # 결측치 분석
│   ├── stats.py              # 기술통계, 이상치, 범주형 요약, 상관관계
│   ├── plots.py              # matplotlib 그래프 → base64 PNG
│   ├── report.py             # 분석 결과 취합, HTML 렌더링
│   └── templates/report.html.j2
├── samples/                  # 샘플 CSV와 생성된 리포트
├── scripts/make_sample.py    # 샘플 데이터 생성 스크립트
├── tests/test_quickeda.py
├── docs/report_preview.png
├── requirements.txt
└── LICENSE
```

## 사용한 패키지

| 패키지 | 버전 | 용도 | 라이선스 |
|---|---|---|---|
| [pandas](https://pandas.pydata.org/) | 3.0.5 | CSV 로드, 통계 계산 | BSD-3-Clause |
| [matplotlib](https://matplotlib.org/) | 3.11.2 | 히스토그램, 막대그래프, 히트맵 | Matplotlib License (PSF 기반) |
| [Jinja2](https://jinja.palletsprojects.com/) | 3.1.6 | HTML 리포트 템플릿 | BSD-3-Clause |
| [pytest](https://docs.pytest.org/) | 9.1.1 | 테스트 | MIT |
| numpy (pandas 의존성) | 2.5.3 | 샘플 데이터 난수 생성 | BSD-3-Clause |

개발·테스트 환경: Python 3.13, Linux. `pip install -r requirements.txt`로 위 버전이 그대로 설치됩니다.

## 참고 자료

- pandas 공식 문서 — [`read_csv`](https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html), [`DataFrame.describe`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.describe.html), [`DataFrame.corr`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.corr.html)
- matplotlib 공식 문서 — [Annotated heatmap](https://matplotlib.org/stable/gallery/images_contours_and_fields/image_annotated_heatmap.html)
- Jinja2 공식 문서 — [Template Designer Documentation](https://jinja.palletsprojects.com/en/stable/templates/)
- Python 공식 문서 — [`argparse`](https://docs.python.org/3/library/argparse.html)
- 이상치 판정: Tukey의 IQR 규칙 (Q1 − 1.5×IQR, Q3 + 1.5×IQR)
- 아이디어 참고: [ydata-profiling](https://github.com/ydataai/ydata-profiling) (같은 목적의 오픈소스 프로젝트. 코드는 사용하지 않고 기능 구성만 참고)

## 라이선스

MIT License — [LICENSE](LICENSE) 참고
