import os
import smtplib
from email.message import EmailMessage
import mimetypes
from app import config

EMAIL_SENDER = os.getenv("EMAIL_SENDER")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
EMAIL_RECIPIENT = os.getenv("EMAIL_RECIPIENT")
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))

def send_email_notification(caption_data: dict, image_path: str, platform: str, post_type: str):
    subject = f"New {post_type.title()} for {platform.title()} - MAD Impact"
    headline = caption_data.get("headline", "")
    caption = caption_data.get("caption", "")
    hashtags = " ".join(caption_data.get("hashtags", []))
    cta = caption_data.get("cta", "")

    body = f"""
✅ New post ready for {platform.title()} ({post_type.title()})

📝 Headline: {headline}

📣 Caption:
{caption}

🏷️ Hashtags:
{hashtags}

🔗 CTA:
{cta}

📷 Image attached: {os.path.basename(image_path)}
"""

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = EMAIL_SENDER
    msg["To"] = EMAIL_RECIPIENT
    msg.set_content(body)

    # Attach image with MIME type detection
    try:
        mime_type, _ = mimetypes.guess_type(image_path)
        maintype, subtype = mime_type.split("/") if mime_type else ("image", "jpeg")

        with open(image_path, "rb") as f:
            img_data = f.read()
            img_name = os.path.basename(image_path)
            msg.add_attachment(img_data, maintype=maintype, subtype=subtype, filename=img_name)

    except Exception as e:
        print(f"[ERROR] Unable to attach image: {e}")

    # Send email
    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as smtp:
            smtp.starttls()
            smtp.login(EMAIL_SENDER, EMAIL_PASSWORD)
            smtp.send_message(msg)
        print("[INFO] Email sent successfully.")
    except Exception as e:
        print(f"[ERROR] Failed to send email: {e}")
