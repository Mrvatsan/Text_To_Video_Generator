"""
Test script for FREE Hugging Face text-to-video
"""
import os
import requests
from dotenv import load_dotenv

load_dotenv()

HUGGINGFACE_API_KEY = os.getenv("HUGGINGFACE_API_KEY", "")

print("=" * 70)
print("🎬 TESTING FREE HUGGING FACE TEXT-TO-VIDEO")
print("=" * 70)

API_URL = "https://router.huggingface.co/models/damo-vilab/text-to-video-ms-1.7b"
headers = {}
if HUGGINGFACE_API_KEY:
    headers["Authorization"] = f"Bearer {HUGGINGFACE_API_KEY}"
    print(f"\n✅ Using API token: {HUGGINGFACE_API_KEY[:20]}...")
else:
    print("\n⚠️  No API token (optional - works without it)")

# Test with a simple prompt
test_prompt = "a red car driving"

print(f"\n📝 Test Prompt: '{test_prompt}'")
print(f"\n🎥 Model: damo-vilab/text-to-video-ms-1.7b (FREE!)")
print(f"\n⏳ Sending request...")

try:
    response = requests.post(
        API_URL,
        headers=headers,
        json={"inputs": test_prompt},
        timeout=120
    )
    
    print(f"\n📊 Response Status: {response.status_code}")
    
    if response.status_code == 200:
        # Success!
        print(f"\n✅ SUCCESS! Video generated!")
        print(f"   Video size: {len(response.content)} bytes")
        
        # Save test video
        os.makedirs("output", exist_ok=True)
        test_path = "output/test_huggingface.mp4"
        with open(test_path, "wb") as f:
            f.write(response.content)
        print(f"   Saved to: {test_path}")
        
    elif response.status_code == 503:
        # Model is loading
        print(f"\n⏳ Model is loading (this is normal for free models)")
        try:
            error_data = response.json()
            estimated_time = error_data.get("estimated_time", "unknown")
            print(f"   Estimated wait time: {estimated_time} seconds")
            print(f"\n💡 Try again in 30 seconds!")
        except:
            print(f"   Response: {response.text[:200]}")
            
    else:
        print(f"\n❌ Error: {response.status_code}")
        print(f"   Response: {response.text[:300]}")
        
except Exception as e:
    print(f"\n❌ Exception: {e}")

print("\n" + "=" * 70)
print("TEST COMPLETE")
print("=" * 70)
print("\nIf you got 503 'Model loading': This is normal!")
print("Wait 30 seconds and run the web app - it will work!")
print("\nThe model needs to 'wake up' on first use (free tier)")
print("=" * 70)
