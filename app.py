from io import BytesIO
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import HTMLResponse
from PIL import Image
from pydantic import BaseModel

from src.rag import ask_ecorag, identify_waste

app = FastAPI(title="EcoRAG")

INDEX_HTML = Path(__file__).resolve().parent / "static" / "index.html"


class AskRequest(BaseModel):
    question: str


@app.get("/", response_class=HTMLResponse)
async def home():
    """Serve the EcoRAG web interface."""
    return INDEX_HTML.read_text(encoding="utf-8")


@app.get("/api/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok"}


@app.post("/api/ask")
async def ask(request: AskRequest):
    """Answer a waste-disposal question using the EcoRAG pipeline."""
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    try:
        answer = ask_ecorag(question)
        return {"answer": answer}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/api/identify")
async def identify(file: UploadFile = File(...)):
    """Identify a waste item from an uploaded image and return disposal guidance."""
    try:
        contents = await file.read()
        image = Image.open(BytesIO(contents))
        identified_item = identify_waste(image)
        disposal_answer = ask_ecorag(
            f"Where should I throw or dispose of {identified_item}?"
        )
        return {
            "item": identified_item,
            "answer": disposal_answer,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
