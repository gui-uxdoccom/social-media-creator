import argparse
from datetime import date, datetime
from app.caption_generator import generate_caption
from app.image_generator import generate_image_with_leonardo
from app.notifier import send_email_notification
from app.calendar_reader import get_today_post
from app.logger import log_error
from app import config

def run(channel: str, post_type: str, topic: str = None, send_email: bool = True):
    """
    Main content generation and delivery workflow.
    
    Args:
        channel: Social media platform
        post_type: Type of content (post, story, reel)
        topic: Topic for the content
        send_email: Whether to send email notification (default: True)
    """
    print(f"[INFO] MAD Agent: Generating {post_type.upper()} for {channel.upper()}")
    topic = topic or f"Climate action for {date.today().strftime('%B %d, %Y')}"

    try:
        # Generate text content
        caption_data = generate_caption(topic=topic, tone="hopeful", post_type=post_type, channel=channel)

        # Generate image with enhanced prompting and proper dimensions
        prompt = f"Visual for: {caption_data.get('headline') or topic}"
        width, height = config.get_image_dimensions(channel, post_type)
        image_path = generate_image_with_leonardo(
            prompt=prompt, 
            channel=channel, 
            post_type=post_type,
            width=width,
            height=height
        )

        # Optionally notify by email (only for scheduled/CLI runs, not web re-generation)
        if send_email:
            send_email_notification(caption_data, image_path, platform=channel, post_type=post_type)
            print(f"[SUCCESS] Generated and emailed post for {channel.title()} ({post_type})")
        else:
            print(f"[SUCCESS] Generated post for {channel.title()} ({post_type}) - No email sent")
            
        print(f"[INFO] Image saved at: {image_path}")
        print(f"[INFO] Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        return image_path, caption_data

    except Exception as e:
        error_msg = f"Failed to complete generation for {channel} {post_type}: {e}"
        log_error(error_msg, exception=e, module_name="main.run")
        print(f"[ERROR] {error_msg}")
        return None, None

def run_scheduled():
    """
    Pulls today’s post configuration from Google Sheets and runs generation.
    """
    post = get_today_post()
    if post:
        print(f"[INFO] Found scheduled post: {post}")
        return run(
            channel=post["Channel"],
            post_type=post["Type"],
            topic=post.get("Topic")
        )
    else:
        print("[INFO] No post scheduled for today.")
        return None, None

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="MAD Social Media Content Agent")
    parser.add_argument("--channel", choices=config.SUPPORTED_CHANNELS, help="Social media platform")
    parser.add_argument("--type", choices=config.SUPPORTED_TYPES, help="Content type (post, story, reel)")
    parser.add_argument("--topic", type=str, help="Optional topic for the post")
    parser.add_argument("--scheduled", action="store_true", help="Run post based on today's calendar entry")

    args = parser.parse_args()

    if args.scheduled:
        run_scheduled()
    elif args.channel and args.type:
        run(channel=args.channel, post_type=args.type, topic=args.topic)
    else:
        print("[ERROR] Either use --scheduled or provide --channel and --type")
        