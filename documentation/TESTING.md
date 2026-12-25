# Testing

## Automated tests (backend)

From `backend/` with the venv active:

```powershell
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m pytest -q
```

### What is covered

| Area | Tests |
|------|--------|
| Spec formulas | Paint 4.4 L, tiles 28, cost ₹5000, net wall 159 sq ft |
| Upload validation | Size, blur, brightness, client isolation |
| Masks | Openings subtracted, later surface wins overlap |
| Phase 2 API | Scale, materials, designs, preview |
| Phase 3 API | Estimate, rate edits, PDF header |
| Phase 4 | Full workflow to PDF, health metadata, sample seeding |

Tests use a **temporary `DATA_DIR`** and **disable sample seeding** except in `test_sample_project_seeds_when_enabled`.

## Manual checklist (before demo)

1. **Dashboard** — health shows version; sample house opens.
2. **Upload** — reject a tiny or blurry file; accept `sample_data/facade.jpg`.
3. **Regions** — draw wall, window, door; reload page; shapes persist.
4. **Scale** — reference line or door 3 ft; measurements show a source label.
5. **Materials** — assign paint; create second design; switch designs.
6. **Preview** — before/after slider; label says conceptual preview.
7. **Estimate** — calculate; edit a rate; grand total updates.
8. **PDF** — download; ₹ grand total matches the UI.
9. **Isolation** — second browser profile cannot open the first profile’s project id.

## Frontend build

```powershell
cd frontend
npm install
npm run build
```

## Docker smoke test

```powershell
cd exterior-house-renovation
docker build -t exterior-planner .
docker run --rm -p 8080:8080 -v exterior-data:/data exterior-planner
```

Open http://localhost:8080 — UI and `/api/health` should respond from one origin.

## CI suggestion

Run `pytest -q` and `npm run build` on every push. Optionally add `docker build` on main.