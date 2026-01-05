"""
Text-to-Video Web Application
Uses Groq API for prompt engineering and Runway API for video generation
"""

import os
import json
import time
import uuid
import requests
from flask import Flask, render_template, request, jsonify, send_file
from groq import Groq
from dotenv import load_dotenv
from threading import Thread

# Load environment variables
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
RUNWAY_API_KEY = os.getenv("RUNWAY_API_KEY")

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


def generate_video_runway(prompt_text, generation_id):
    """
    Use Runway API to generate video from the cinematic prompt
    """
    url = "https://api.dev.runwayml.com/v1/text_to_video"
    
    headers = {
        "Authorization": f"Bearer {RUNWAY_API_KEY}",
        "Content-Type": "application/json",
        "X-Runway-Version": "2024-11-06"
    }
    
    payload = {
        "promptText": prompt_text,
        "model": "veo3.1_fast",
        "ratio": "1920:1080"
    }
    
    try:
        # Start video generation
        response = requests.post(url, headers=headers, json=payload)
        
        # Print detailed error for debugging
        if response.status_code != 200:
            error_detail = response.text
            print(f"Error Status: {response.status_code}")
            print(f"Error Response: {error_detail}")
            generations[generation_id]["status"] = "failed"
            generations[generation_id]["error"] = f"{response.status_code} Error: {error_detail}"
            return
            
        response.raise_for_status()
        result = response.json()
        
        task_id = result.get("id")
        if not task_id:
            generations[generation_id]["status"] = "failed"
            generations[generation_id]["error"] = "Failed to start generation"
            return
            
        generations[generation_id]["task_id"] = task_id
        generations[generation_id]["status"] = "generating"
        
        # Poll for completion
        status_url = f"https://api.dev.runwayml.com/v1/tasks/{task_id}"
        
        while True:
            status_response = requests.get(status_url, headers=headers)
            status_response.raise_for_status()
            status_data = status_response.json()
            
            status = status_data.get("status")
            
            if status == "SUCCEEDED":
                video_url = status_data.get("output", [None])[0]
                
                # Download video
                video_response = requests.get(video_url)
                os.makedirs("output", exist_ok=True)
                video_path = os.path.join("output", f"{generation_id}.mp4")
                
                with open(video_path, "wb") as f:
                    f.write(video_response.content)
                
                generations[generation_id]["status"] = "completed"
                generations[generation_id]["video_path"] = video_path
                generations[generation_id]["video_url"] = video_url
                return
                
            elif status in ["FAILED", "CANCELLED"]:
                generations[generation_id]["status"] = "failed"
                generations[generation_id]["error"] = f"Generation {status}"
                return
                
            time.sleep(10)
            
    except Exception as e:
        generations[generation_id]["status"] = "failed"
        generations[generation_id]["error"] = str(e)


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
    cinematic_prompt = engineer_prompt(user_text)
    
    if not cinematic_prompt:
        generations[generation_id]["status"] = "failed"
        generations[generation_id]["error"] = "Failed to engineer prompt"
        return jsonify({"generation_id": generation_id, "error": "Failed to engineer prompt"}), 500
    
    generations[generation_id]["cinematic_prompt"] = cinematic_prompt
    
    # Start video generation in background thread
    thread = Thread(target=generate_video_runway, args=(cinematic_prompt, generation_id))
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
    app.run(debug=True, host='0.0.0.0', port=5000)
