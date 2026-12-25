# Tareeqa

Pakistan how-to guides, live at https://tareeqa.netlify.app

- Articles: `content/articles/*.md` (edit them from https://tareeqa.netlify.app/admin/)
- Build: `python3 build.py public` (Netlify runs this automatically)
- Thumbnails: `photos/<slug>.jpg`, alt text in `content/photos.yml`. They are 3D renders made with
  `tools/render/thumbnails.py` (needs `pip install bpy pillow cairosvg`, only when making new ones).
  An article without a picture gets a drawn one automatically.
- Static files (CSS, photo, Google verification): `static/`

## Admin panel (/admin)
Login uses our own GitHub OAuth functions (`netlify/functions/auth.js`, `callback.js`).
Netlify env vars needed: `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET`.
GitHub OAuth app callback URL: `https://tareeqa.netlify.app/api/callback`.
