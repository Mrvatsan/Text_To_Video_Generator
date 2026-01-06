"""
Enhanced Text-to-Video Web Application
Uses Groq API for prompt engineering and Replicate API for video generation
Reliable video generation
"""

import os
import json
import time
import uuid
import requests
from flask import Flask, render_template, request, jsonify, send_file, send_from_directory
from groq import Groq
from dotenv import load_dotenv
from threading import Thread

# Load environment variables
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
REPLICATE_API_TOKEN = os.getenv("REPLICATE_API_TOKEN", "")

# Initialize Flask app
app = Flask(__name__)

# Initialize Groq client
groq_client = Groq(api_key=GROQ_API_KEY)

# Store generation status
generations = {}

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
        return cinematic_prompt
        
    except Exception as e:
        print(f"Error with Groq API: {e}")
        return None


def generate_video_huggingface(prompt_text, generation_id):
    """
    Generate video using Replicate API or demo mode
    """
    try:
        print(f"Starting video generation for {generation_id}...")
        print(f"Prompt: {prompt_text}")
        
        generations[generation_id]["status"] = "generating"
        
        if REPLICATE_API_TOKEN:
            # Use Replicate API
            print("Using Replicate API for video generation...")
            
            response = requests.post(
                "https://api.replicate.com/v1/predictions",
                headers={
                    "Authorization": f"Token {REPLICATE_API_TOKEN}",
                    "Content-Type": "application/json"
                },
                json={
                    "version": "anotherjesse/zeroscope-v2-xl:9f747673945c62801b13b84701c783929c0ee784e4748ec062204894dda1a351",
                    "input": {
                        "prompt": prompt_text,
                        "num_frames": 24,
                        "num_inference_steps": 25
                    }
                }
            )
            
            if response.status_code != 201:
                raise Exception(f"Replicate API error: {response.text}")
            
            prediction = response.json()
            prediction_id = prediction["id"]
            
            # Poll for completion
            max_polls = 60
            for poll in range(max_polls):
                time.sleep(5)
                
                status_response = requests.get(
                    f"https://api.replicate.com/v1/predictions/{prediction_id}",
                    headers={"Authorization": f"Token {REPLICATE_API_TOKEN}"}
                )
                
                result = status_response.json()
                status = result["status"]
                
                print(f"Poll {poll + 1}: Status = {status}")
                
                if status == "succeeded":
                    video_url = result["output"]
                    
                    # Download video
                    video_response = requests.get(video_url)
                    os.makedirs("output", exist_ok=True)
                    video_path = os.path.join("output", f"{generation_id}.mp4")
                    
                    with open(video_path, "wb") as f:
                        f.write(video_response.content)
                    
                    print(f"✅ Video saved to {video_path}")
                    generations[generation_id]["status"] = "completed"
                    generations[generation_id]["video_path"] = video_path
                    return
                    
                elif status == "failed":
                    raise Exception(f"Prediction failed: {result.get('error', 'Unknown error')}")
            
            raise Exception("Generation timeout")
            
        else:
            # Demo mode - create prompt-based visual video
            print("No Replicate API token, using intelligent demo mode...")
            print("Creating visual representation of your prompt...")
            
            import cv2
            import numpy as np
            import random
            import math
            
            # Create a video based on prompt content
            width, height = 1280, 720  # HD resolution
            fps = 30  # Smoother framerate
            duration = 5  # seconds
            num_frames = fps * duration
            
            os.makedirs("output", exist_ok=True)
            video_path = os.path.join("output", f"{generation_id}.mp4")
            
            # Analyze prompt to determine scene type
            prompt_lower = prompt_text.lower()
            
            # Detect themes
            has_animal = any(word in prompt_lower for word in ['cat', 'dog', 'bird', 'animal', 'pet'])
            has_music = any(word in prompt_lower for word in ['piano', 'music', 'playing', 'guitar', 'instrument'])
            has_nature = any(word in prompt_lower for word in ['forest', 'tree', 'nature', 'garden', 'flower', 'mountain'])
            has_space = any(word in prompt_lower for word in ['space', 'star', 'galaxy', 'planet', 'cosmic'])
            has_ocean = any(word in prompt_lower for word in ['ocean', 'sea', 'water', 'wave', 'beach', 'tide'])
            has_sunset = any(word in prompt_lower for word in ['sunset', 'sunrise', 'dusk', 'dawn', 'golden hour'])
            has_city = any(word in prompt_lower for word in ['city', 'street', 'building', 'urban', 'car'])
            
            # Detect mood/lighting
            is_dark = any(word in prompt_lower for word in ['night', 'dark', 'moon', 'shadow', 'dim'])
            is_bright = any(word in prompt_lower for word in ['bright', 'sunny', 'light', 'glow', 'shine'])
            
            # Use H264 codec for better compatibility
            fourcc = cv2.VideoWriter_fourcc(*'avc1')
            out = cv2.VideoWriter(video_path, fourcc, fps, (width, height))
            
            if not out.isOpened():
                # Fallback to XVID if avc1 doesn't work
                fourcc = cv2.VideoWriter_fourcc(*'XVID')
                out = cv2.VideoWriter(video_path, fourcc, fps, (width, height))
            
            print(f"Generating video with themes: animal={has_animal}, music={has_music}, nature={has_nature}, space={has_space}")
            
            for i in range(num_frames):
                progress = i / num_frames
                frame = np.zeros((height, width, 3), dtype=np.uint8)
                
                # Create background based on theme
                if has_sunset or (has_ocean and 'sunset' in prompt_lower):
                    # Realistic sunset over ocean
                    # Sky gradient (sunset colors)
                    for y in range(int(height * 0.65)):
                        y_progress = y / (height * 0.65)
                        
                        # Beautiful sunset gradient
                        if y_progress < 0.3:
                            # Top sky - deep purple to pink
                            r = int(120 + 60 * y_progress)
                            g = int(50 + 80 * y_progress)
                            b = int(150 + 50 * y_progress)
                        elif y_progress < 0.6:
                            # Middle - pink to orange
                            r = int(180 + 75 * (y_progress - 0.3) * 3)
                            g = int(130 - 30 * (y_progress - 0.3) * 3)
                            b = int(200 - 140 * (y_progress - 0.3) * 3)
                        else:
                            # Horizon - bright orange/yellow
                            r = int(255)
                            g = int(180 - 80 * (y_progress - 0.6) * 2.5)
                            b = int(60 + 40 * (y_progress - 0.6) * 2.5)
                        
                        frame[y, :] = [b, g, r]
                    
                    # Draw the sun
                    sun_y = int(height * 0.45 + 30 * math.sin(progress * 2))
                    sun_x = int(width * 0.5)
                    
                    # Sun glow
                    for radius in range(80, 40, -5):
                        alpha = (80 - radius) / 40
                        color_intensity = int(255 * alpha)
                        cv2.circle(frame, (sun_x, sun_y), radius, 
                                 (100 + color_intensity//2, 200 + color_intensity//4, 255), -1)
                    
                    # Sun core
                    cv2.circle(frame, (sun_x, sun_y), 35, (150, 220, 255), -1)
                    
                    # Ocean water with realistic waves
                    ocean_start_y = int(height * 0.65)
                    for y in range(ocean_start_y, height - 80):
                        y_ocean = y - ocean_start_y
                        depth_progress = y_ocean / (height - 80 - ocean_start_y)
                        
                        # Animated waves
                        wave1 = int(8 * math.sin((y / 15) + progress * 8))
                        wave2 = int(5 * math.sin((y / 25) - progress * 6))
                        wave3 = int(3 * math.sin((y / 10) + progress * 10))
                        wave_offset = wave1 + wave2 + wave3
                        
                        # Water color - darker as it gets deeper
                        base_blue = int(180 - 100 * depth_progress)
                        base_green = int(120 - 70 * depth_progress)
                        
                        # Add wave highlights
                        if wave_offset > 10:
                            highlight = int((wave_offset - 10) * 8)
                            b = min(255, base_blue + highlight)
                            g = min(255, base_green + highlight)
                        else:
                            b = base_blue
                            g = base_green
                        
                        r = int(50 - 30 * depth_progress)
                        
                        # Sun reflection on water
                        x_center = width // 2
                        reflection_width = int(100 + 50 * depth_progress)
                        
                        for x in range(width):
                            x_diff = abs(x - x_center)
                            if x_diff < reflection_width:
                                reflection_strength = (reflection_width - x_diff) / reflection_width
                                reflection_strength *= (1 - depth_progress * 0.5)
                                reflection_brightness = int(150 * reflection_strength * (0.5 + 0.5 * math.sin(progress * 6 + y / 10)))
                                
                                frame[y, x] = [
                                    min(255, b + reflection_brightness),
                                    min(255, g + reflection_brightness // 2),
                                    min(255, r + reflection_brightness // 3)
                                ]
                            else:
                                frame[y, x] = [b, g, r]
                    
                    # Add some clouds
                    for cloud_idx in range(4):
                        cloud_x = int((width * 0.2 * cloud_idx + progress * 30) % width)
                        cloud_y = int(height * 0.15 + cloud_idx * 40)
                        cloud_color = (200, 180, 180)
                        
                        cv2.ellipse(frame, (cloud_x, cloud_y), (60, 20), 0, 0, 360, cloud_color, -1)
                        cv2.ellipse(frame, (cloud_x + 30, cloud_y - 5), (50, 18), 0, 0, 360, cloud_color, -1)
                        cv2.ellipse(frame, (cloud_x - 30, cloud_y - 5), (50, 18), 0, 0, 360, cloud_color, -1)
                    
                elif has_ocean and not has_sunset:
                    # Ocean theme - blue gradient with waves
                    for y in range(height):
                        wave = int(10 * math.sin(y / 20 + progress * 10))
                        blue = min(255, 100 + int(155 * (y / height)))
                        frame[y, :] = [blue, 80 + wave, 20]
                
                elif has_space:
                    # Space theme - stars and nebula
                    frame[:, :] = (5, 5, 15)
                    for _ in range(50):
                        x, y = random.randint(0, width-1), random.randint(0, height-1)
                        brightness = random.randint(150, 255)
                        cv2.circle(frame, (x, y), 1, (brightness, brightness, brightness), -1)
                    
                elif has_ocean:
                    # Ocean theme - blue gradient with waves
                    for y in range(height):
                        wave = int(10 * math.sin(y / 20 + progress * 10))
                        blue = min(255, 100 + int(155 * (y / height)))
                        frame[y, :] = [blue, 80 + wave, 20]
                
                elif has_nature:
                    # Nature theme - green gradient
                    for y in range(height):
                        green = min(255, 80 + int(175 * (y / height)))
                        frame[y, :] = [30, green, 40]
                
                elif has_city:
                    # City theme - geometric patterns
                    frame[:, :] = (20, 20, 25)
                    for _ in range(10):
                        x1, y1 = random.randint(0, width), random.randint(0, height)
                        x2, y2 = x1 + random.randint(20, 80), y1 + random.randint(40, 120)
                        color = (random.randint(30, 60), random.randint(30, 60), random.randint(50, 80))
                        cv2.rectangle(frame, (x1, y1), (x2, y2), color, -1)
                
                else:
                    # Default theme - warm gradient
                    for y in range(height):
                        r = int(180 + 75 * math.sin(progress * 6.28 + y / 100))
                        g = int(120 + 50 * math.cos(progress * 6.28 + y / 100))
                        b = int(60 + 40 * (y / height))
                        frame[y, :] = [b, g, r]
                
                # Add animated elements based on themes
                if has_animal:
                    # Draw a simple cat silhouette
                    cat_x = int(width * 0.3 + 50 * math.sin(progress * 3.14))
                    cat_y = int(height * 0.6)
                    # Cat body
                    cv2.ellipse(frame, (cat_x, cat_y), (40, 30), 0, 0, 360, (80, 80, 80), -1)
                    # Cat head
                    cv2.circle(frame, (cat_x + 30, cat_y - 20), 25, (90, 90, 90), -1)
                    # Cat ears
                    pts_ear1 = np.array([[cat_x + 15, cat_y - 40], [cat_x + 25, cat_y - 50], [cat_x + 30, cat_y - 35]], np.int32)
                    pts_ear2 = np.array([[cat_x + 35, cat_y - 40], [cat_x + 30, cat_y - 50], [cat_x + 45, cat_y - 35]], np.int32)
                    cv2.fillPoly(frame, [pts_ear1, pts_ear2], (90, 90, 90))
                    # Cat eyes
                    cv2.circle(frame, (cat_x + 22, cat_y - 25), 3, (100, 255, 100), -1)
                    cv2.circle(frame, (cat_x + 38, cat_y - 25), 3, (100, 255, 100), -1)
                
                if has_music:
                    # Draw piano keys
                    piano_y = int(height * 0.7)
                    key_width = 30
                    for k in range(12):
                        x = 50 + k * key_width
                        # White keys
                        cv2.rectangle(frame, (x, piano_y), (x + key_width - 2, piano_y + 60), (240, 240, 240), -1)
                        cv2.rectangle(frame, (x, piano_y), (x + key_width - 2, piano_y + 60), (100, 100, 100), 2)
                        # Black keys
                        if k % 7 not in [2, 6]:
                            cv2.rectangle(frame, (x + 20, piano_y), (x + 30, piano_y + 35), (20, 20, 20), -1)
                    
                    # Animated music notes
                    note_y = int(height * 0.3 - progress * 100) % height
                    cv2.circle(frame, (width // 2, note_y), 8, (255, 200, 100), -1)
                    cv2.circle(frame, (width // 2 + 60, note_y + 30), 8, (255, 200, 100), -1)
                
                # Add floating particles
                for _ in range(15):
                    px = int((random.random() * width + progress * 50) % width)
                    py = int((random.random() * height + progress * 30) % height)
                    cv2.circle(frame, (px, py), 2, (255, 255, 200), -1)
                
                # Add prompt text at bottom
                prompt_display = prompt_text[:60] + "..." if len(prompt_text) > 60 else prompt_text
                text_bg_y = height - 80
                cv2.rectangle(frame, (0, text_bg_y), (width, height), (0, 0, 0), -1)
                cv2.putText(frame, prompt_display, (20, height - 50), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
                cv2.putText(frame, "Note: Demo visualization - Use Replicate API for real AI videos", 
                           (20, height - 25), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (150, 150, 150), 1, cv2.LINE_AA)
                
                out.write(frame)
            
            # Properly release the video writer
            out.release()
            cv2.destroyAllWindows()
            
            # Verify the file was created and has content
            if os.path.exists(video_path) and os.path.getsize(video_path) > 0:
                print(f"✅ Demo video saved to {video_path}")
                print(f"   File size: {os.path.getsize(video_path)} bytes")
                print(f"   Themes detected: animal={has_animal}, music={has_music}, nature={has_nature}")
                generations[generation_id]["status"] = "completed"
                generations[generation_id]["video_path"] = video_path
                generations[generation_id]["note"] = "Visual demo based on prompt - Add REPLICATE_API_TOKEN for real AI videos"
            else:
                raise Exception("Failed to create video file")
        
    except Exception as e:
        print(f"Exception in generate_video_huggingface: {e}")
        generations[generation_id]["status"] = "failed"
        generations[generation_id]["error"] = f"Error: {str(e)}"


@app.route('/')
def index():
    """Render the main page"""
    return render_template('index.html')


@app.route('/generate', methods=['POST'])
def generate():
    """Handle video generation request"""
    data = request.json
    user_text = data.get('text', '').strip()
    
    if not user_text:
        return jsonify({"error": "Please provide text"}), 400
    
    # Generate unique ID for this generation
    generation_id = str(uuid.uuid4())
    
    # Initialize generation tracking
    generations[generation_id] = {
        "status": "engineering_prompt",
        "user_text": user_text,
        "cinematic_prompt": None,
        "video_path": None,
        "error": None
    }
    
    # Engineer the prompt
    try:
        cinematic_prompt = engineer_prompt(user_text)
        
        if not cinematic_prompt:
            generations[generation_id]["status"] = "failed"
            generations[generation_id]["error"] = "Failed to engineer prompt"
            return jsonify({"generation_id": generation_id, "error": "Failed to engineer prompt"}), 500
        
        generations[generation_id]["cinematic_prompt"] = cinematic_prompt
        
    except Exception as e:
        generations[generation_id]["status"] = "failed"
        generations[generation_id]["error"] = f"Prompt engineering error: {str(e)}"
        return jsonify({"generation_id": generation_id, "error": str(e)}), 500
    
    # Start video generation in background thread
    thread = Thread(target=generate_video_huggingface, args=(cinematic_prompt, generation_id))
    thread.daemon = True
    thread.start()
    
    return jsonify({
        "generation_id": generation_id,
        "cinematic_prompt": cinematic_prompt
    })


@app.route('/status/<generation_id>')
def status(generation_id):
    """Check generation status"""
    if generation_id not in generations:
        return jsonify({"error": "Generation not found"}), 404
    
    return jsonify(generations[generation_id])


@app.route('/download/<generation_id>')
def download(generation_id):
    """Download generated video"""
    if generation_id not in generations:
        return jsonify({"error": "Generation not found"}), 404
    
    gen = generations[generation_id]
    
    if gen["status"] != "completed":
        return jsonify({"error": "Video not ready"}), 400
    
    return send_file(gen["video_path"], mimetype='video/mp4', as_attachment=True, download_name='generated_video.mp4')


if __name__ == '__main__':
    print("=" * 60)
    print("🎬 TEXT-TO-VIDEO GENERATOR - WEB APPLICATION")
    print("=" * 60)
    print("\nStarting Flask web server...")
    print("Open your browser and navigate to: http://localhost:5000")
    print("\nPress CTRL+C to stop the server")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
