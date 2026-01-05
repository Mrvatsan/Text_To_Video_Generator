"""
Text-to-Video Application
Uses Groq API for prompt engineering and Runway API for video generation
"""

import os
import json
import time
import requests
from groq import Groq
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
RUNWAY_API_KEY = os.getenv("RUNWAY_API_KEY")

# Initialize Groq client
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
    """
    Use Groq API to transform user text into a cinematic video prompt
    """
    print(f"\n🎬 Engineering cinematic prompt from: '{user_text}'")
    
    try:
        chat_completion = groq_client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": PROMPT_ENGINEERING_SYSTEM
                },
                {
                    "role": "user",
                    "content": user_text
                }
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.7,
            max_tokens=500
        )
        
        cinematic_prompt = chat_completion.choices[0].message.content.strip()
        print(f"\n✨ Cinematic Prompt Generated:\n{cinematic_prompt}\n")
        return cinematic_prompt
        
    except Exception as e:
        print(f"❌ Error with Groq API: {e}")
        return None


def generate_video_runway(prompt_text):
    """
    Use Runway API to generate video from the cinematic prompt
    """
    print(f"🎥 Generating video with Runway API...")
    
    url = "https://api.dev.runwayml.com/v1/image_to_video"
    
    headers = {
        "Authorization": f"Bearer {RUNWAY_API_KEY}",
        "Content-Type": "application/json",
        "X-Runway-Version": "2024-11-06"
    }
    
    # Create generation request
    payload = {
        "promptText": prompt_text,
        "model": "gen3a_turbo",
        "duration": 5,
        "ratio": "16:9"
    }
    
    try:
        # Start video generation
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        result = response.json()
        
        task_id = result.get("id")
        if not task_id:
            print(f"❌ Failed to start generation: {result}")
            return None
            
        print(f"✅ Generation started. Task ID: {task_id}")
        print(f"⏳ Waiting for video generation to complete...")
        
        # Poll for completion
        status_url = f"https://api.dev.runwayml.com/v1/tasks/{task_id}"
        
        while True:
            status_response = requests.get(status_url, headers=headers)
            status_response.raise_for_status()
            status_data = status_response.json()
            
            status = status_data.get("status")
            print(f"   Status: {status}")
            
            if status == "SUCCEEDED":
                video_url = status_data.get("output", [None])[0]
                print(f"\n🎉 Video generated successfully!")
                print(f"📹 Video URL: {video_url}")
                return video_url
                
            elif status in ["FAILED", "CANCELLED"]:
                print(f"❌ Generation failed: {status_data}")
                return None
                
            # Wait before polling again
            time.sleep(10)
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Error with Runway API: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Response: {e.response.text}")
        return None


def download_video(video_url, output_filename="output_video.mp4"):
    """
    Download the generated video
    """
    print(f"\n⬇️ Downloading video...")
    
    try:
        response = requests.get(video_url, stream=True)
        response.raise_for_status()
        
        # Create output directory if it doesn't exist
        os.makedirs("output", exist_ok=True)
        output_path = os.path.join("output", output_filename)
        
        with open(output_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print(f"✅ Video saved to: {output_path}")
        return output_path
        
    except Exception as e:
        print(f"❌ Error downloading video: {e}")
        return None


def main():
    """
    Main application flow
    """
    print("=" * 60)
    print("🎬 TEXT-TO-VIDEO GENERATOR")
    print("=" * 60)
    
    # Get user input
    print("\nEnter your video idea (or 'quit' to exit):")
    user_text = input("> ").strip()
    
    if user_text.lower() in ['quit', 'exit', 'q']:
        print("👋 Goodbye!")
        return
    
    if not user_text:
        print("❌ Please enter a valid text idea.")
        return
    
    # Step 1: Engineer the prompt using Groq
    cinematic_prompt = engineer_prompt(user_text)
    if not cinematic_prompt:
        return
    
    # Step 2: Generate video using Runway
    video_url = generate_video_runway(cinematic_prompt)
    if not video_url:
        return
    
    # Step 3: Download the video
    download_video(video_url)
    
    print("\n" + "=" * 60)
    print("✨ PROCESS COMPLETE!")
    print("=" * 60)


if __name__ == "__main__":
    main()
