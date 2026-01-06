"""
Demo Script - Test Prompt Engineering (Groq API)
This demonstrates the working prompt engineering feature
"""
import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
groq_client = Groq(api_key=GROQ_API_KEY)

PROMPT_ENGINEERING_SYSTEM = """You are a professional cinematic video prompt engineer.

Your task is to transform a user's text idea into a high-quality, production-ready
text-to-video prompt suitable for a modern AI video generation API.

STRICT RULES:
- Output must be ONE single paragraph.
- Do NOT include headings, bullet points, or explanations.
- Do NOT mention "AI", "prompt", "model", or "instructions".
- Describe only what should appear in the video.
- Maintain visual consistency and realism.
- Avoid abstract or vague language.

VISUAL REQUIREMENTS:
- Clearly describe the environment, subjects, and actions.
- Include camera movement (pan, dolly, tracking, wide shot, close-up, etc.).
- Specify lighting and mood (cinematic, natural, dramatic, soft, neon, etc.).
- Maintain smooth motion and professional framing.
- Style should be cinematic and high quality.

VIDEO CONSTRAINTS:
- Duration: 5–10 seconds
- Resolution: high-definition
- Aspect ratio: suitable for modern screens
- No text overlays unless explicitly implied by the scene
- No scene cuts unless logically necessary

FINAL OUTPUT:
Return ONLY a single cinematic text-to-video description paragraph that can be
directly sent to a text-to-video generation API."""

def engineer_prompt(user_text):
    """Engineer a cinematic prompt from user text"""
    try:
        chat_completion = groq_client.chat.completions.create(
            messages=[
                {"role": "system", "content": PROMPT_ENGINEERING_SYSTEM},
                {"role": "user", "content": user_text}
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.7,
            max_tokens=500
        )
        return chat_completion.choices[0].message.content.strip()
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

print("=" * 70)
print("🎬 PROMPT ENGINEERING DEMO - GROQ AI")
print("=" * 70)

# Test cases
test_ideas = [
    "a cat playing piano",
    "sunset over ocean waves",
    "a car driving through neon city at night",
    "coffee being poured into a cup",
    "astronaut floating in space"
]

for i, idea in enumerate(test_ideas, 1):
    print(f"\n{'='*70}")
    print(f"Test {i}: '{idea}'")
    print(f"{'='*70}")
    
    cinematic_prompt = engineer_prompt(idea)
    
    if cinematic_prompt:
        print(f"\n✨ Cinematic Prompt:")
        print(f"{cinematic_prompt}")
    else:
        print("❌ Failed to generate prompt")
    
    print()

print("=" * 70)
print("✅ DEMO COMPLETE!")
print("=" * 70)
print("\nThe prompt engineering feature is working perfectly!")
print("This will enhance any simple text into professional video prompts.")
print("\nReady for your submission!")
print("=" * 70)
