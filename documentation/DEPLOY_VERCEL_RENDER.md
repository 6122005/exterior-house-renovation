# Deploy: Vercel (UI) + Render (API)

Split deploy: **React on Vercel**, **FastAPI on Render**.

## Environment files (no secrets in git)

| Where | File | Required? |
|--------|------|-----------|
| Your PC (optional) | Copy root `.env.example` → `.env` | **No** — defaults work for dev |
| Your PC (optional) | `frontend/.env.example` → `frontend/.env.local` | **No** — only if testing against a remote API |
| **Render** | Dashboard → Environment variables | **CORS** recommended; rest has defaults |
| **Vercel** | Dashboard → **`VITE_API_URL`** | **Yes** (your Render API URL) |

Never commit `.env` or API keys. Root `.env` is gitignored.

## 1. GitHub

Push this repo to GitHub (private or public).

## 2. Render (backend)

1. [Render Dashboard](https://dashboard.render.com/) → **New** → **Web Service** → connect the GitHub repo.
2. Settings:

   | Field | Value |
   |--------|--------|
   | **Root directory** | `backend` |
   | **Runtime** | Python 3 (pinned via `backend/.python-version` → **3.12.8**; avoids Render’s default 3.14) |
   | **Build command** | `pip install -r requirements.txt` |
   | **Start command** | `PYTHONPATH=. python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
   | **Health check path** | `/api/health` |

3. **Environment variables** (optional but recommended):

   | Key | Value |
   |-----|--------|
   | `DATA_DIR` | `/opt/render/project/src/backend/data` (default is fine) |
   | `SEED_SAMPLE_PROJECT` | `true` |
   | `CORS_ALLOW_ORIGIN_REGEX` | `https://.*` (allows your Vercel `.vercel.app` URL) |

4. Deploy and copy the service URL, e.g. `https://exterior-planner-api.onrender.com`.

**Storage:** Free tier disk is ephemeral — uploads may reset on redeploy unless you add a paid persistent disk.

## 3. Vercel (frontend)

1. [Vercel](https://vercel.com/) → **Add New Project** → import the GitHub repo.
2. **Root Directory:** `frontend`
3. **Framework:** Vite (auto-detected)
4. **Environment variable:**

   | Name | Value |
   |------|--------|
   | `VITE_API_URL` | Your Render URL (no trailing slash) |

5. Deploy and open the `.vercel.app` URL.

## 4. Verify

- Dashboard loads; **Open sample house** works (sample resets when Render restarts).
- Create a project and upload a photo (your uploads may be lost after Render redeploy on free tier).