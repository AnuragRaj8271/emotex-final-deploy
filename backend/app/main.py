"""
FastAPI main app entrypoint -- lightweight demo scaffold.
Implements routes and websocket skeletons as required by the spec.
"""
from fastapi import FastAPI, WebSocket, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from .core.config import settings

# import routers
from .api.routes_text import router as text_router

app = FastAPI(title="EmoteX Mega Full (demo)", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# include API routers
app.include_router(text_router, prefix="")

@app.get("/health")
async def health():
    return {"status":"ok"}

@app.websocket("/ws/live/{session_id}")
async def websocket_live(websocket: WebSocket, session_id: str):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            await websocket.send_json({
                "session_id": session_id,
                "emotion_probs": {"happy": 0.2, "neutral": 0.7, "sad": 0.1},
                "engagement_score": 0.65
            })
    except Exception:
        await websocket.close()
