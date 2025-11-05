EmoteX - Added Features (Quick Summary)
--------------------------------------
This build includes additional demo endpoints and features implemented for ideathon:
- /analyze/text : multimodal text analysis (sentiment, emotion_probs, fake score, summary)
- /analyze/voice : upload audio file; returns placeholder emotion analysis
- /assistant/query : simple assistant query endpoint (uses services.assistant)
- /summarize : text summarization endpoint
- /detect_fake_review : simple fake review detector heuristic
- /health : healthcheck endpoint
Notes:
- These endpoints are demo-level implementations (stubs and heuristics). Replace with proper models in backend/app/services and utils for production.
- The project already includes CORS and websocket endpoint /ws/live/{session_id}.