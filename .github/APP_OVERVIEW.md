# MAD Social Media Agent – Detailed Overview

## What this application does

MAD (Mobilizing for Action & Design) Social Media Agent automates the end-to-end creation of social media posts for climate-focused initiatives:

- Generates high-quality captions and headlines using OpenAI
- Produces photorealistic images using Leonardo.AI with OpenAI-enhanced prompts
- Provides a simple Flask web UI to generate, preview, and approve posts
- Saves approved posts to a SQLite database with a visual history
- Optionally emails the generated post (headline, caption, hashtags, CTA, and image attachment)
- Can read a Google Sheets calendar to run scheduled generation

## Architecture at a glance

- Web/UI: Flask app (`app/web.py`) serving Jinja templates under `templates/` with static assets under `static/`
- Business logic: Modular Python files under `app/` (caption, image, notifier, db, logger, calendar)
- Persistence: SQLite (`mad_social.db`) with a `posts` table and JSON-parsed hashtags
- Assets: Generated images in `images/export/`, optional fallback pool in `images/pool/`
- Logs: Structured error logs and JSON history under `logs/`

```
app/
  ├─ web.py                 # Flask routes, forms, API endpoints
  ├─ main.py                # CLI entry (manual/scheduled runs)
  ├─ caption_generator.py   # OpenAI caption generation
  ├─ image_generator.py     # Leonardo.AI image generation + OpenAI prompt boosting
  ├─ database.py            # SQLite data access
  ├─ calendar_reader.py     # Google Sheets reader (optional)
  ├─ notifier.py            # SMTP email notifications
  ├─ logger.py              # Error logging
  ├─ config.py              # Env vars, dimensions, paths

templates/
  ├─ base.html              # Shared layout (navbar/footer)
  ├─ index.html             # Generator UI
  └─ history.html           # Saved history UI

static/
  ├─ css/styles.css         # Modernized styles
  └─ js/main.js             # Shared JS (progress + actions)

images/
  ├─ export/                # Generated images output
  └─ pool/                  # Fallback images pool

logs/
  ├─ log.txt                # Error logs (ERROR level only)
  └─ history.json           # Compact recent history (legacy/back-compat)

mad_social.db               # SQLite database file
```

## Data model (SQLite)

Table `posts`:
- id (INTEGER, PK)
- channel (TEXT)
- post_type (TEXT)
- topic (TEXT, nullable)
- headline (TEXT)
- caption (TEXT, nullable)
- hashtags (TEXT, JSON array string)
- cta (TEXT, nullable)
- image_filename (TEXT)
- image_path (TEXT)
- created_at (TIMESTAMP, default now)
- updated_at (TIMESTAMP)
- status (TEXT: saved | published | archived)

## Key flows

1) Web generation (index)
- User selects channel, type, optional topic
- Backend runs `app.main.run(..., send_email=False)`
- Returns image path + caption JSON for preview
- User can Save or Save & Email, which persists to DB and optionally emails

2) CLI/scheduled
- `python -m app.main --channel instagram --type post --topic "..."`
- Or `--scheduled` to pull row from Google Sheets via `calendar_reader.get_today_post()`

3) History
- `/history` renders recent posts with thumbnails, email and delete actions

## Environment variables

Required:
- OPENAI_API_KEY
- LEONARDO_API_KEY

Optional (email):
- EMAIL_SENDER, EMAIL_PASSWORD, EMAIL_RECIPIENT, SMTP_SERVER, SMTP_PORT

Optional (paths):
- IMAGE_POOL_PATH (default ./images/pool/)
- EXPORT_PATH (default ./images/export/)
- LOG_PATH (default ./logs/)
- FLASK_SECRET (session secret; dev default provided)

## Social image dimensions
Defined in `app/config.py` and mirrored in `static/js/main.js`. Uses platform/type-specific sizes with Leonardo.AI height limits (max ~1776px).

## Running locally

- Use Python 3.11+
- `pip install -r requirements.txt`
- Create `.env` with keys (see Environment variables)
- Start UI: `FLASK_APP=app/web.py flask run`

## Testing and troubleshooting

- If Leonardo fails or times out, the app falls back to a random image from `images/pool/`
- Errors are logged to `logs/log.txt`
- DB schema auto-initializes; delete `mad_social.db` to reset

## Notes on security

- Do not commit `.env` or credentials.json (Google service account)
- SMTP creds must be app passwords when using Gmail

## Future improvements

- Auth for admin-only actions
- Real-time generation status via websockets
- Carousel & video support
- Export packaging for social schedulers
