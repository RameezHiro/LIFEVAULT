# LifeVault (Hackathon MVP)

Digital legacy vault MVP aligned with the LifeVault PRD v2.0: **vault**, **Aakhri Khat** (farewell letters + sentiment), **dead man's switch**, **digital will**, **trusted contact OTP access**, and **seven ML endpoints** across two versions.

**Note:** The PRD targets **Laravel + React + FastAPI**. PHP was not available in the local environment, so this repo uses a **single FastAPI** app for both REST and ML (same API shapes as the PRD). You can later move CRUD routes to Laravel and keep `/api/ml/*` on FastAPI.

---

## Prerequisites

- Python 3.11+ (tested with 3.13)
- Node.js 20+

---

## Backend (default port 8000)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

SQLite database file: `backend/lifevault.db` (created automatically).

### `WinError 10013` / "socket forbidden" on Windows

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

---

## Frontend (port 5173)

```powershell
cd frontend
npm install
npm run dev
```

Optional: `frontend/.env` with `VITE_API_URL=http://127.0.0.1:8000` (matches the default in `src/api/client.js`).

---

## Demo flow

1. **Register** with a trusted contact.
2. Add **vault items** and **digital will** rows on the dashboard; watch **Legacy readiness score** update and **auto-categorise** fire on the title field.
3. Write an **Aakhri Khat** — observe **live sentiment analysis** and the new **letter clarity score** side by side.
4. On **Switch**, use **Demo: simulate overdue** to mint a link, open it in a private window, **Request OTP**, then **Unlock vault**.
5. Check the **Will** tab — add a duplicate asset to two people and watch the **conflict detector** flag it instantly.

---

## ML Features (v1.0 + v2.0 — 7 total)

### v1.0 — Original 3 Features

#### ML 1 — Vault Completeness Score
**Endpoint:** `POST /api/ml/score`

Analyses the current state of the vault across 8 weighted dimensions and returns a **Legacy Readiness Score** (0–100), a grade, and up to 2 personalised nudges telling the user exactly what to fix next.

| Dimension | Weight |
|-----------|--------|
| Trusted Contact Set | 20 pts |
| Bank Details | 18 pts |
| Digital Will | 15 pts |
| Documents | 15 pts |
| Aakhri Khat | 10 pts |
| Insurance | 10 pts |
| Property | 8 pts |
| Passwords | 4 pts |

```json
// Request
{
  "has_bank_details": true,
  "bank_count": 2,
  "has_documents": true,
  "doc_count": 1,
  "has_passwords": false,
  "has_aakhri_khat": true,
  "khat_count": 1,
  "has_digital_will": false,
  "has_insurance": false,
  "has_property": false,
  "trusted_contact_set": true
}

// Response
{
  "score": 62,
  "grade": "Partially Ready",
  "grade_color": "#f0b060",
  "completed_count": 5,
  "total_count": 8,
  "top_nudges": [
    { "title": "Create Your Digital Will", "message": "Without a will, courts decide who gets what.", "urgency": "high" },
    { "title": "Add Insurance Policies", "message": "Rs. 4.5 lakh crore goes unclaimed in India every year.", "urgency": "medium" }
  ]
}
```

---

#### ML 2 — Aakhri Khat Sentiment Analyser
**Endpoint:** `POST /api/ml/analyse-khat`

Real-time emotion detection as the user types their farewell letter. Detects 5 emotions: **love, hope, regret, peace, sadness**. Hinglish-aware — recognises both English and romanised Hindi keywords. Returns animated emotion bars and a poetic one-line verdict.

```json
// Request
{ "text": "Beta, agar tu yeh padh raha hai toh main nahi rahunga..." }

// Response
{
  "overall_sentiment": "positive",
  "emotion_scores": { "love": 85.0, "hope": 68.0, "regret": 32.0, "peace": 55.0, "sadness": 40.0 },
  "dominant_emotion": "love",
  "top_emotions": ["love", "hope"],
  "verdict": "Your letter carries deep love and quiet hope. The person reading this will feel exactly how much they meant to you.",
  "word_count": 42,
  "depth": "Heartfelt"
}
```

---

#### ML 3 — Smart Asset Categoriser
**Endpoint:** `POST /api/ml/categorise`

**TF-IDF + Multinomial Naive Bayes** trained on 50 Indian financial document examples. As the user types an asset title, the model auto-predicts the category in real-time. 10 categories covering Indian financial instruments.

```json
// Request
{ "title": "SBI fixed deposit receipt 2019" }

// Response
{
  "predicted_category": "Fixed Deposit",
  "confidence": 91.4,
  "icon": "🏦",
  "alternatives": [
    { "category": "Bank Account", "probability": 5.2, "icon": "💳" }
  ]
}
```

---

### v2.0 — 4 New Features

#### ML 4 — Inactivity Anomaly Detector *(NEW)*
**Endpoint:** `POST /api/ml/anomaly`

Instead of a one-size-fits-all 90-day timer, this model **learns each user's personal login rhythm** by computing historical inter-login gaps. It then calculates the **Z-score** of the current silence relative to that personal baseline.

A user who logs in every 2 days triggers `HIGH` after just 10 days of silence. A weekly user stays `LOW` for the same gap. Falls back to threshold logic when fewer than 3 login entries exist.

**Demo tip:** Show two users — a daily user and a weekly user — and how the same 15-day gap produces completely different risk levels.

```json
// Request
{
  "login_history": ["2025-01-01", "2025-01-02", "2025-01-04", "2025-01-05", "2025-01-07"],
  "current_date": "2025-01-22",
  "threshold_days": 90
}

// Response
{
  "risk_level": "CRITICAL",
  "risk_score": 98.5,
  "z_score": 10.4,
  "days_since_login": 15,
  "personal_avg_gap": 1.5,
  "personal_std": 1.0,
  "recommendation": "CRITICAL: 15 days of silence vs normal 2-day rhythm. Trigger the Dead Man's Switch immediately.",
  "method": "zscore",
  "verdict": "Critical anomaly. 15 days of silence is 10.4x beyond normal pattern."
}
```

---

#### ML 5 — Will Conflict Detector *(NEW)*
**Endpoint:** `POST /api/ml/will-check`

Scans the Digital Will for **three classes of conflict** using rule-based NLP and **Jaccard bigram similarity** for fuzzy name matching:

1. **Duplicate asset** — same asset assigned to multiple beneficiaries → `HIGH`
2. **Similar names** — beneficiary names that look like typos of each other → `MEDIUM`
3. **Orphaned recipients** — people named in farewell letters but absent from the will → `LOW`

Returns a **Will Health Score** (0–100) and a human-readable verdict.

**Demo tip:** Add "SBI FD" assigned to both "Ayesha" and "Raza" — watch the HIGH conflict alert fire instantly.

```json
// Request
{
  "will_entries": [
    { "asset": "SBI FD", "beneficiary": "Ayesha", "note": "" },
    { "asset": "SBI FD", "beneficiary": "Raza", "note": "" },
    { "asset": "House", "beneficiary": "Aisha", "note": "" }
  ],
  "letter_recipients": ["Priya", "Arjun"]
}

// Response
{
  "health_score": 42.0,
  "conflict_count": 3,
  "is_clean": false,
  "conflicts": [
    { "type": "duplicate_asset", "severity": "HIGH", "description": "Asset 'sbi fd' is assigned to 2 people: Ayesha, Raza." },
    { "type": "similar_name", "severity": "MEDIUM", "description": "'Ayesha' and 'Aisha' look very similar (similarity: 62%). Possible typo." },
    { "type": "orphaned_recipient", "severity": "LOW", "description": "'priya' received a letter but has no assets in the will." }
  ],
  "orphaned_recipients": ["priya", "arjun"],
  "verdict": "1 critical conflict found. Same asset assigned to multiple people — fix before it causes family disputes."
}
```

---

#### ML 6 — Legacy Completeness Predictor *(NEW)*
**Endpoint:** `POST /api/ml/predict-readiness`

Transforms the static readiness score into a **forward-looking prediction**. Based on how quickly the user has been filling vault sections over the past 7 days, the model calculates a **weighted daily-points gain** and projects when the target score (default 80) will be reached.

Output mirrors a fitness tracker: *"At your current pace, your vault will be ready in 23 days (by 18 Apr 2026). Focus on Insurance for the biggest score boost."*

**Demo tip:** Show two users — one active (pace: Fast, 7 days) and one inactive (pace: Stalled) — to highlight the emotional contrast.

```json
// Request
{
  "snapshots": [
    { "date": "2025-03-15", "score": 20 },
    { "date": "2025-03-18", "score": 35 },
    { "date": "2025-03-21", "score": 48 }
  ],
  "current_score": 48,
  "target_score": 80,
  "current_date": "2025-03-22"
}

// Response
{
  "current_score": 48.0,
  "target_score": 80.0,
  "predicted_days": 7,
  "predicted_date": "29 Mar 2025",
  "daily_gain": 4.67,
  "pace_label": "Fast",
  "priority_section": "Bank Details",
  "verdict": "Great pace! At 4.7 pts/day, your vault will be ready in 7 days (by 29 Mar 2025). Keep going.",
  "already_reached": false,
  "progress_percent": 60.0
}
```

---

#### ML 7 — Letter Readability & Clarity Scorer *(NEW)*
**Endpoint:** `POST /api/ml/letter-score`

While ML 2 (sentiment) tells users **how their letter feels**, ML 7 tells them **how complete it is**. Scores across 5 emotional dimensions plus length. Runs in real-time alongside the Sentiment Analyser.

| Dimension | Max Points |
|-----------|-----------|
| Personal Address | 20 |
| Gratitude | 20 |
| Shared Memory | 20 |
| Instruction / Final Wish | 20 |
| Apology / Closure | 20 |
| Letter Length | 20 |

**Grades:** Needs More → Getting There → Good → Heartfelt → Profound

**Demo tip:** Paste a short generic letter — show low score. Then add a memory, a wish, and a farewell — watch the score climb live.

```json
// Request
{
  "text": "Dear Priya, I am so grateful for everything you have done. I remember when we sat on the terrace together. Please take care of the children. I hope you find happiness always. I am sorry. I love you. Goodbye.",
  "recipient_name": "Priya"
}

// Response
{
  "total_score": 83.3,
  "grade": "Heartfelt",
  "word_count": 43,
  "is_hinglish": false,
  "verdict": "A deeply moving letter. The person reading this will feel your love completely.",
  "suggestions": ["Aim for at least 60 words — enough to say what matters."],
  "dimensions": [
    { "name": "Personal Address", "score": 20.0, "max_score": 20, "found_signals": ["dear", "priya"] },
    { "name": "Gratitude", "score": 12.0, "max_score": 20, "found_signals": ["grateful"] },
    { "name": "Shared Memory", "score": 12.0, "max_score": 20, "found_signals": ["remember", "when we"] },
    { "name": "Instruction / Final Wish", "score": 16.0, "max_score": 20, "found_signals": ["please", "take care", "i hope"] },
    { "name": "Apology / Closure", "score": 20.0, "max_score": 20, "found_signals": ["sorry", "love you", "goodbye"] },
    { "name": "Letter Length", "score": 8.0, "max_score": 20, "found_signals": ["43 words"] }
  ]
}
```

---

## API Summary (v2.0 — All Endpoints)

### Auth & User

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/register` | Register + set trusted contact |
| POST | `/api/login` | Login + JWT |
| GET | `/api/me` | Current user |
| PATCH | `/api/me/switch` | Update inactivity threshold |

### Vault & Will

| Method | Path | Description |
|--------|------|-------------|
| GET / POST | `/api/vault` | List / add vault items |
| DELETE | `/api/vault/{id}` | Remove item |
| GET / POST | `/api/khat` | Farewell letters |
| GET / POST | `/api/will` | Digital will entries |

### Dead Man's Switch

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/checkin` | Reset switch timer |
| GET | `/api/switch/status` | Status + demo link when triggered |
| POST | `/api/switch/simulate-overdue` | Demo helper |

### Trusted Contact Access

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/access/{token}/meta` | Vault metadata for trusted contact |
| POST | `/api/access/{token}/otp` | Request OTP |
| POST | `/api/access/{token}/verify` | Verify OTP + unlock vault |

### ML Endpoints (v1.0)

| Method | Path | Feature | Description |
|--------|------|---------|-------------|
| POST | `/api/ml/score` | ML 1 | Vault completeness + readiness score |
| POST | `/api/ml/analyse-khat` | ML 2 | Sentiment analysis of letter text |
| POST | `/api/ml/categorise` | ML 3 | Auto-categorise asset by title |

### ML Endpoints (v2.0 — NEW)

| Method | Path | Feature | Description |
|--------|------|---------|-------------|
| POST | `/api/ml/anomaly` | ML 4 | Inactivity anomaly detection (Z-score) |
| POST | `/api/ml/will-check` | ML 5 | Will conflict detection (Jaccard NLP) |
| POST | `/api/ml/predict-readiness` | ML 6 | Vault completion time predictor |
| POST | `/api/ml/letter-score` | ML 7 | Letter readability & clarity scorer |

---

## ML Libraries

| Library | Used For |
|---------|----------|
| `scikit-learn` | TF-IDF + Naive Bayes (ML 3) |
| `vaderSentiment` | Sentiment analysis (ML 2) |
| `math`, `statistics` | Z-score anomaly detection (ML 4) |
| `re`, stdlib | Will conflict NLP (ML 5), Letter scorer (ML 7) |
| `datetime` | Readiness predictor (ML 6) |

ML 4, 5, 6, and 7 use **pure Python stdlib only** — no additional installs needed beyond the base requirements.

---

## Team

**Algovoid** — Arslan · Rameez (Team Leader / ML) · Ayan

*Anjuman-I-Islam Kalsekar Technical Campus, Mumbai*

> *"Hum sab jaante hain ki ek din jaana hai — par koi taiyaar nahi hota.*
> *LifeVault pehla platform hai jo Indians ko kehta hai: apne jaane se pehle,*
> *apnon ka khayal rakh lo. Ek baar."*
