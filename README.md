# 🌍 MAD Social Media Agent

**MAD (Mobilizing for Action & Design)** is a solo-friendly, AI-powered automation tool built to help climate-focused creators, activists, and designers produce high-impact social media content — at scale, with speed, and without burnout.

This app automates the creation of daily posts using **OpenAI**, **Leonardo.Ai**, and a visual approval interface built with **Flask**.

---

## ⚡ What It Does

- 📝 **Generates Captions**: Uses GPT-4 to generate headlines, captions, hashtags, and CTAs based on a topic, platform, and tone.
- 🎨 **Creates Images**: Uses Leonardo.Ai to create custom images based on the caption content.
- 📧 **Notifies by Email**: Sends the image and caption to your inbox for approval.
- 🌐 **Web UI**: Lets you preview, approve, or re-generate content visually.
- 📚 **Saves History**: Stores only *approved posts* in a local `history.json`.
- 📅 **Integrates with Google Sheets**: Supports 30-day content calendars for scheduled generation.
- 🧠 **GitHub Copilot-Aware**: Includes context-rich prompts for better autocomplete and AI-assisted coding.

---

## 🛠 Tech Stack

| Feature | Tool |
|--------|------|
| AI Text | `OpenAI GPT-4` via API |
| AI Image | `Leonardo.Ai` |
| Web UI | `Flask` + `Bootstrap 5` |
| Scheduling | CLI + Optional `cron` or `APScheduler` |
| Calendar | `Google Sheets API` via `gspread` |
| Image Generation | `Pillow` |
| Environment Config | `python-dotenv` |

---

## 🚀 Quick Setup

### 1. Clone the repository

TBD

app/
├── web.py              # Flask UI
├── main.py             # CLI and scheduler entry point
├── caption_generator.py
├── image_generator.py
├── notifier.py
├── history.py
├── calendar_reader.py
├── templates/
│   ├── index.html
│   └── history.html
├── static/
│   └── css/
│       └── styles.css
.env
requirements.txt
credentials.json


---

## How to run the project

cd path/to/your/mad-social-agent

## 📦 2. (Recommended) Create and activate a virtual environment

### macOS/Linux
python3 -m venv .venv
source .venv/bin/activate

### Windows (CMD)
python -m venv .venv
.venv\Scripts\activate

### Windows (PowerShell)
.venv\Scripts\Activate.ps1


## 📥 3. Install project dependencies

pip install -r requirements.txt



## 🔐 4. Create a .env file

FLASK_SECRET=your-flask-secret-key
OPENAI_API_KEY=your-openai-key
LEONARDO_API_KEY=your-leonardo-api-key



## ⚙️ 5. Export environment variables (if not using .env for these)

Use this only if you're not putting FLASK_APP and FLASK_ENV in .env.

### macOS/Linux
export FLASK_APP=app/web.py
export FLASK_ENV=development

### Windows CMD
set FLASK_APP=app/web.py
set FLASK_ENV=development

### Windows PowerShell
$env:FLASK_APP = "app/web.py"
$env:FLASK_ENV = "development"



## 🚀 6. Run the app

With environment properly set up, run it on the main folder (not under /app):

flask run


---

Built with 💚 by [Your Name or MAD Team]
Let’s scale climate communication, one post at a time.