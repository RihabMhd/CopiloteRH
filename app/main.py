from typing import Annotated
from fastapi import FastAPI, Depends, Request, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, StringConstraints
from starlette.exceptions import HTTPException as StarletteHTTPException
from app.index import open_store, count_chunks
from app.llm import LLM, LLMUnavailable, get_llm
from app.service import answer
import gradio as gr
from app.interface import demo

app = FastAPI(title="Copilote RH")

def error(status, code, message):                
    return JSONResponse(status_code=status, content={"error": {"code": code, "message": message}})

@app.exception_handler(RequestValidationError)
def invalid(request: Request, exc):
    return error(422, "invalid_request", "La question doit contenir entre 3 et 500 caractères.")

@app.exception_handler(LLMUnavailable)
def llm_down(request: Request, exc):
    return error(503, "llm_unavailable", "Le service de génération est indisponible.")

@app.exception_handler(StarletteHTTPException)
def http_error(request: Request, exc):
    return error(exc.status_code, "http_error", str(exc.detail))

class Question(BaseModel):
    question: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=500)]

def get_store():
    if count_chunks() == 0:
        raise HTTPException(503, "Index absent ou vide : lancez python -m app.indexer")
    return open_store()

@app.post("/questions")
def ask(body: Question, store=Depends(get_store), llm: LLM = Depends(get_llm)):
    return answer(body.question, store, llm)

@app.get("/sante")
def health(store=Depends(get_store)):
    return {"morceaux": count_chunks()}

app = gr.mount_gradio_app(app, demo, path="/chat")