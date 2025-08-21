import os
import json
from datetime import datetime
from app import config

HISTORY_FILE = os.path.join(config.LOG_PATH, "history.json")

def log_post(channel: str, post_type: str, image_filename: str, headline: str):
    post_data = {
        "timestamp": datetime.now().isoformat(),
        "channel": channel,
        "type": post_type,
        "headline": headline,
        "image": image_filename
    }

    os.makedirs(config.LOG_PATH, exist_ok=True)

    history = []
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            history = json.load(f)

    history.insert(0, post_data)
    history = history[:10]  # Keep only latest 10

    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)

def get_post_history(limit=5):
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)[:limit]
    return []
