# Demo video script (5–8 minutes)

## Part A — User flow (on screen)

1. **Intro (15 s)**  
   “This is Exterior Planner: one photo in, marked regions, materials, preview, and a PDF cost report out.”

2. **Dashboard (30 s)**  
   Show version on health line. Click **Open sample house** (or create a new project and upload `sample_data/facade.jpg`).

3. **Regions (45 s)**  
   Point at wall, windows, door. Mention openings subtract from wall area. Zoom on mobile width if possible.

4. **Scale (30 s)**  
   Show reference line across the facade width (40 ft demo on sample). Read the perspective warning.

5. **Materials (40 s)**  
   Pick exterior paint; note demo INR rates. Create a second design with stone cladding; switch between designs.

6. **Preview (35 s)**  
   Create preview; drag before/after slider. Say “Conceptual preview — not for permits.” Mention AI only if you configured a key.

7. **Estimate (40 s)**  
   Calculate; show line items and category totals. Edit labour rate; totals refresh.

8. **PDF (25 s)**  
   Download PDF; flip to cost page; grand total matches the UI.

9. **Limitations (20 s)**  
   Single photo, not real auth, ephemeral storage on free hosts, demo rates.

## Part B — Code walkthrough (voice over slides or IDE)

1. **`backend/app/services/mask_service.py`** — openings and overlap rules.  
2. **`measurement_service.py`** — scale × pixels → sq ft / running ft.  
3. **`estimation_service.py`** — `Decimal` formulas from the spec.  
4. **`preview_service.py`** — OpenCV masks + luminance blend.  
5. **`routes/designs.py`** — assignments snapshot rates; estimate + report endpoints.  
6. **`frontend/src/pages/ProjectPage.jsx`** — step bar orchestrates the flow.  
7. **`Dockerfile`** — Node build → Python image → uvicorn serves API + static UI.

## Closing

- Repo path, how to run tests, and where `LIMITATIONS.md` lives.  
- “Phase 4 adds Docker, docs, and optional AI hook; measurements always use masks, never AI.”