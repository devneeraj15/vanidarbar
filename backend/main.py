"""VaaniDarbar backend. Run from backend/: uvicorn main:app --reload"""
import os
from pathlib import Path
from typing import Literal, Optional

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, File, Form, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

import pipeline
from limits import limit
from personas import PERSONAS
from pipeline import PipelineError

load_dotenv(Path(__file__).parent / ".env")

MAX_AUDIO_BYTES = 4 * 1024 * 1024  # 29 seconds is well under this; Vercel accepts 4.5 MB
Language = Literal["urdu", "hindi", "marathi"]
Engine = Literal["edge", "sarvam"]

app = FastAPI(title="VaaniDarbar")


@app.exception_handler(PipelineError)
async def pipeline_error(_: Request, error: PipelineError):
    return JSONResponse({"error": str(error)}, error.status)


@app.exception_handler(RequestValidationError)
async def validation_error(_: Request, error: RequestValidationError):
    first = error.errors()[0]
    return JSONResponse({"error": f"{first['loc'][-1]}: {first['msg']}"}, 422)


class TextRequest(BaseModel):
    text: str = Field(min_length=1, max_length=1000)
    language: Language
    style: str
    urdu_engine: Engine = "sarvam"


class SpeakRequest(BaseModel):
    """Say an existing piece again, for the voice toggle and for history."""
    native_script: str = Field(min_length=1, max_length=2500)
    urdu_devanagari_nuqta: Optional[str] = Field(None, max_length=2500)
    language: Language
    style: str
    urdu_engine: Engine = "sarvam"


def check_style(language, style):
    if style not in PERSONAS[language]:
        raise PipelineError(f"Unknown {language} style '{style}'. Use one of: {', '.join(PERSONAS[language])}.", 422)


async def voice(piece, language, style, urdu_engine):
    engine = urdu_engine if language == "urdu" else "sarvam"
    devanagari = piece.get("urdu_devanagari_nuqta")
    script = devanagari if language == "urdu" and engine == "sarvam" else piece["native_script"]
    try:
        if not script:
            raise PipelineError("The Sarvam voice could not read this one. Switch to Edge, or transform it again.", 422)
        audio = await pipeline.speak(script, language, style, engine)
    except PipelineError as error:  # still show the writing when only the voice failed
        audio = {"audio_base64": None, "audio_mime": None, "tts_provider": None, "tts_voice": None,
                 "tts_error": str(error)}
    return {"tts_script": script} | audio


async def perform(transcript, language, style, urdu_engine):
    piece = await pipeline.transform(transcript, language, style)
    return {"transcript": transcript, "language": language, "style": style} | piece | await voice(
        piece, language, style, urdu_engine)


@app.get("/health")
async def health():
    key = os.environ.get("SARVAM_API_KEY", "").strip()
    return {"status": "ok", "sarvam_key_configured": bool(key) and key != "your_key_here"}


@app.post("/api/transform-text", dependencies=[Depends(limit)])
async def transform_text(body: TextRequest):
    check_style(body.language, body.style)
    text = body.text.strip()
    if not text:
        raise PipelineError("Say or type something first.", 422)
    return await perform(text, body.language, body.style, body.urdu_engine)


@app.post("/api/transform-audio", dependencies=[Depends(limit)])
async def transform_audio(file: UploadFile = File(), language: Language = Form(), style: str = Form(),
                          urdu_engine: Engine = Form("sarvam")):
    check_style(language, style)
    audio = await file.read(MAX_AUDIO_BYTES + 1)
    if not audio:
        raise PipelineError("The recording is empty. Hold the mic a little longer.", 422)
    if len(audio) > MAX_AUDIO_BYTES:
        raise PipelineError("The recording is too large. Keep it under 30 seconds.", 413)
    # Browsers send "audio/webm;codecs=opus"; pass on only the type itself.
    content_type = (file.content_type or "audio/webm").split(";")[0]
    transcript = await pipeline.transcribe(audio, file.filename or "rant.webm", content_type)
    return await perform(transcript, language, style, urdu_engine)


@app.post("/api/speak", dependencies=[Depends(limit)])
async def speak(body: SpeakRequest):
    check_style(body.language, body.style)
    return await voice(body.model_dump(), body.language, body.style, body.urdu_engine)
