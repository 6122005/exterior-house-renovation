# Demo video script (5–8 minutes, English)

## Part A — User flow (on screen)

1. **Intro**  
   “Exterior Planner: upload one house photo, mark regions, set scale, pick materials, preview the outside, and download a PDF cost report.”

2. **Upload**  
   Use `sample_data/facade.jpg` or your own exterior photo.

3. **Mark regions**  
   Main wall first (confirmed), then windows and doors as openings. Mention **net area** (wall minus openings).

4. **Scale**  
   Reference line with a real length in feet, or 3 ft door width.

5. **Materials**  
   Create a design; assign paint/material **per region** from the dropdowns (not by clicking catalogue cards alone).

6. **Preview**  
   Before/after slider. Say it is a **conceptual** preview, not a permit drawing.

7. **Estimate & PDF**  
   Calculate estimate; show ₹ totals; download PDF and confirm numbers match the UI.

## Part B — Code walkthrough (optional voice-over)

1. `backend/app/services/mask_service.py` — openings and overlap rules  
2. `measurement_service.py` — scale × pixels → sq ft  
3. `estimation_service.py` — `Decimal` formulas  
4. `preview_service.py` — OpenCV overlay  
5. `frontend/src/pages/ProjectPage.jsx` — step workflow  
6. Deploy: **Vercel** (UI) + **Render** (API) — see `DEPLOY_VERCEL_RENDER.md`

## Closing line

“Measurements come from hand-drawn masks on one photo; costs use demo INR rates for the assignment, not live market prices.”