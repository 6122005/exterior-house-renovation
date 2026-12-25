# Exterior Planner

Phase 2 of an internship project: mark a house photo, set a scale, choose demo materials, and preview a redesign. Cost estimate and PDF come in Phase 3.

The full assignment is in `documentation/SPEC.md`.

## What works now

- Create, list, open, rename, and delete projects
- Upload a JPG or PNG, with checks for size, brightness, and blur
- Mark walls, openings, railings, and roof edges
- Set a scale from a reference line, or from a door assumed to be 3 ft wide
- Override any area or length by hand
- Choose demo materials, keep more than one design, and preview the redesign
- Reload the page and see the photo, regions, scale, designs, and preview again
- One browser cannot open another browser's projects

`X-Client-Id` separates browsers. It is not a login. Clearing browser storage hides the projects saved under that id.

Material rates are demo values in INR, not market quotations.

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

## API in this phase

- `GET /api/health`
- `GET /api/projects`, `POST /api/projects`
- `GET /api/projects/{id}`, `PUT /api/projects/{id}`, `DELETE /api/projects/{id}`
- `POST /api/projects/{id}/image`
- `GET /api/projects/{id}/image?kind=processed` or `kind=original`
- `GET /api/projects/{id}/regions`, `POST /api/projects/{id}/regions`
- `PUT /api/projects/{id}/regions/{rid}`, `DELETE /api/projects/{id}/regions/{rid}`
- `PUT /api/projects/{id}/scale`
- `GET /api/projects/{id}/measurements`
- `GET /api/materials`, `PUT /api/materials/{mid}`
- `GET /api/projects/{id}/designs`, `POST /api/projects/{id}/designs`
- `PUT /api/projects/{id}/designs/{did}/activate`
- `PUT /api/projects/{id}/designs/{did}/assignments`
- `POST /api/projects/{id}/designs/{did}/redesign`
- `GET /api/projects/{id}/designs/{did}/preview`

Every project request needs the `X-Client-Id` header.

## Measurement

`scale = real feet / pixel length`

- Area = net mask pixels × scale²
- Line length = pixel length × scale
- A manual override replaces the calculated value

Each value is labelled Manual, Reference-based estimate, or Assumption-based estimate.

## Not in this phase

Cost estimate, PDF report, Docker deployment, and optional AI.
