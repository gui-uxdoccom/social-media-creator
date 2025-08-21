import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
LEONARDO_API_KEY = os.getenv("LEONARDO_API_KEY")

# Folder paths (you can adjust these as needed)
IMAGE_POOL_PATH = os.getenv("IMAGE_POOL_PATH", "./images/pool/")
EXPORT_PATH = os.getenv("EXPORT_PATH", "./images/export/")
LOG_PATH = os.getenv("LOG_PATH", "./logs/")

# Fallback defaults
DEFAULT_IMAGE_WIDTH = 1080
DEFAULT_IMAGE_HEIGHT = 1080

# Default platforms supported
SUPPORTED_CHANNELS = ["instagram", "facebook", "tiktok", "twitter"]
SUPPORTED_TYPES = ["post", "story", "reel", "carousel", "video"]

# Social Media Image Dimensions (width x height in pixels)
# Based on 2024-2025 best practices and Leonardo.AI API limits (max height: 1776px)
SOCIAL_MEDIA_DIMENSIONS = {
    "instagram": {
        "post": (1080, 1080),        # Square format, most versatile
        "story": (1080, 1776),       # 9:16 aspect ratio (adjusted for Leonardo.AI limits)
        "reel": (1080, 1776),        # 9:16 aspect ratio (adjusted for Leonardo.AI limits)
        "carousel": (1080, 1350),    # 4:5 aspect ratio, works well for carousels
        "video": (1080, 1776)        # 9:16 aspect ratio (adjusted for Leonardo.AI limits)
    },
    "facebook": {
        "post": (1080, 1080),        # Square format works best
        "story": (1080, 1776),       # 9:16 aspect ratio (adjusted for Leonardo.AI limits)
        "reel": (1080, 1776),        # 9:16 aspect ratio (adjusted for Leonardo.AI limits)
        "carousel": (1080, 566),     # Landscape format for carousel
        "video": (1280, 720)         # 16:9 aspect ratio for video posts
    },
    "tiktok": {
        "post": (1080, 1776),        # Vertical 9:16 (adjusted for Leonardo.AI limits)
        "story": (1080, 1776),       # Same as regular posts (adjusted for Leonardo.AI limits)
        "reel": (1080, 1776),        # All video content 9:16 (adjusted for Leonardo.AI limits)
        "carousel": (1080, 1776),    # Carousel images still 9:16 (adjusted for Leonardo.AI limits)
        "video": (1080, 1776)        # Native video format 9:16 (adjusted for Leonardo.AI limits)
    },
    "twitter": {
        "post": (1280, 720),         # 16:9 landscape for best engagement
        "story": (1080, 1776),       # 9:16 for story-like content (adjusted for Leonardo.AI limits)
        "reel": (720, 1280),         # 9:16 vertical for video content
        "carousel": (1280, 720),     # Landscape for carousel
        "video": (1280, 720)         # 16:9 landscape for video posts
    }
}

def get_image_dimensions(channel: str, post_type: str) -> tuple:
    """
    Get the optimal image dimensions for a specific channel and post type.
    
    Args:
        channel: Social media platform (instagram, facebook, tiktok, twitter)
        post_type: Type of post (post, story, reel, carousel, video)
    
    Returns:
        tuple: (width, height) in pixels
    """
    channel = channel.lower()
    post_type = post_type.lower()
    
    if channel in SOCIAL_MEDIA_DIMENSIONS and post_type in SOCIAL_MEDIA_DIMENSIONS[channel]:
        return SOCIAL_MEDIA_DIMENSIONS[channel][post_type]
    
    # Fallback to default square format
    return (DEFAULT_IMAGE_WIDTH, DEFAULT_IMAGE_HEIGHT)

# Add optional validation for critical environment variables
if not OPENAI_API_KEY:
    raise EnvironmentError("Missing OPENAI_API_KEY in .env")

if not LEONARDO_API_KEY:
    raise EnvironmentError("Missing LEONARDO_API_KEY in .env")

# Optionally, create folders on app boot
for path in [IMAGE_POOL_PATH, EXPORT_PATH, LOG_PATH]:
    os.makedirs(path, exist_ok=True)
    print(f"[INFO] Ensured directory exists: {path}")
    