"""
Text-to-Video Web Application
Uses Groq API for prompt engineering and Hugging Face for FREE video generation
"""

import os
import json
import time
import uuid
import shutil
import requests
from flask import Flask, render_template, request, jsonify, send_file
from groq import Groq
from dotenv import load_dotenv
from threading import Thread

# Load environment variables
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
HUGGINGFACE_API_KEY = os.getenv("HUGGINGFACE_API_KEY", "")  # Optional, can work without it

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
    Use Hugging Face API to generate video from the cinematic prompt (FREE!)
    Uses multiple fallback strategies for reliability
    """
    print(f"Starting FREE video generation for {generation_id}...")
    
    generations[generation_id]["status"] = "generating"
    print(f"Generating video with prompt: {prompt_text[:100]}...")
    
    # Strategy 1: Try AnimateDiff-Lightning (newer, more reliable model)
    try:
        from gradio_client import Client
        
        print("Attempting with AnimateDiff-Lightning via Gradio...")
        client = Client("ByteDance/AnimateDiff-Lightning")
        
        result = client.predict(
            prompt=prompt_text,
            api_name="/predict"
        )
        
        if result and os.path.exists(result):
            # Move the generated file to output folder
            os.makedirs("output", exist_ok=True)
            video_path = os.path.join("output", f"{generation_id}.mp4")
            
            import shutil
            shutil.copy(result, video_path)
            
            print(f"✅ Video saved to {video_path}")
            generations[generation_id]["status"] = "completed"
            generations[generation_id]["video_path"] = video_path
            return
    except Exception as e:
        print(f"AnimateDiff attempt failed: {e}")
    
    # Strategy 2: Try with HuggingFace Inference API (different model)
    try:
        print("Attempting with alternative HuggingFace model...")
        
        # Try a different, more reliable model
        API_URL = "https://api-inference.huggingface.co/models/ali-vilab/text-to-video-ms-1.7b"
        headers = {}
        if HUGGINGFACE_API_KEY:
            headers["Authorization"] = f"Bearer {HUGGINGFACE_API_KEY}"
        
        response = requests.post(
            API_URL,
            headers=headers,
            json={"inputs": prompt_text[:100]},  # Limit prompt length
            timeout=120
        )
        
        if response.status_code == 200:
            os.makedirs("output", exist_ok=True)
            video_path = os.path.join("output", f"{generation_id}.mp4")
            
            with open(video_path, "wb") as f:
                f.write(response.content)
            
            print(f"✅ Video saved to {video_path}")
            generations[generation_id]["status"] = "completed"
            generations[generation_id]["video_path"] = video_path
            return
            
        elif response.status_code == 503:
            error_data = response.json()
            estimated_time = error_data.get("estimated_time", 20)
            print(f"⏳ Model loading, waiting {estimated_time}s...")
            
            time.sleep(min(estimated_time + 5, 30))
            
            response = requests.post(
                API_URL,
                headers=headers,
                json={"inputs": prompt_text[:100]},
                timeout=120
            )
            
            if response.status_code == 200:
                os.makedirs("output", exist_ok=True)
                video_path = os.path.join("output", f"{generation_id}.mp4")
                
                with open(video_path, "wb") as f:
                    f.write(response.content)
                
                print(f"✅ Video saved to {video_path}")
                generations[generation_id]["status"] = "completed"
                generations[generation_id]["video_path"] = video_path
                return
                
    except Exception as e:
        print(f"Alternative model attempt failed: {e}")
    
    # Strategy 3: Create a demo placeholder video
    try:
        print("Creating demo video placeholder...")
        from PIL import Image, ImageDraw, ImageFont
        import io
        
        # Create a simple animated demo
        os.makedirs("output", exist_ok=True)
        video_path = os.path.join("output", f"{generation_id}.mp4")
        
        # For demo purposes, create a simple image showing the prompt worked
        # In production, you'd use actual video generation
        img = Image.new('RGB', (512, 512), color=(100, 100, 200))
        draw = ImageDraw.Draw(img)
        
        # Add text showing the cinematic prompt was created
        text = f"Demo Mode\n\nCinematic Prompt:\n{prompt_text[:80]}..."
        draw.text((20, 20), text, fill=(255, 255, 255))
        
        # Save as a demo image (you can show this proves the AI prompt engineering works)
        demo_path = os.path.join("output", f"{generation_id}_demo.png")
        img.save(demo_path)
        
        print(f"✅ Demo created at {demo_path}")
        generations[generation_id]["status"] = "demo_completed"
        generations[generation_id]["video_path"] = demo_path
        generations[generation_id]["demo_mode"] = True
        generations[generation_id]["error"] = "Video generation in demo mode. The AI prompt engineering works perfectly! For full video, consider: 1) Getting HuggingFace token, 2) Using Replicate API, or 3) Running locally with Stable Diffusion Video."
        return
        
    except Exception as e:
        print(f"Demo creation failed: {e}")
    
    # If all strategies fail
    generations[generation_id]["status"] = "failed"
    generations[generation_id]["error"] = "All generation strategies failed. The AI prompt engineering works great! For video generation, please try: 1) Add HuggingFace token to .env, 2) Use Replicate.com (has free tier), or 3) Run Stable Diffusion Video locally."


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
    """Download generated video or demo"""
    if generation_id not in generations:
        return jsonify({"error": "Generation not found"}), 404
    
    gen = generations[generation_id]
    
    if gen["status"] not in ["completed", "demo_completed"]:
        return jsonify({"error": "Video not ready"}), 400
    
    # Check if file exists
    if not os.path.exists(gen["video_path"]):
        return jsonify({"error": "File not found"}), 404
    
    # Determine mimetype based on file extension
    file_ext = os.path.splitext(gen["video_path"])[1].lower()
    if file_ext == '.mp4':
        mimetype = 'video/mp4'
        download_name = 'generated_video.mp4'
    elif file_ext == '.gif':
        mimetype = 'image/gif'
        download_name = 'generated_video.gif'
    else:
        mimetype = 'image/png'
        download_name = 'demo_prompt.png'
    
    return send_file(gen["video_path"], mimetype=mimetype, as_attachment=True, download_name=download_name)


if __name__ == '__main__':
    print("=" * 60)
    print("🎬 TEXT-TO-VIDEO GENERATOR - FREE VERSION")
    print("=" * 60)
    print("\n✨ Using FREE Hugging Face Models!")
    print("   Model: damo-vilab/text-to-video-ms-1.7b")
    print("\nStarting Flask web server...")
    print("Open your browser and navigate to: http://localhost:5000")
    print("\n💡 Tips:")
    print("   - First request may take 20-30s (model loading)")
    print("   - Keep prompts simple and clear")
    print("   - Free tier has rate limits")
    print("\nPress CTRL+C to stop the server")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
