
# CodeMate: Python 초급 학습자를 위한 AI 코드 설명 튜터

## 1. 프로젝트 개요

**CodeMate**는 Python 초급 학습자가 작성한 코드를 AI가 분석하고 이해하기 쉽게 설명해 주는 코드 학습 도우미입니다.

기존 사전학습 언어 모델인 `Qwen2.5-Coder-0.5B-Instruct`를 활용하며, 초급 학습자에게 적합한 한국어 설명을 생성하도록 프롬프트를 설계했습니다.

FastAPI를 이용해 모델을 API 형태로 제공하며, 사용자는 Python 코드를 입력하고 AI의 설명을 받을 수 있습니다.

### 주요 기능

- Python 코드 입력 및 분석
- 코드의 전체적인 목적 설명
- 자료구조와 알고리즘 설명
- 객체와 함수의 역할 설명
- 초급자가 주의해야 할 사항 안내

## 2. 사용 모델 및 기술 스택

### AI 모델

- Model: `Qwen/Qwen2.5-Coder-0.5B-Instruct`
- Provider: Hugging Face
- Task: Code Explanation
- Prompt: 한국어 기반 초급 Python 학습자 맞춤형 프롬프트

### 개발 환경

- Language: Python
- API Framework: FastAPI
- Model Framework: PyTorch
- Model Library: Transformers
- API Server: Uvicorn

## 3. 프로젝트 구조

```text
CodeMate/
├── README.md
├── requirements.txt
├── main.py
└── model.py
    
```

| 파일 | 역할 |
|---|---|
| `main.py` | FastAPI 서버 및 API 엔드포인트 관리 |
| `model.py` | 사전학습 모델 로드 및 코드 설명 생성 |
| `requirements.txt` | 프로젝트 실행에 필요한 패키지 관리 |

## 4. 설치 방법

### 1) 가상환경 생성

```bash
python -m venv .venv
```

### 2) 가상환경 활성화

Windows:

```Windows
.venv\Scripts\activate
```

### 3) 패키지 설치

```bash
pip install -r requirements.txt
```

## 5. 실행 방법

프로젝트 루트 디렉터리에서 다음 명령어를 실행합니다.

```bash
python -m uvicorn main:app --reload
```

서버가 정상적으로 실행되면 다음 주소로 접속할 수 있습니다.

- API 주소: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs

최초 실행 시 Hugging Face에서 모델 파일을 다운로드하고 메모리에 로드하는 과정이 필요합니다.

## 6. API 사용 방법

### POST `/explain`

사용자가 입력한 Python 코드를 AI 모델에 전달하고 설명을 반환합니다.

**Request**

```json
{
  "code": "for i in range(5):\n    print(i)"
}
```

**Response 형식**

```json
{
  "input_code": "입력한 Python 코드",
  "explanation": "AI가 생성한 코드 설명"
}
```

실제 응답 내용은 입력 코드에 따라 달라집니다.

### 설명 생성 기준

AI는 다음 네 가지 항목을 중심으로 코드를 설명하도록 설계했습니다.

1. 코드의 전체적인 목적
2. 자료구조와 알고리즘 설명
3. 객체와 함수의 역할 설명
4. 초급자가 주의할 점

어려운 용어는 쉬운 예시와 비유를 사용하도록 프롬프트를 구성했습니다.

## 7. 참고 자료

- Hugging Face Model: https://huggingface.co/Qwen/Qwen2.5-Coder-0.5B-Instruct
- Transformers: https://huggingface.co/docs/transformers
- FastAPI: https://fastapi.tiangolo.com/
- Uvicorn: https://www.uvicorn.org/
- PyTorch: https://pytorch.org/

## 8. 향후 개선 방향

- 코드 오류 원인 분석 기능 추가
- 단계별 힌트 제공 기능
- Python 연습문제 자동 생성
- 학습자 수준에 따른 설명 난이도 조절
