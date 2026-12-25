# Exterior Planner

Phase 1 of an internship project: create a house project, upload a photo, and mark exterior regions. Measurement, materials, preview, cost, and PDF come in later phases.

The full assignment is in `documentation/SPEC.md`.

## What works now

- Create, list, open, rename, and delete projects
- Upload a JPG or PNG, with checks for size, brightness, and blur
- Mark walls, openings, railings, and roof edges on the photo
- Reload the page and see the same photo and regions
- One browser cannot open another browser's projects

`X-Client-Id` separates browsers. It is not a login. Clearing browser storage hides the projects saved under that id.

No AI is used in this phase.

## Run it

Use two terminals.

Backend:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m uvicorn app.main:app --reload --port 8001
```

Frontend:

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5174

API docs: http://127.0.0.1:8001/docs

Ports 5174 and 8001 are used so this app does not collide with another local server on 5173 or 8000.

A sample photo is `sample_data/facade.jpg`. Rebuild it with:

```powershell
backend\.venv\Scripts\python sample_data\make_sample.py
```

## Tests

```powershell
cd backend
.\.venv\Scripts\python -m pytest -q
```

## Phase 1 API

- `GET /api/health`
- `GET /api/projects`, `POST /api/projects`
- `GET /api/projects/{id}`, `PUT /api/projects/{id}`, `DELETE /api/projects/{id}`
- `POST /api/projects/{id}/image`
- `GET /api/projects/{id}/image?kind=processed` or `kind=original`
- `GET /api/projects/{id}/regions`, `POST /api/projects/{id}/regions`
- `PUT /api/projects/{id}/regions/{rid}`, `DELETE /api/projects/{id}/regions/{rid}`

Every project request needs the `X-Client-Id` header.

## Photo checks

Limits live in `backend/app/config.py`:

- JPG or PNG, at most 10 MB
- At least 640 × 480 pixels
- Longest side resized to 2000 pixels for marking; the original file is kept
- Too dark, too bright, or very blurry photos are rejected

## Not in this phase

Scale, materials, redesign preview, cost estimate, PDF, Docker deployment, and optional AI.
