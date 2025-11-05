
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import os, logging, sqlite3, json

logger = logging.getLogger('emotex')
if not logger.handlers:
    h = logging.StreamHandler()
    fmt = logging.Formatter('%(asctime)s %(levelname)s %(message)s')
    h.setFormatter(fmt)
    logger.addHandler(h)
logger.setLevel(logging.INFO)

app = FastAPI(title='EmoteX Backend')

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

FRONTEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'frontend_enhanced', 'build'))
if os.path.isdir(FRONTEND_DIR):
    app.mount('/', StaticFiles(directory=FRONTEND_DIR, html=True), name='frontend')
    logger.info('Mounted frontend static from %s', FRONTEND_DIR)
else:
    logger.warning('Frontend build directory not found: %s', FRONTEND_DIR)

@app.get('/ping')
def ping():
    return {'status':'ok'}

@app.get('/health')
def health():
    db = os.environ.get('WELLNESS_DB','./database/wellness_advice.sqlite')
    ok = os.path.exists(db)
    return {'db_exists': ok}

@app.post('/mindwell-score')
async def mindwell_score(request: Request):
    try:
        data = await request.json()
    except Exception as e:
        raise HTTPException(status_code=400, detail='Invalid JSON')
    vals = []
    for k,v in data.items():
        try:
            vals.append(float(v))
        except:
            pass
    if not vals:
        raise HTTPException(status_code=400, detail='No numeric answers provided')
    n = len(vals)
    avg = sum(vals)/n
    stress_index = max(0, round((5 - avg) * 20, 1))
    mood_score = round(avg * 20, 1)
    resilience = round((sum(1 for x in vals if x>=4)/n)*100,1)
    result = {
        'n_questions': n,
        'avg_answer': round(avg,2),
        'stress_index': stress_index,
        'mood_score': mood_score,
        'resilience_percent': resilience,
    }
    db_path = os.environ.get('WELLNESS_DB','./database/wellness_advice.sqlite')
    try:
        conn = sqlite3.connect(db_path, timeout=2)
        cur = conn.cursor()
        cur.execute('CREATE TABLE IF NOT EXISTS mindwell_results (id INTEGER PRIMARY KEY, summary TEXT)')
        cur.execute('INSERT INTO mindwell_results (summary) VALUES (?)', (json.dumps(result),))
        conn.commit()
        conn.close()
    except Exception as e:
        logger.warning('Failed to write mindwell result to DB: %s', e)
    return JSONResponse(result)

@app.get('/{full_path:path}')
def spa_fallback(full_path: str):
    index = os.path.join(FRONTEND_DIR, 'index.html')
    if os.path.exists(index):
        return FileResponse(index, media_type='text/html')
    return JSONResponse({'detail':'Not found'}, status_code=404)
