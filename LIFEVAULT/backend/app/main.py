# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi.responses import HTMLResponse, Response

# from app.database import Base, engine
# from app.routers import access, auth, khat, ml_routes, switch, vault, will

# Base.metadata.create_all(bind=engine)

# app = FastAPI(title="LifeVault API", version="1.0.0")

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# app.include_router(auth.router)
# app.include_router(vault.router)
# app.include_router(khat.router)
# app.include_router(will.router)
# app.include_router(switch.router)
# app.include_router(access.router)
# app.include_router(ml_routes.router)


# @app.get("/", response_class=HTMLResponse, include_in_schema=False)
# def root():
#     """API has no SPA here — use the React app on port 5173 for the UI."""
#     return """<!DOCTYPE html>
# <html lang="en">
# <head>
#   <meta charset="utf-8"/>
#   <meta name="viewport" content="width=device-width, initial-scale=1"/>
#   <title>LifeVault API</title>
#   <style>
#     body { font-family: system-ui, sans-serif; max-width: 40rem; margin: 2rem auto; padding: 0 1rem;
#       background: #0a0e1a; color: #e8eaef; line-height: 1.5; }
#     a { color: #c9a84c; }
#     code { background: #1c2540; padding: 0.15rem 0.4rem; border-radius: 4px; }
#   </style>
# </head>
# <body>
#   <h1>LifeVault API</h1>
#   <p>This server exposes JSON under <code>/api/*</code>. The web app runs separately.</p>
#   <ul>
#     <li><a href="/docs">Swagger UI</a> (<code>/docs</code>)</li>
#     <li><a href="/redoc">ReDoc</a> (<code>/redoc</code>)</li>
#     <li><a href="/health">Health</a> (<code>/health</code>)</li>
#   </ul>
#   <p>Start the frontend with <code>npm run dev</code> in <code>frontend/</code>, then open
#   <a href="http://127.0.0.1:5173">http://127.0.0.1:5173</a>.</p>
# </body>
# </html>"""


# @app.get("/favicon.ico", include_in_schema=False)
# def favicon():
#     return Response(status_code=204)


# @app.get("/health")
# def health():
#     return {"status": "ok"}

"""
LifeVault — FastAPI ML Service v2.0
7 ML endpoints: 3 original + 4 new
Run: uvicorn main:app --reload --port 8000
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from .database import Base, engine
from .routers import access, auth, khat, switch, vault, will
from .ml.completeness import VaultState, compute_score
from .ml.sentiment import KhatRequest, analyse_khat
from .ml.categoriser import AssetRequest, categorise_asset, train_categoriser
from .ml.anomaly import AnomalyRequest, detect_anomaly
from .ml.will_conflict import WillCheckRequest, check_will
from .ml.readiness_predictor import ReadinessPredictRequest, predict_readiness
from .ml.letter_scorer import LetterScoreRequest, score_letter

Base.metadata.create_all(bind=engine)

app = FastAPI(title="LifeVault ML Service", version="2.0.0")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

app.include_router(auth.router)
app.include_router(vault.router)
app.include_router(khat.router)
app.include_router(will.router)
app.include_router(switch.router)
app.include_router(access.router)

@app.on_event("startup")
async def startup():
    train_categoriser()
    print("LifeVault ML Service v2.0 ready — 7 models loaded")

@app.get("/")
async def root():
    return {"service": "LifeVault ML Service", "version": "2.0.0", "models": 7}

@app.get("/api/ml/health")
async def health():
    return {"status": "healthy", "version": "2.0.0", "models": 7}

# ── V1.0 ─────────────────────────────────────────────────────────────────────

@app.post("/api/ml/score")
async def vault_score(vault: VaultState):
    return compute_score(vault)

@app.post("/api/ml/analyse-khat")
async def khat_sentiment(req: KhatRequest):
    if len(req.text.strip()) < 5:
        raise HTTPException(status_code=400, detail="Text too short")
    return analyse_khat(req.text)

@app.post("/api/ml/categorise")
async def categorise(req: AssetRequest):
    return categorise_asset(req.title)

# ── V2.0 NEW ──────────────────────────────────────────────────────────────────

@app.post("/api/ml/anomaly")
async def inactivity_anomaly(req: AnomalyRequest):
    """ML Feature 4 — Inactivity Anomaly Detector. Z-score on login intervals."""
    return detect_anomaly(req)

@app.post("/api/ml/will-check")
async def will_conflict_check(req: WillCheckRequest):
    """ML Feature 5 — Will Conflict Detector. Duplicate assets, typos, orphaned recipients."""
    return check_will(req)

@app.post("/api/ml/predict-readiness")
async def readiness_predict(req: ReadinessPredictRequest):
    """ML Feature 6 — Legacy Completeness Predictor. Projects days to target score."""
    if not (0 <= req.current_score <= 100):
        raise HTTPException(status_code=400, detail="current_score must be 0-100")
    return predict_readiness(req)

@app.post("/api/ml/letter-score")
async def letter_score_endpoint(req: LetterScoreRequest):
    """ML Feature 7 — Letter Readability Scorer. 5-dimension completeness check."""
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Letter text cannot be empty")
    return score_letter(req)

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
