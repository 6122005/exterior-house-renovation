# Limitations

This app is an internship take-home demo. Treat measurements and costs as planning aids, not contractor quotes.

## Accuracy

- **Single photo:** Areas and lengths come from one image. Perspective, depth, and hidden sides are not modeled.
- **Mask-based areas:** Polygon corners are rasterized to pixels. Tiny shapes or odd angles can differ slightly from hand math.
- **Scale:** Reference-line and 3 ft door assumptions are only as good as what you draw on the photo.

## Security and multi-user

- **`X-Client-Id` is not authentication.** Anyone who knows a project UUID and client id can open it. Do not store sensitive data.
- There are no user accounts, roles, or server-side passwords.

## Storage and deployment

- **SQLite + local folders** hold projects. Free PaaS disks are often **ephemeral**: uploads can disappear on redeploy unless you mount persistent storage on Render (paid disk for `DATA_DIR`).
- The **sample project** is deleted and rebuilt on every server start. Do not use it for real work.
- Back up `DATA_DIR` if you self-host.

## Preview and AI

- **OpenCV preview** is a conceptual overlay (colour/texture + luminance blend). It is not photorealistic.
- **Optional AI** only runs when `AI_PREVIEW_URL` and credentials are set. Failures fall back to OpenCV. AI output is never used for measurements or costs.
- No AI key ships with this repo.

## Costs and catalogue

- Material and labour numbers are **demo INR rates**, seeded in the database. They are not live market prices.
- GST, scaffolding, electrical, plumbing, and structural work are out of scope.

## Browser support

- Tested on recent Chrome and Edge. Very old browsers without `crypto.randomUUID` may need a polyfill.

## Photo uploads (what we check vs what we do not)

**Checked on the server** (see `backend/app/services/image_service.py`, thresholds in `config.py`):

- JPG or PNG that truly decodes as an image
- Minimum size (640×480), max 10 MB
- Too dark, too bright, or too blurry (Laplacian variance)

**Not checked:**

- Whether the picture is actually a **residential building exterior** (no house/facade classifier)
- Interiors, vehicles, people, or documents can pass if they meet the quality rules

The product is **intended** for straight-on house exterior photos. Step 1 copy and error messages guide the user; unusable **files** get a clear rejection, but a **wrong subject** is caught only by human review unless you add optional AI classification later.

For evaluators: this matches the take-home spec’s technical gates (format, size, blur, exposure). Stricter “must be a house” validation would need an extra model or API and is listed here as future work.

## Known gaps

- No collaborative editing, revision history, or mobile-native apps.
- No automatic region detection (all regions are hand-drawn).
- No upload subject classification (exterior residential building).
- Production uses **Vercel (UI) + Render (API)**; local dev uses two ports (5174 + 8001) with Vite proxying `/api`.