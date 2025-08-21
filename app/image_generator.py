import os
import random
import requests
import time
import openai
from datetime import datetime
from app import config
from app.logger import log_error

# Initialize OpenAI client
client = openai.OpenAI(api_key=config.OPENAI_API_KEY)

# Leonardo.AI specific prompt guidelines
LEONARDO_STYLE_GUIDELINES = """
For Leonardo.AI, create photorealistic images with:
- High detail and sharp focus
- Professional photography lighting
- Vibrant yet natural color grading
- Clean composition and excellent framing
- Avoid text, logos, watermarks, and artifacts
- Guidance scale between 7–10, inference steps 25–35
- Enable 'alchemy' for quality enhancement
- Use a high-resolution SDXL model (e.g., Kino XL, Phoenix)
- Set photoReal=True with photoRealVersion='v2'
"""

HEADERS = {
    "Authorization": f"Bearer {config.LEONARDO_API_KEY}",
    "Content-Type": "application/json"
}

def create_enhanced_prompt_with_openai(topic: str, channel: str = "instagram", post_type: str = "post") -> str:
    """
    Use OpenAI to create a detailed, optimized prompt for Leonardo.AI image generation.
    
    Args:
        topic: The topic/subject for the image
        channel: Social media channel (for context)
        post_type: Type of post (for context)
    
    Returns:
        str: Enhanced prompt optimized for Leonardo.AI
    """
    try:
        system_prompt = f"""You are an expert photographer and prompt engineer specializing in creating prompts for Leonardo.AI PhotoReal v2 image generation.

You are a digital content strategist for MAD Impact, a bold global climate foundation backing transformative climate tech and engaging the next generation through culture, music, and innovation.
Brand colors: #00DC9B (primary green), #008BDB (primary blue), #F1C453 (secondary yellow).

CRITICAL REQUIREMENTS FOR PHOTOREALISTIC IMAGES:
- Write prompts that sound like photography instructions, not AI art prompts
- Focus on REAL photography terms: camera settings, lighting conditions, composition
- Avoid any AI/digital art language (no "render", "digital art", "illustration")
- Use natural photography terminology: "natural lighting", "golden hour", "soft shadows"
- Specify real camera equipment: "shot with Canon 5D", "85mm lens", "shallow depth of field"
- Include realistic environmental details: "outdoor natural setting", "real location"
- Mention realistic textures: "natural skin texture", "fabric texture", "organic materials"

TECHNICAL SPECIFICATIONS:
- Photography style: Documentary, lifestyle, or stock photography
- Lighting: Natural light preferred (golden hour, soft daylight, window light)
- Composition: Professional framing, rule of thirds, balanced composition
- Quality: High resolution, sharp focus, professional quality
- Keep under 800 characters
- Target platform: {channel}

AVOID: Any mention of "AI", "generated", "digital", "render", "illustration", "artwork", "fantasy"

Return only the photographic prompt description."""

        user_prompt = f"""
Create a detailed photography prompt for the topic: "{topic}".
Target platform: {channel} ({post_type})

Write this as if you're briefing a professional photographer for a real photoshoot:

SUBJECT: {topic}
SETTING: Real-world location that fits the subject
LIGHTING: Natural lighting conditions (specify time of day, weather)
CAMERA: Professional camera settings and lens choice
COMPOSITION: Framing, angles, depth of field
MOOD: Natural, authentic atmosphere
STYLE: Documentary/lifestyle/stock photography approach

Example format: "Professional photograph of [subject] in [real setting], shot during [lighting condition] with [camera specs], featuring [composition details], capturing [authentic mood/moment]"

Focus on making this look like a real photograph, not generated content."""

        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=150,  # Increased for better prompt generation
            temperature=0.7
        )
        
        enhanced_prompt = response.choices[0].message.content.strip()
        
        # Leonardo.AI has a prompt limit, so truncate if necessary while preserving key elements
        if len(enhanced_prompt) > 1000:
            enhanced_prompt = enhanced_prompt[:950] + "..."
            print(f"[INFO] Prompt truncated to fit Leonardo.AI limits")
            
        print(f"[INFO] OpenAI enhanced prompt: {enhanced_prompt}")
        return enhanced_prompt
        
    except Exception as e:
        error_msg = f"Failed to create enhanced prompt with OpenAI: {e}"
        log_error(error_msg, exception=e, module_name="image_generator.create_enhanced_prompt_with_openai")
        print(f"[WARNING] OpenAI prompt enhancement failed, using basic prompt: {e}")
        
        # Fallback to a basic enhanced prompt
        return f"Professional photograph of {topic}, high quality, photorealistic, natural lighting, clean composition, modern style, suitable for social media"

def generate_image_with_leonardo(prompt: str, channel: str = "instagram", post_type: str = "post", width: int = config.DEFAULT_IMAGE_WIDTH, height: int = config.DEFAULT_IMAGE_HEIGHT) -> str:
    """
    Generates an image using Leonardo.Ai with OpenAI-enhanced prompts and returns the local path to the saved image.
    Falls back to a local pool if Leonardo fails.
    
    Args:
        prompt: The basic topic/subject for the image
        channel: Social media channel for context
        post_type: Type of post for context
        width: Image width in pixels
        height: Image height in pixels
    
    Returns:
        str: Local path to the generated image file
    """
    # Step 1: Enhance the prompt using OpenAI
    enhanced_prompt = create_enhanced_prompt_with_openai(prompt, channel, post_type)
    print(f"[INFO] Generating image with Leonardo.Ai using enhanced prompt")

    # Leonardo.AI payload configurations - optimized for realistic, non-AI looking images
    payloads_to_try = [
        {
            # Leonardo Kino XL - PhotoReal v2 with Alchemy (most realistic)
            "prompt": enhanced_prompt,
            "modelId": "aa77f04e-3eec-4034-9c07-d0f619684628",  # Leonardo Kino XL
            "width": width,
            "height": height,
            "num_images": 1,
            "photoReal": True,
            "photoRealVersion": "v2",
            "alchemy": True,
            "presetStyle": "STOCK_PHOTO",  # Most natural/realistic preset
            "contrast": 3.5,  # Medium contrast for natural look
            "guidance_scale": 7,  # Recommended default for best results
            "num_inference_steps": 30,
            "ultra": False,  # Disable ultra for more natural processing
            "enhancePrompt": False,  # Keep original prompt intact
            "negative_prompt": (
                "artificial, synthetic, fake, plastic, digital art, rendered, "
                "3d render, cgi, painting, illustration, cartoon, anime, "
                "oversaturated, unrealistic lighting, harsh shadows, "
                "watermark, logo, text, signature, low quality, blurry"
            )
        },
        {
            # Leonardo Vision XL - Alternative PhotoReal v2 model
            "prompt": enhanced_prompt,
            "modelId": "5c232a9e-9061-4777-980a-ddc8e65647c6",  # Leonardo Vision XL
            "width": width,
            "height": height,
            "num_images": 1,
            "photoReal": True,
            "photoRealVersion": "v2",
            "alchemy": True,
            "presetStyle": "CINEMATIC",  # Natural cinematic look
            "contrast": 3,  # Lower contrast for softer look
            "guidance_scale": 7,
            "num_inference_steps": 25,
            "enhancePrompt": False,
            "negative_prompt": (
                "artificial, synthetic, cgi, 3d render, digital art, "
                "painting, illustration, cartoon, oversaturated, "
                "watermark, logo, text, low quality"
            )
        },
        {
            # Leonardo Diffusion XL - PhotoReal v2 fallback
            "prompt": enhanced_prompt,
            "modelId": "1e60896f-3c26-4296-8ecc-53e2afecc132",  # Leonardo Diffusion XL
            "width": width,
            "height": height,
            "num_images": 1,
            "photoReal": True,
            "photoRealVersion": "v2",
            "alchemy": True,
            "presetStyle": "NEUTRAL",  # Most natural preset
            "contrast": 3,
            "guidance_scale": 7,
            "num_inference_steps": 25,
            "enhancePrompt": False,
            "negative_prompt": (
                "artificial, synthetic, fake, cgi, digital art, "
                "illustration, cartoon, watermark, logo, text"
            )
        },
        {
            # Minimal fallback configuration - basic realistic settings
            "prompt": enhanced_prompt,
            "modelId": "aa77f04e-3eec-4034-9c07-d0f619684628",  # Leonardo Kino XL
            "width": 1024,  # Standard size
            "height": 1024,
            "num_images": 1,
            "photoReal": True,
            "alchemy": True,
            "guidance_scale": 7,
            "negative_prompt": "artificial, synthetic, fake, cartoon, illustration"
        }
    ]

    generation_id = None
    
    try:
        for i, payload in enumerate(payloads_to_try):
            try:
                print(f"[DEBUG] Trying Leonardo.AI configuration {i+1}/{len(payloads_to_try)}")
                print(f"[DEBUG] Model: {payload.get('modelId')}, PhotoReal: {payload.get('photoReal', False)}")
                
                # Step 1: Submit generation request
                response = requests.post(
                    "https://cloud.leonardo.ai/api/rest/v1/generations",
                    json=payload,
                    headers=HEADERS,
                    timeout=15
                )
                
                print(f"[DEBUG] Leonardo API Response Status: {response.status_code}")
                
                if response.status_code == 200:
                    result = response.json()
                    generation_id = result.get("sdGenerationJob", {}).get("generationId")
                    if generation_id:
                        print(f"[INFO] Generation started with ID: {generation_id} using config {i+1}")
                        break
                    else:
                        print(f"[WARNING] No generation ID returned for config {i+1}")
                        print(f"[DEBUG] Response data: {result}")
                        continue
                elif response.status_code == 400:
                    error_data = response.json() if response.text else {}
                    print(f"[ERROR] Config {i+1} - Bad Request (400): {error_data}")
                    if i == len(payloads_to_try) - 1:
                        raise ValueError(f"All configurations failed. Last error: {error_data}")
                    continue
                elif response.status_code == 401:
                    print(f"[ERROR] Authentication failed - check Leonardo.AI API key")
                    raise ValueError("Leonardo.AI authentication failed")
                elif response.status_code == 403:
                    print(f"[ERROR] Access forbidden - check API permissions or credits")
                    raise ValueError("Leonardo.AI access forbidden")
                else:
                    print(f"[DEBUG] Config {i+1} failed with status {response.status_code}: {response.text}")
                    if i == len(payloads_to_try) - 1:  # Last attempt
                        response.raise_for_status()
                    continue
                    
            except Exception as e:
                print(f"[WARNING] Configuration {i+1} failed: {e}")
                if i == len(payloads_to_try) - 1:  # Last attempt
                    raise e
                continue
        
        if not generation_id:
            raise ValueError("All Leonardo.AI configurations failed")

        # Step 2: Poll for completion (Leonardo.Ai is async)
        max_attempts = 30  # 5 minutes max
        for attempt in range(max_attempts):
            time.sleep(10)  # Wait 10 seconds between polls
            
            try:
                status_response = requests.get(
                    f"https://cloud.leonardo.ai/api/rest/v1/generations/{generation_id}",
                    headers=HEADERS,
                    timeout=10
                )
                
                if status_response.status_code == 200:
                    status_data = status_response.json()
                    generations = status_data.get("generations_by_pk", {}).get("generated_images", [])
                    
                    if generations and len(generations) > 0:
                        image_url = generations[0].get("url")
                        if image_url:
                            # Download and save the image
                            image_data = requests.get(image_url, timeout=10).content
                            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
                            filename = f"leonardo_{timestamp}_{random.randint(1000, 9999)}.jpg"
                            output_path = os.path.join(config.EXPORT_PATH, filename)

                            os.makedirs(config.EXPORT_PATH, exist_ok=True)
                            with open(output_path, "wb") as f:
                                f.write(image_data)

                            print(f"[INFO] Image saved to: {output_path}")
                            return output_path
            except Exception as poll_e:
                print(f"[WARNING] Polling attempt {attempt + 1} failed: {poll_e}")
            
            print(f"[INFO] Generation in progress... (attempt {attempt + 1}/{max_attempts})")
        
        raise TimeoutError("Leonardo.Ai generation timed out after 5 minutes")

    except Exception as e:
        error_msg = f"Leonardo image generation failed for prompt '{enhanced_prompt[:50]}...': {e}"
        log_error(error_msg, exception=e, module_name="image_generator.generate_image_with_leonardo")
        print(f"[ERROR] Leonardo image generation failed: {e}")
        return use_random_image_from_pool()

def use_random_image_from_pool() -> str:
    """
    Fallback: Selects a random image from the local image pool.
    """
    try:
        pool_files = [
            f for f in os.listdir(config.IMAGE_POOL_PATH)
            if os.path.isfile(os.path.join(config.IMAGE_POOL_PATH, f))
        ]

        if not pool_files:
            raise FileNotFoundError("No fallback images found in pool directory.")

        selected = random.choice(pool_files)
        source_path = os.path.join(config.IMAGE_POOL_PATH, selected)
        dest_path = os.path.join(config.EXPORT_PATH, f"fallback_{selected}")

        os.makedirs(config.EXPORT_PATH, exist_ok=True)
        with open(source_path, "rb") as src, open(dest_path, "wb") as dst:
            dst.write(src.read())

        print(f"[INFO] Fallback image used: {dest_path}")
        return dest_path

    except Exception as e:
        error_msg = f"Image pool fallback failed: {e}"
        log_error(error_msg, exception=e, module_name="image_generator.use_random_image_from_pool")
        print(f"[ERROR] Image pool fallback also failed: {e}")
        return ""