from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, Response

from app.database import Base, engine
from app.routers import access, auth, khat, ml_routes, switch, vault, will

Base.metadata.create_all(bind=engine)

app = FastAPI(title="LifeVault API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(vault.router)
app.include_router(khat.router)
app.include_router(will.router)
app.include_router(switch.router)
app.include_router(access.router)
app.include_router(ml_routes.router)


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def root():
    """API has no SPA here — use the React app on port 5173 for the UI."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>LifeVault API</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 40rem; margin: 2rem auto; padding: 0 1rem;
      background: #0a0e1a; color: #e8eaef; line-height: 1.5; }
    a { color: #c9a84c; }
    code { background: #1c2540; padding: 0.15rem 0.4rem; border-radius: 4px; }
  </style>
</head>
<body>
  <h1>LifeVault API</h1>
  <p>This server exposes JSON under <code>/api/*</code>. The web app runs separately.</p>
  <ul>
    <li><a href="/docs">Swagger UI</a> (<code>/docs</code>)</li>
    <li><a href="/redoc">ReDoc</a> (<code>/redoc</code>)</li>
    <li><a href="/health">Health</a> (<code>/health</code>)</li>
  </ul>
  <p>Start the frontend with <code>npm run dev</code> in <code>frontend/</code>, then open
  <a href="http://127.0.0.1:5173">http://127.0.0.1:5173</a>.</p>
</body>
</html>"""


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return Response(status_code=204)


@app.get("/health")
def health():
    return {"status": "ok"}
