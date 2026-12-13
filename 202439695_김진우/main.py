from fastapi import FastAPI
from pydantic import BaseModel
from contextlib import asynccontextmanager

from model import CodeMateModel


code_model = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global code_model

    code_model = CodeMateModel()

    yield

    code_model = None


app = FastAPI(
    title="CodeMate AI Tutor",
    lifespan=lifespan
)


class CodeRequest(BaseModel):
    code: str


@app.get("/")
def home():
    return {
        "message": "Welcome to CodeMate AI Tutor!"
    }


@app.post("/explain")
def explain_code(request: CodeRequest):

    answer = code_model.explain_code(request.code)

    return {
        "input_code": request.code,
        "explanation": answer
    }
