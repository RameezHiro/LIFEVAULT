# LifeVault (Hackathon MVP)

Digital legacy vault MVP aligned with the LifeVault PRD: **vault**, **Aakhri Khat** (farewell letters + sentiment), **dead man’s switch**, **digital will**, **trusted contact OTP access**, and **three ML endpoints** (readiness score, sentiment, TF–IDF + Naive Bayes categoriser).

**Note:** The PRD targets **Laravel + React + FastAPI**. PHP was not available in the local environment, so this repo uses a **single FastAPI** app for both REST and ML (same API shapes as the PRD). You can later move CRUD routes to Laravel and keep `/api/ml/*` on FastAPI.

## Prerequisites

- Python 3.11+ (tested with 3.13)
- Node.js 20+

## Backend (default port 8000)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

SQLite database file: `backend/lifevault.db` (created automatically).

### `WinError 10013` / “socket forbidden” on Windows

Usually **port 8000 is already taken** (another `uvicorn`, Docker, or a stray terminal). Fix one of these ways:

1. **Free the port** — find the PID, then stop it:
   ```powershell
   netstat -ano | findstr ":8000"
   taskkill /PID <pid_from_last_column> /F
   ```
2. **Use another port** (e.g. 8080), then point the UI at it:
   ```powershell
   .\.venv\Scripts\uvicorn app.main:app --reload --host 127.0.0.1 --port 8080
   ```
   Create `frontend/.env`:
   ```
   VITE_API_URL=http://127.0.0.1:8080
   ```
   Restart `npm run dev` after changing `.env`.

Binding explicitly to **`127.0.0.1`** avoids some Windows firewall rules that block `0.0.0.0`.

## Frontend (port 5173)

```powershell
cd frontend
npm install
npm run dev
```

Optional: `frontend/.env` with `VITE_API_URL=http://127.0.0.1:8000` (matches the default in `src/api/client.js`).

## Demo flow

1. **Register** with a trusted contact.
2. Add **vault items** and **digital will** rows on the dashboard; watch **Legacy readiness** and **auto-categorise** on the title field.
3. Write an **Aakhri Khat** and observe **live sentiment**.
4. On **Switch**, use **Demo: simulate overdue** to mint a link, open it in a private window, **Request OTP**, then **Unlock vault**.

## API summary

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/register`, `/api/login` | Auth + JWT |
| GET | `/api/me` | Current user |
| PATCH | `/api/me/switch` | `{"inactivity_days": 90}` |
| GET/POST | `/api/vault` | List / add items |
| DELETE | `/api/vault/{id}` | Remove item |
| GET/POST | `/api/khat` | Letters |
| GET/POST | `/api/will` | Digital will |
| POST | `/api/checkin` | Reset dead man’s switch |
| GET | `/api/switch/status` | Status + demo link when triggered |
| POST | `/api/switch/simulate-overdue` | Demo helper |
| GET/POST | `/api/access/{token}/meta`, `/otp`, `/verify` | Trusted contact flow |
| POST | `/api/ml/score`, `/api/ml/analyse-khat`, `/api/ml/categorise` | ML |

Team: **Quantum Coders** — Arslan · Rameez · Ayan.
