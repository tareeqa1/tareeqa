# Tareeqa

Pakistan how-to guides, live at https://tareeqa.netlify.app

- Articles: `content/articles/*.md` (edit them from https://tareeqa.netlify.app/admin/)
- Build: `python3 build.py public` (Netlify runs this automatically)
- Static files (CSS, photo, Google verification): `static/`

## Admin panel (/admin)
Login uses our own GitHub OAuth functions (`netlify/functions/auth.js`, `callback.js`).
Netlify env vars needed: `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET`.
GitHub OAuth app callback URL: `https://tareeqa.netlify.app/api/callback`.
