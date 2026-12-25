# Build: AI-Based Exterior House Renovation & Cost Estimation System

## Your role
You are a senior full-stack engineer. Build this complete, working application with me. It is an internship take-home assignment with a hard deadline of **28 December 2026, 10:00 AM**. I know basic CRUD only, so keep the code simple and readable.

## How to work
1. First save this whole prompt as `documentation/SPEC.md`. Re-read it before every phase.
2. Build ONE phase at a time. After each phase, run it, run the tests, fix errors, commit to Git, then STOP and wait for me to say "next".
3. After each phase, explain in simple English: what you built, which files matter, how data flows, how to test it, and 3 questions an interviewer may ask (with answers).
4. No fake buttons, placeholder functions or hardcoded results. If something cannot be done, tell me.
5. Check current official docs before using a library or external API. Pin dependency versions.
6. Never commit `.env` or API keys.
7. A complete simple workflow matters more than advanced AI.

## Tech stack
- Frontend: React + Vite + JavaScript, Tailwind CSS, React Router, react-konva, Axios
- Backend: Python, FastAPI, Pydantic, SQLAlchemy, SQLite
- Images: Pillow, opencv-python-headless, NumPy
- PDF: ReportLab
- Tests: pytest
- Deployment: one Docker service in which FastAPI serves the API and the built React app

## Structure
`frontend/src/{pages,components,services}`, `backend/app/{routes,services,models,schemas,utils}`, `backend/tests`, `sample_data`, `documentation`, `README.md`, `.env.example`, `Dockerfile`, `.gitignore`

Keep calculation logic in `backend/app/services`, never in UI components.

## User flow
Dashboard → Create project → Upload photo → Mark regions → Set scale → Choose materials → Preview → Estimate → Download PDF

## Features

### 1. Projects
- Create, list, open, rename and delete. Reopening restores image, regions, scale, designs and estimate.
- Use UUIDs. The browser creates a random client ID, sends it as `X-Client-Id`, and the backend filters every project request by it. Document that this separates users but is not real authentication.

### 2. Photo upload
- JPG/JPEG/PNG, max 10 MB, drag and drop, preview, replace.
- Verify the file really opens as an image. Apply EXIF rotation. Minimum 640×480. Resize the longest side to 2000 px for processing and keep the original.
- Reject too small, too dark, too bright or very blurry (variance of Laplacian) with clear messages. Keep thresholds in config.
- Replacing the photo clears regions and estimates after a confirmation.

### 3. Region editor (react-konva)
- Types: main_wall, balcony, pillar, parapet, gate, roof_edge, railing, window, door.
- Area types are polygons. Railing and roof_edge are polylines.
- Add, select, move points, delete, change type, label, confirm. Zoom to fit on small screens.
- Store coordinates in processed-image pixels, not screen pixels.
- Windows and doors are openings: subtract them from overlapping surfaces using masks.
- If two surfaces overlap, the one drawn later wins, so no pixel is counted twice.

### 4. Scale and measurement
- The user draws a reference line and enters its real length in feet. `scale = feet / pixels`.
- Polygon net area = net mask pixel count × scale². Polyline length = pixel length × scale.
- If the user has no measurement, they mark a door and use an assumed width of 3 ft, clearly labelled.
- Every area or length can be overridden manually (needed for pillar depth and angled walls).
- Label each value: "Manual", "Reference-based estimate" or "Assumption-based estimate".
- Show a warning that perspective and depth make single-photo measurements approximate.

### 5. Material catalogue (seed data, editable, filter by category)
These are demo rates in INR, not market quotations. Show that in the UI and PDF.

| Material | Unit | Material rate | Labour rate | Coverage | Wastage |
|---|---|---|---|---|---|
| Exterior paint (several colours) | litre | 350 | 20 per sq ft | 100 sq ft per litre, 2 coats | 10% |
| Stone cladding | sq ft | 180 | 50 per sq ft | 1 | 10% |
| Wall tiles (2×2 ft) | tile | 120 per sq ft | 40 per sq ft | 4 sq ft per tile | 10% |
| Texture finish | sq ft | 90 | 20 per sq ft | 1 | 10% |
| Decorative panels | sq ft | 250 | 60 per sq ft | 1 | 10% |
| Glass railing | running ft | 1200 | 200 per running ft | 1 | 0% |
| Metal railing | running ft | 700 | 150 per running ft | 1 | 0% |

Each has a description, colour or tileable texture, and allowed region types. Generate textures yourself with code so there are no licensing problems.

### 6. Designs and preview
- Assign a material to each region. Support multiple named designs per project (duplicate, switch, edit).
- Save a snapshot of rates, coverage and wastage with each assignment, so catalogue changes do not alter old estimates.
- Render on the backend with OpenCV: apply colour or texture only inside the mask, keep the original light and shadow (luminance blending), feather edges slightly, and never paint windows or doors.
- Draw railings as a styled band along the polyline.
- Pixels outside selected regions stay unchanged.
- Show a before/after slider. Label it "Conceptual preview".

### 7. Quantity and cost
Use `Decimal` for money.
- Paint: `area × coats / coverage × (1 + wastage)`, keep 2 decimals
- Tiles: `ceil(area / tile_area × (1 + wastage))`; round to 6 decimals before `ceil`; material cost = tiles × tile_area × rate
- Cladding, texture, panels: `area × (1 + wastage)`
- Railing: `length × (1 + wastage)`
- Material cost = quantity × rate (tiles as above)
- Labour cost = net area or length (without wastage) × labour rate
- Show totals per region, per category and grand total
- The user can edit material rate, labour rate, coverage, wastage and coats; totals recalculate.
- Reject zero or negative dimensions and coverage, and negative rates.

### 8. PDF report
Pages: (1) project info and original photo, (2) redesigned photo and materials, (3) areas and quantities, (4) cost breakdown, (5) assumptions and limitations. Use a font that shows the ₹ symbol, such as DejaVu Sans, bundled with the app. Numbers must match the UI exactly.

## API
- `GET/POST /api/projects`, `GET/PUT/DELETE /api/projects/{id}`
- `POST /api/projects/{id}/image`
- `GET/POST /api/projects/{id}/regions`, `PUT/DELETE /api/projects/{id}/regions/{rid}`
- `PUT /api/projects/{id}/scale`
- `GET /api/materials`, `PUT /api/materials/{mid}`
- `GET/POST /api/projects/{id}/designs`, `PUT /api/projects/{id}/designs/{did}/assignments`
- `POST /api/projects/{id}/designs/{did}/redesign`
- `POST /api/projects/{id}/designs/{did}/estimate`
- `GET /api/projects/{id}/designs/{did}/report`

## UI
Clean, responsive, usable by a non-technical homeowner. Step progress bar, short instructions on each screen, loading and error states, empty states.

## Required tests
- Net wall area: 20×10 − 20 − 21 = 159 sq ft
- Paint: 200 sq ft, coverage 100, 2 coats, 10% wastage = 4.4 litres
- Tiles: 100 sq ft, 4 sq ft tile, 10% wastage = 28 tiles
- Cost: 10 units × 200 + 100 sq ft × 30 = 5000
- Invalid uploads are rejected; one client cannot open another client's project

## Phases (exactly 4)

### Phase 1: Setup, projects, upload and region editor
Sections 1-3. Setup, structure, health check, frontend-backend connection, projects, photo upload with validation, region editor.
Done when: I can upload a photo, mark regions, reload the page and see them again.

### Phase 2: Measurement, materials and preview
Sections 4-6. Scale and measurements, material catalogue, designs, preview and before/after slider.
Done when: I can set the scale, apply different materials and see the redesigned photo.

### Phase 3: Estimation and PDF report
Sections 7-8. Quantity and cost engine, editable rates, PDF report, all required tests.
Done when: all tests pass and the PDF numbers match the UI.

### Phase 4: Polish, deployment and documentation
Error handling, UI polish, full end-to-end test, deployment and documentation (below).
Done when: the whole flow works on the live URL.
Only if everything works: add optional AI. Use a provider interface for an image-editing API for a more realistic preview, with the key in `.env`. Fall back to the overlay if there is no key or the call fails. Never use AI output for measurements.

## Deployment and documentation
- Deploy to a public live URL. Tell me the exact steps.
- Warn me if the host's free storage is temporary, and either use persistent storage or write it under limitations. Include a sample project that is re-created on startup.
- README: introduction, features, stack, architecture diagram (Mermaid), user workflow diagram, setup, API list, estimation method, AI usage, assumptions, limitations, future work, screenshots.
- Also create `documentation/LIMITATIONS.md`, `documentation/TESTING.md`, and a demo video script covering the full flow plus a code walkthrough.
- Be honest about what is incomplete and whether AI is used.

Start with Phase 1 only.

create  a new folder in desktop for this project as well
