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

- **SQLite + local folders** hold projects. Free PaaS disks are often **ephemeral**: uploads can disappear on redeploy unless you mount persistent storage (`DATA_DIR` volume in Docker).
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

## Known gaps

- No collaborative editing, revision history, or mobile-native apps.
- No automatic region detection (all regions are hand-drawn).
- Docker serves the UI and API together; local dev still uses two ports (5174 + 8001).