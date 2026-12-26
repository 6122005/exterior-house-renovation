# Exterior Planner

AI-Based Exterior House Renovation & Cost Estimation — internship take-home (Phases 1–4 complete).

Upload one house photo, mark surfaces and openings, set scale, assign demo materials, preview the outside, calculate quantities and INR costs, and download a PDF report. Assignments snapshot catalogue rates so old estimates stay stable.

Full product spec: [`documentation/SPEC.md`](documentation/SPEC.md).

## Features

- Projects with photo upload validation (size, blur, brightness, min resolution)
- Region editor (walls, balcony, openings, railings, roof edge) with mask-based net areas
- Reference-line or 3 ft door scale; manual overrides
- Material catalogue (demo INR rates), multiple designs per project
- OpenCV conceptual preview + before/after slider
- Optional AI preview hook (`AI_PREVIEW_URL`) with OpenCV fallback
- `Decimal` estimation engine and ReportLab PDF (DejaVu Sans for ₹)
- Shared **sample house** rebuilt on every server start
- Browser isolation via `X-Client-Id` (not real authentication)

## Stack

| Layer | Tech |
|--------|------|
| Frontend | React, Vite, JavaScript, Tailwind CSS, React Router, react-konva, Axios |
| Backend | Python, FastAPI, Pydantic, SQLAlchemy, SQLite |
| Images | Pillow, OpenCV (headless), NumPy |
| PDF | ReportLab |
| Tests | pytest |
| Deploy | Vercel (frontend) + Render (API) — see `documentation/DEPLOY_VERCEL_RENDER.md` |

## Architecture

```mermaid
flowchart LR
  subgraph browser
    UI[React UI]
  end
  subgraph server
    API[FastAPI /api]
    SVC[services: masks, measure, estimate, preview, report]
    DB[(SQLite)]
    FS[(DATA_DIR uploads)]
  end
  UI -->|X-Client-Id + JSON| API
  API --> SVC
  SVC --> DB
  SVC --> FS
```

## User workflow

```mermaid
flowchart TD
  A[Dashboard] --> B[Create / open project]
  B --> C[Upload photo]
  C --> D[Mark regions]
  D --> E[Set scale]
  E --> F[Assign materials / designs]
  F --> G[Preview redesign]
  G --> H[Calculate estimate]
  H --> I[Download PDF]
```

## Local development

Two terminals (API **8001**, Vite **5174**).

**Backend**

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m uvicorn app.main:app --reload --port 8001
```

**Frontend**

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5174 (Vite proxies `/api` to 8001).

Sample photo: `sample_data/facade.jpg` — regenerate with `backend\.venv\Scripts\python sample_data\make_sample.py`.

**Env:** A `.env` file is **optional** for local dev (see [`.env.example`](.env.example)). Production uses **Render** + **Vercel** env settings in their dashboards ([`documentation/DEPLOY_VERCEL_RENDER.md`](documentation/DEPLOY_VERCEL_RENDER.md)).

## Deploy (GitHub → Render → Vercel)

1. Push this repo to **GitHub**.
2. **Render:** **New Web Service**, root directory `backend`, install deps and run uvicorn (see deploy doc). Note the API URL, e.g. `https://your-api.onrender.com`.
3. **Vercel:** import the repo, set **Root Directory** to `frontend`, add env **`VITE_API_URL`** = your Render URL (no trailing slash).

Full checklist: [`documentation/DEPLOY_VERCEL_RENDER.md`](documentation/DEPLOY_VERCEL_RENDER.md).

**Storage:** On Render’s free tier, `DATA_DIR` may reset on redeploy; the **sample house** is recreated on each API start. See [`documentation/LIMITATIONS.md`](documentation/LIMITATIONS.md).

## API (summary)

All `/api/projects/...` routes require header `X-Client-Id`.

| Method | Path |
|--------|------|
| GET | `/api/health` |
| GET/POST | `/api/projects` |
| GET/PUT/DELETE | `/api/projects/{id}` |
| POST | `/api/projects/{id}/image` |
| GET/POST | `/api/projects/{id}/regions` |
| PUT/DELETE | `/api/projects/{id}/regions/{rid}` |
| PUT | `/api/projects/{id}/scale` |
| GET | `/api/projects/{id}/measurements` |
| GET | `/api/materials` |
| GET/POST | `/api/projects/{id}/designs` |
| PUT | `/api/projects/{id}/designs/{did}/assignments` |
| POST | `/api/projects/{id}/designs/{did}/redesign` |
| POST/GET | `/api/projects/{id}/designs/{did}/estimate` |
| PUT | `/api/projects/{id}/designs/{did}/assignment-rates` |
| GET | `/api/projects/{id}/designs/{did}/report` |

OpenAPI: http://127.0.0.1:8001/docs when the API is running.

## Estimation method

Server-side `Decimal` math in `backend/app/services/estimation_service.py`:

- **Paint:** area × coats ÷ coverage × (1 + wastage)
- **Tiles:** `ceil` of area ÷ tile area × (1 + wastage); material cost uses tiles × tile area × rate
- **Area materials:** area × (1 + wastage)
- **Railing:** length × (1 + wastage)
- **Labour:** net area or length (no wastage) × labour rate

Polygon areas use **net mask pixels × scale²** after subtracting openings.

## AI usage

- **Default:** OpenCV overlay only (`preview_engine: opencv`).
- **Optional:** Set `AI_PREVIEW_URL` + `AI_PREVIEW_API_KEY`. The backend POSTs base64 original and overlay; expects JSON `image_base64`. On failure, OpenCV output is kept.
- **Measurements and costs never use AI.**

No API keys are committed. See `.env.example`.

## Assumptions

- One photo per elevation; homeowner draws regions by hand.
- Feet and square feet; demo INR catalogue.
- Processed image longest side ≤ 2000 px.

## Limitations & testing

- [`documentation/LIMITATIONS.md`](documentation/LIMITATIONS.md)
- [`documentation/TESTING.md`](documentation/TESTING.md)
- [`documentation/DEMO_VIDEO_SCRIPT.md`](documentation/DEMO_VIDEO_SCRIPT.md)

```powershell
cd backend
.\.venv\Scripts\python -m pytest -q
```

## Demo video

Screen recording for reviewers: [`documentation/Demo_to_show.mp4`](documentation/Demo_to_show.mp4) (also in the GitHub repo).

After push, public links you can paste in a submission form:

- **Repository:** https://github.com/6122005/exterior-house-renovation  
- **Video (play in browser):** https://github.com/6122005/exterior-house-renovation/blob/master/documentation/Demo_to_show.mp4

## Screenshots

_Add screenshots of the dashboard, region editor, preview slider, estimate table, and PDF for your submission._

## Future work

- Real auth, cloud object storage, multi-elevation projects
- Automatic region proposals (CV / ML) with human confirmation
- GST line items and vendor quote import
- Mobile-first editor improvements

## Honest status

Core assignment flow is implemented and tested. Optional AI requires your own provider endpoint. Live URL and screenshots are left for you to add when deploying.