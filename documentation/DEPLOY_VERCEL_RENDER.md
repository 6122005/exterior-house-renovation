# Deploy: Vercel (UI) + Render (API)

Split deploy keeps the free tiers usable: **React on Vercel**, **FastAPI on Render**.

## 1. GitHub

Push this repo to GitHub (private or public).

## 2. Render (backend)

1. [Render Dashboard](https://dashboard.render.com/) → **New** → **Blueprint** → connect the repo (uses root `render.yaml`).
   - Or **New Web Service** → Python, **Root directory** `backend`, **Build** `pip install -r requirements.txt`, **Start** `PYTHONPATH=. python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
2. Note the URL, e.g. `https://exterior-planner-api.onrender.com`.
3. **Health check:** `/api/health`.
4. **Storage:** Free tier disk is ephemeral — uploads reset on redeploy. Mount a disk (paid) or use Docker on Render with a volume (see main `README.md`).

## 3. Vercel (frontend)

1. [Vercel](https://vercel.com/) → **Add New Project** → import the GitHub repo.
2. **Root Directory:** `frontend`
3. **Framework:** Vite (auto-detected)
4. **Environment variable:**

   | Name | Value |
   |------|--------|
   | `VITE_API_URL` | `https://YOUR-RENDER-SERVICE.onrender.com` (no trailing slash) |

5. Deploy. Open the `.vercel.app` URL.

## 4. Verify

- Dashboard loads; **Open sample house** works (shared demo resets when Render restarts).
- Create a project and upload a photo (may be lost after Render redeploy on free tier).

## Alternative: one URL (Docker on Render only)

Use the repo `Dockerfile`, expose port 8080, mount `/data` — UI and API on one origin. Skip Vercel.