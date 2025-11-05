# Enhanced routes for text, assistant, voice analysis, summarization and fake review detection
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from typing import Optional, Dict, Any
from ..services import assistant as assistant_svc
from ..services import summarizer as summarizer_svc
from ..utils import audio_processor as audio_proc

router = APIRouter()

def simple_text_analysis(text: str) -> Dict[str, Any]:
    # Very small heuristic analysis for demo purposes.
    txt = text.lower()
    sentiment = "neutral"
    if any(w in txt for w in ["love","great","excellent","happy","good"]):
        sentiment = "positive"
    if any(w in txt for w in ["hate","bad","terrible","sad","awful"]):
        sentiment = "negative"
    # simple emotion probs
    emotion_probs = {"happy": 0.1, "sad": 0.1, "neutral": 0.8}
    if sentiment == "positive":
        emotion_probs = {"happy": 0.8, "sad": 0.05, "neutral": 0.15}
    if sentiment == "negative":
        emotion_probs = {"happy": 0.05, "sad": 0.8, "neutral": 0.15}
    fake_score = 0.1 if len(text.split())>5 else 0.0
    summary = summarizer_svc.summarize_text(text) if hasattr(summarizer_svc,'summarize_text') else ""
    return {"text": text, "sentiment": sentiment, "emotion_probs": emotion_probs, "fake_review_score": fake_score, "summary": summary}

@router.post("/analyze/text")
async def analyze_text(payload: Dict[str, str]):
    if not payload or "text" not in payload:
        raise HTTPException(status_code=422, detail="Field 'text' required in JSON body.")
    return simple_text_analysis(payload["text"])

@router.post("/assistant/query")
async def assistant_query(query: Dict[str, str]):
    # Accept {"query": "..."} or {"text": "..."} as input
    q = query.get("query") or query.get("text") or ""
    api_key = None
    # service will use api_key if provided via settings or environment
    resp = assistant_svc.query_assistant(q, api_key=api_key)
    return {"query": q, "response": resp}

@router.post("/analyze/voice")
async def analyze_voice(file: UploadFile = File(...)):
    # Basic placeholder: use existing audio_processor utilities if available
    try:
        content = await file.read()
        # process with audio_proc if available
        if hasattr(audio_proc, 'analyze_audio_bytes'):
            result = audio_proc.analyze_audio_bytes(content)
        else:
            result = {"emotion_probs": {"happy":0.2,"neutral":0.6,"sad":0.2}, "duration_seconds": len(content)/16000.0}
        return {"filename": file.filename, "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/summarize")
async def summarize_text(payload: Dict[str, str]):
    text = payload.get("text") if payload else None
    if not text:
        raise HTTPException(status_code=422, detail="Field 'text' required in JSON body.")
    summary = summarizer_svc.summarize_text(text) if hasattr(summarizer_svc,'summarize_text') else text[:200]
    return {"text": text, "summary": summary}

@router.post("/detect_fake_review")
async def detect_fake_review(payload: Dict[str, str]):
    text = payload.get("text") if payload else None
    if not text:
        raise HTTPException(status_code=422, detail="Field 'text' required in JSON body.")
    # simple heuristic: too many exclamation marks = likely fake
    score = 0.9 if text.count('!')>2 else 0.05
    return {"text": text, "fake_review_score": score}
