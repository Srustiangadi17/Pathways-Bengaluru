# Pathways Bengaluru — Full-Stack Urban Living Web Application

**Pathways Bengaluru** is a full-stack Python/Flask web application built to help Bengaluru residents, newcomers, students, and job seekers access essential public services, transport guidance, verified opportunity portals, and an AI City Companion in one accessible interface (aligned with **UN SDG 11: Sustainable Cities & Communities**).

---

## Key Features

1. **Essential Services Discovery (`/api/services`, `/api/services/nearby`, `/api/saved-places`)**
   - Categories: Hospitals & Clinics, Police Stations, Banks & ATMs, Government Offices, Post Offices, Public Facilities.
   - Search by Bengaluru neighbourhood or using browser GPS location (requested **only** when you click **Use My Location**).
   - Backed by **Google Places API (New)** on the server.
   - Displays source attribution (`Google Places API (New)`), verification label (`Provider-sourced — not independently verified`), opening hours/ratings when available, retrieval timestamp, Google Maps directions links, and session-based **Saved Places**.
   - Never invents fake businesses when API keys are missing.

2. **Transportation & Directions (`/api/transport`, `/api/transport/directions`)**
   - Guides for **Namma Metro (BMRCL)**, **BMTC City & Vayu Vajra Buses**, **Autos & Cabs**, and **Walking**.
   - Route & Directions Builder generating Google Maps links for Transit, Walking, and Driving (plus embedded route map when `GOOGLE_MAPS_JS_API_KEY` is configured).
   - Clearly states when live bus/metro schedules and dynamic fares are unavailable.

3. **Opportunities (`/api/opportunities`)**
   - Searchable and filterable catalog of **official** portals for Jobs, Internships, Learning Resources, and Scholarships (NCS, AICTE Internship, Kaushalya Karnataka, Karnataka SSP, NSP, SWAYAM, NPTEL, Skill India Digital, KPSC).
   - Never fabricates job postings or scholarship deadlines.

4. **Live AI City Companion (`/api/chat`)**
   - Server-side **OpenAI API** integration using a configurable model (`OPENAI_MODEL`, default `gpt-4o-mini`).
   - Maintains conversation history in the database per session, displays a typing indicator, validates input, applies rate limits, and never pretends to access live telemetry.

5. **Community Feedback (`/api/feedback`)**
   - Validated feedback submission stored in SQLite (local) or PostgreSQL (production) with recent feedback feed.

---

## Project Structure

```text
PathwaysBengaluru/
├── app.py                  # Flask application factory & entry point
├── config.py               # Environment-based configuration (SQLite / PostgreSQL, API keys)
├── extensions.py           # Shared CORS & rate limiter instances
├── requirements.txt        # Python dependencies
├── Procfile                # Production Gunicorn start command
├── .env.example            # Template for environment variables (copy to .env)
├── .gitignore              # Keeps secrets, .venv, and local DB files out of Git
├── models/
│   └── __init__.py         # SQLAlchemy ORM models (services, saved_places, opportunities, feedback, chat_sessions, chat_messages)
├── routes/
│   ├── __init__.py         # Blueprint registration
│   ├── main.py             # Homepage (/), /api/health, /api/config/public
│   ├── services.py         # /api/services, /api/services/nearby, /api/saved-places
│   ├── transport.py        # /api/transport, /api/transport/directions
│   ├── opportunities.py    # /api/opportunities
│   ├── chat.py             # /api/chat, /api/chat/history/<session_id>
│   └── feedback.py         # /api/feedback
├── services/
│   ├── places_service.py   # Google Places API (New) client + caching + provenance
│   ├── openai_service.py   # OpenAI Chat Completions + session context
│   ├── transport_service.py# Bengaluru transport guides & Google Maps directions URLs
│   └── opportunity_service.py # Official portal seeding & search
├── migrations/             # Flask-Migrate / Alembic database migrations
├── templates/
│   └── index.html          # Main responsive HTML5 page
├── static/
│   ├── style.css           # Responsive CSS3 styling
│   └── script.js           # Client-side API integration (no secrets stored here)
├── tests/                  # Automated pytest suite
└── instance/               # Local SQLite database directory (auto-created)
```

---

## Beginner-Friendly Local Setup

### 1. Prerequisites
- Python 3.11+ installed ([python.org](https://www.python.org/downloads/))
- (Optional for live AI & Places search) An OpenAI API key and a Google Cloud API key.

### 2. Create & Activate a Virtual Environment

**Windows (PowerShell):**
```powershell
cd PathwaysBengaluru
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
cd PathwaysBengaluru
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables (`.env`)
Copy `.env.example` to `.env`:

**Windows (PowerShell):**
```powershell
Copy-Item .env.example .env
```

**macOS / Linux:**
```bash
cp .env.example .env
```

Open `.env` and set:
- `SECRET_KEY`: Any long random string for Flask.
- `OPENAI_API_KEY`: From [platform.openai.com/api-keys](https://platform.openai.com/api-keys).
- `OPENAI_MODEL`: e.g. `gpt-4o-mini` (default).
- `GOOGLE_PLACES_API_KEY`: From [Google Cloud Console](https://console.cloud.google.com/) with **Places API (New)** enabled. Keep this unrestricted to server/IP (never expose in frontend).
- `GOOGLE_MAPS_JS_API_KEY` *(optional)*: Browser-restricted key with **Maps JavaScript API** and **Maps Embed API** enabled for interactive maps.

> **Note:** Even without API keys, the app, database, Transportation guide, Opportunities search, Feedback, and Health endpoints work locally, and Essential Services safely offers direct Google Maps search links without faking data.

### 5. Initialize / Migrate the Database
For local development, SQLite (`instance/pathways_bengaluru.db`) is created automatically when the app starts, or you can run Alembic migrations explicitly:
```bash
flask --app app db upgrade
```

### 6. Run the Application Locally
```bash
python app.py
```
Open your browser at: `http://127.0.0.1:5000`

### 7. Run Automated Tests
```bash
pytest -v
```

---

## Deployment Guide (Replit / Render / Railway)

1. **Upload / Push Code:** Push the project to GitHub or import into Replit (never commit `.env` or `instance/*.db`).
2. **Install Packages:** `pip install -r requirements.txt` (if deploying to PostgreSQL, also install `psycopg2-binary` or `psycopg[binary]`).
3. **Set Environment Variables in Hosting Dashboard (Secrets):**
   - `FLASK_ENV=production`
   - `SECRET_KEY=<strong-random-secret>`
   - `DATABASE_URL=<your-postgresql-connection-string>`
   - `OPENAI_API_KEY=<your-openai-key>`
   - `OPENAI_MODEL=gpt-4o-mini`
   - `GOOGLE_PLACES_API_KEY=<your-google-places-new-key>`
   - `GOOGLE_MAPS_JS_API_KEY=<optional-browser-restricted-maps-key>`
   - `CORS_ALLOWED_ORIGINS=https://your-app-domain.com`
4. **Run Database Migrations:**
   ```bash
   flask --app app db upgrade
   ```
5. **Production Start Command:**
   ```bash
   gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 60
   ```
6. **Health Check Endpoint:**
   Configure your host health check to `GET /api/health` (returns HTTP `200` when the app and database are healthy).
