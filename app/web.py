from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory, jsonify
from app.main import run
from app.history import log_post, get_post_history
from app.database import save_post_to_db, get_posts_from_db, delete_post_from_db, get_post_by_id
from app.logger import log_error
from app.notifier import send_email_notification
from app import config
import os

# Configure Flask to look for templates and static files in the parent directory
app = Flask(__name__, 
            template_folder='../templates',
            static_folder='../static')
app.secret_key = os.getenv("FLASK_SECRET", "development-key")

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        channel = request.form.get("channel")
        post_type = request.form.get("post_type")
        topic = request.form.get("topic") or None

        try:
            # Call the content generation runner (without sending email for web re-generation)
            result = run(channel=channel, post_type=post_type, topic=topic, send_email=False)

            # Handle different return formats from run()
            if isinstance(result, tuple) and len(result) >= 2:
                image_path, caption_data = result[0], result[1]
            else:
                image_path = result
                caption_data = {}

            if not image_path:
                raise ValueError("No image was generated")

            image_filename = os.path.basename(image_path)

            return render_template("index.html",
                channels=config.SUPPORTED_CHANNELS,
                types=config.SUPPORTED_TYPES,
                image_filename=image_filename,
                preview_caption={
                    "headline": caption_data.get("headline", ""),
                    "caption": caption_data.get("caption", ""),
                    "hashtags": caption_data.get("hashtags", []),
                    "cta": caption_data.get("cta", "")
                },
                selected_channel=channel,
                selected_type=post_type,
                selected_topic=topic,
                history=get_posts_from_db(limit=5)
            )

        except Exception as e:
            flash(f"❌ Error during post creation: {e}", "danger")
            return redirect(url_for("index"))

    return render_template("index.html",
        channels=config.SUPPORTED_CHANNELS,
        types=config.SUPPORTED_TYPES,
        image_filename=None,
        preview_caption={},
        selected_channel=None,
        selected_type=None,
        selected_topic=None,
        history=get_posts_from_db(limit=5)
    )

@app.route("/save-post", methods=["POST"])
def save_post():
    # Get form data
    image = request.form.get("image")
    headline = request.form.get("headline")
    caption = request.form.get("caption", "")
    hashtags_str = request.form.get("hashtags", "")
    cta = request.form.get("cta", "")
    channel = request.form.get("channel")
    post_type = request.form.get("type")
    topic = request.form.get("topic", "")

    # Validate required fields
    if not all([image, headline, channel, post_type]):
        flash("⚠️ Missing required data — post not saved.", "warning")
        return redirect(url_for("index"))

    try:
        # Parse hashtags from string to list
        hashtags = []
        if hashtags_str:
            # Handle different hashtag formats
            hashtags = [tag.strip().replace('#', '') for tag in hashtags_str.replace(',', ' ').split() if tag.strip()]
            # Add # back to hashtags
            hashtags = [f"#{tag}" if not tag.startswith('#') else tag for tag in hashtags]

        # Get full image path
        image_path = os.path.join(config.EXPORT_PATH, image)
        
        # Save to database
        post_id = save_post_to_db(
            channel=channel,
            post_type=post_type,
            topic=topic,
            headline=headline,
            caption=caption,
            hashtags=hashtags,
            cta=cta,
            image_filename=image,
            image_path=image_path
        )
        
        # Also save to legacy JSON file for backward compatibility
        log_post(channel, post_type, image, headline)
        
        flash(f"✅ Post saved to database successfully! (ID: {post_id})", "success")
        
    except Exception as e:
        error_msg = f"Failed to save post to database: {e}"
        log_error(error_msg, exception=e, module_name="web.save_post")
        flash("❌ Error saving post to database. Please try again.", "danger")

    return redirect(url_for("index"))

@app.route("/generated/<filename>")
def generated_image(filename):
    import os
    # Use absolute path to ensure we can find the images
    export_path = os.path.abspath(config.EXPORT_PATH)
    return send_from_directory(export_path, filename)

@app.route("/history")
def view_history():
    """
    Display the post history from database.
    """
    posts = get_posts_from_db(limit=50)  # Get more posts from database
    return render_template("history.html", posts=posts)

@app.route("/delete-post/<int:post_id>", methods=["POST"])
def delete_post(post_id):
    """
    Delete a post from the database.
    """
    try:
        # Get post details for confirmation message
        post = get_post_by_id(post_id)
        if not post:
            flash("❌ Post not found.", "danger")
            return redirect(url_for("view_history"))
        
        # Delete the post
        success = delete_post_from_db(post_id)
        
        if success:
            flash(f"✅ Post '{post['headline']}' deleted successfully.", "success")
        else:
            flash("❌ Failed to delete post. Please try again.", "danger")
            
    except Exception as e:
        error_msg = f"Error deleting post {post_id}: {e}"
        log_error(error_msg, exception=e, module_name="web.delete_post")
        flash("❌ An error occurred while deleting the post.", "danger")
    
    return redirect(url_for("view_history"))

@app.route("/api/posts")
def api_posts():
    """
    API endpoint to get posts as JSON.
    """
    limit = request.args.get('limit', 10, type=int)
    channel = request.args.get('channel')
    status = request.args.get('status')
    
    posts = get_posts_from_db(limit=limit, channel=channel, status=status)
    return jsonify(posts)

@app.route("/save-and-email", methods=["POST"])
def save_and_email():
    """
    Save the post to database and send email notification.
    """
    # Get form data
    image = request.form.get("image")
    headline = request.form.get("headline")
    caption = request.form.get("caption", "")
    hashtags_str = request.form.get("hashtags", "")
    cta = request.form.get("cta", "")
    channel = request.form.get("channel")
    post_type = request.form.get("type")
    topic = request.form.get("topic", "")

    # Validate required fields
    if not all([image, headline, channel, post_type]):
        flash("⚠️ Missing required data — post not saved.", "warning")
        return redirect(url_for("index"))

    try:
        # Parse hashtags from string to list
        hashtags = []
        if hashtags_str:
            hashtags = [tag.strip().replace('#', '') for tag in hashtags_str.replace(',', ' ').split() if tag.strip()]
            hashtags = [f"#{tag}" if not tag.startswith('#') else tag for tag in hashtags]

        # Get full image path
        image_path = os.path.join(config.EXPORT_PATH, image)
        
        # Save to database
        post_id = save_post_to_db(
            channel=channel,
            post_type=post_type,
            topic=topic,
            headline=headline,
            caption=caption,
            hashtags=hashtags,
            cta=cta,
            image_filename=image,
            image_path=image_path
        )
        
        # Also save to legacy JSON file for backward compatibility
        log_post(channel, post_type, image, headline)
        
        # Send email notification
        caption_data = {
            "headline": headline,
            "caption": caption,
            "hashtags": hashtags,
            "cta": cta
        }
        send_email_notification(caption_data, image_path, platform=channel, post_type=post_type)
        
        flash(f"✅ Post saved to database and emailed successfully! (ID: {post_id})", "success")
        
    except Exception as e:
        error_msg = f"Failed to save and email post: {e}"
        log_error(error_msg, exception=e, module_name="web.save_and_email")
        flash("❌ Error saving and emailing post. Please try again.", "danger")

    return redirect(url_for("index"))

@app.route("/send-email/<int:post_id>", methods=["POST"])
def send_email_from_history(post_id):
    """
    Send email notification for an existing post from history.
    """
    try:
        # Get post details from database
        post = get_post_by_id(post_id)
        if not post:
            flash("❌ Post not found.", "danger")
            return redirect(url_for("view_history"))
        
        # Get full image path
        image_path = os.path.join(config.EXPORT_PATH, post['image_filename'])
        
        # Check if image file exists
        if not os.path.exists(image_path):
            flash(f"❌ Image file not found: {post['image_filename']}", "danger")
            return redirect(url_for("view_history"))
        
        # Prepare caption data for email
        caption_data = {
            "headline": post['headline'],
            "caption": post.get('caption', ''),
            "hashtags": post.get('hashtags', []),
            "cta": post.get('cta', '')
        }
        
        # Send email notification
        send_email_notification(
            caption_data, 
            image_path, 
            platform=post['channel'], 
            post_type=post['post_type']
        )
        
        flash(f"✅ Email sent successfully for post: {post['headline']}", "success")
        
    except Exception as e:
        error_msg = f"Failed to send email for post {post_id}: {e}"
        log_error(error_msg, exception=e, module_name="web.send_email_from_history")
        flash("❌ Error sending email. Please try again.", "danger")
    
    return redirect(url_for("view_history"))

@app.after_request
def add_header(response):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    return response


if __name__ == "__main__":
    # Allow running: python3 app/web.py
    host = os.getenv("FLASK_HOST", "127.0.0.1")
    port = int(os.getenv("FLASK_PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "1") in ("1", "true", "True")

    print(f"[INFO] Starting Flask server on http://{host}:{port} (debug={debug})")
    print("[INFO] Templates dir:", os.path.abspath(os.path.join(os.path.dirname(__file__), "../templates")))
    print("[INFO] Static dir:", os.path.abspath(os.path.join(os.path.dirname(__file__), "../static")))
    app.run(host=host, port=port, debug=debug)
