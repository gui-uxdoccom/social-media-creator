import openai
import json
from app import config
from app.logger import log_error

# Initialize OpenAI client (new format for openai>=1.0.0)
client = openai.OpenAI(api_key=config.OPENAI_API_KEY)

def generate_caption(topic: str, tone: str = "inspiring", post_type: str = "post", channel: str = "instagram") -> dict:
    """
    Generate a social media caption using OpenAI's GPT model, returned as structured JSON.

    Returns:
        dict: {
            "headline": str,
            "caption": str,
            "hashtags": list,
            "cta": str
        }
    """
    
    # Enhanced system prompt with detailed instructions
    system_prompt = f"""You are an expert social media strategist and copywriter specializing in climate action and sustainability content.

Your expertise includes:
- Creating compelling, authentic content that drives engagement
- Understanding platform-specific best practices for {channel.title()}
- Crafting messages that inspire action without being preachy
- Using psychology-driven copywriting techniques
- Building community and encouraging meaningful conversations

Platform Guidelines for {channel.title()}:
- Instagram: Visual storytelling, authentic voice, 2-3 sentences + engaging question
- LinkedIn: Professional tone, industry insights, thought leadership
- Facebook: Community-focused, conversational, story-driven
- Twitter: Concise, impactful, trending topics integration

Content Strategy:
- Lead with emotion, support with facts
- Use storytelling to make complex topics accessible  
- Include specific, actionable advice when possible
- Create content that people want to share
- Balance hope with urgency appropriately"""

    # Detailed user prompt with specific requirements
    user_prompt = f"""Create a {tone} {post_type} for {channel.title()} about: "{topic}"

    You are a digital content strategist for MAD Impact, a bold global climate foundation backing transformative climate tech and engaging the next generation through culture, music, and innovation.

    Your task is to generate a JSON object with the following exact keys:

    1. "headline":
    - Write a bold, curiosity-driven headline (8–12 words) that emotionally hooks the audience
    - Be authentic, not clickbait
    - Use power words that connect with impact, urgency, or innovation

    2. "caption":
    - Write a compelling caption (150–300 words for Instagram, adapt if platform changes)
    - Start with a relatable or emotionally charged hook
    - Include 2–3 key insights, facts, or story points (in simple, powerful language)
    - Use storytelling elements or real-world examples when possible
    - Include cultural relevance, youth language, or climate urgency
    - Format with line breaks for readability
    - Use emoji sparingly for visual rhythm
    - End with an open-ended question to drive engagement

    3. "hashtags":
    - Include 8–12 hashtags
    - Always include: #MADImpact and #ClimateTech
    - Add:
    – 2–3 broad tags (e.g. #sustainability, #climateaction)
    – 3–4 niche tags (e.g. #carboncapture, #greenstartups)
    – 2–3 community or lifestyle tags (e.g. #ecowarrior, #greenliving)
    – 1–2 seasonal or trending tags (if relevant)

    4. "cta":
    - Write a direct, motivating call to action (1–2 sentences)
    - Be conversational and purpose-driven
    - Examples: “Tag a friend who needs to see this,” “Try it this week and tell us what changed,” “Drop your thoughts below”

    Tone of voice: Bold, fresh, forward-thinking. Not corporate. Not preachy. Write as if you’re part of the movement.

    Audience: Global youth, creators, climate-conscious communities, and future-forward thinkers.

    Output must be valid JSON only."""

    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,  # Slightly lower for more consistent quality
            max_tokens=800    # Increased significantly for detailed content
        )

        text = response.choices[0].message.content.strip()
        
        # Clean up potential markdown formatting
        if text.startswith("```json"):
            text = text.replace("```json", "").replace("```", "").strip()

        # Parse and validate structured JSON response
        parsed = json.loads(text)

        # Validate required fields and provide defaults if needed
        result = {
            "headline": parsed.get("headline", f"Discover the Power of {topic.title()}"),
            "caption": parsed.get("caption", f"Let's talk about {topic} and how it can make a real difference..."),
            "hashtags": parsed.get("hashtags", ["#sustainability", "#climateaction", "#ecofriendly"]),
            "cta": parsed.get("cta", "What are your thoughts? Share in the comments below!")
        }
        
        # Ensure hashtags is a list
        if isinstance(result["hashtags"], str):
            result["hashtags"] = [tag.strip() for tag in result["hashtags"].split(",")]
        
        return result

    except json.JSONDecodeError as e:
        error_msg = f"Failed to parse JSON response for topic '{topic}': {e}"
        log_error(error_msg, exception=e, module_name="caption_generator.generate_caption")
        print(f"[ERROR] {error_msg}")
        
        # Fallback to basic structured response
        return {
            "headline": f"The Future of {topic.title()}",
            "caption": f"Let's explore {topic} and its impact on our sustainable future. Every small action contributes to meaningful change.",
            "hashtags": ["#sustainability", "#climateaction", "#ecofriendly", "#greenfuture"],
            "cta": "What steps are you taking? Share your journey in the comments!"
        }
        
    except Exception as e:
        error_msg = f"Failed to generate caption for topic '{topic}': {e}"
        log_error(error_msg, exception=e, module_name="caption_generator.generate_caption")
        print(f"[ERROR] {error_msg}")
        return {
            "headline": f"Exploring {topic.title()}",
            "caption": f"Join the conversation about {topic} and sustainable living.",
            "hashtags": ["#sustainability", "#climateaction"],
            "cta": "Share your thoughts below!"
        }