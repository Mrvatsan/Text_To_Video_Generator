"""
Automated test agent for the Text-to-Video application
"""
import time
import requests
import json

BASE_URL = "http://localhost:5000"

print("=" * 60)
print("🤖 AUTOMATED TEST AGENT")
print("=" * 60)

# Wait for server to be ready
print("\n⏳ Waiting for server to start...")
time.sleep(3)

# Test if server is running
try:
    response = requests.get(BASE_URL, timeout=5)
    print("✅ Server is running!")
except Exception as e:
    print(f"❌ Server not accessible: {e}")
    exit(1)

# Test video generation
print("\n📝 Testing video generation...")
test_input = "a sunset over ocean waves"

print(f"Input: '{test_input}'")

try:
    # Send generation request
    print("\n1️⃣ Sending generation request...")
    response = requests.post(
        f"{BASE_URL}/generate",
        json={"text": test_input},
        timeout=30
    )
    
    print(f"   Status Code: {response.status_code}")
    print(f"   Response: {response.text[:500]}")
    
    if response.status_code != 200:
        print(f"\n❌ Generation request failed!")
        print(f"Full response: {response.text}")
        exit(1)
    
    data = response.json()
    generation_id = data.get("generation_id")
    cinematic_prompt = data.get("cinematic_prompt")
    
    print(f"\n✅ Generation started!")
    print(f"   Generation ID: {generation_id}")
    print(f"   Cinematic Prompt: {cinematic_prompt[:200]}...")
    
    # Poll for status
    print("\n2️⃣ Polling for completion...")
    max_attempts = 60  # 5 minutes max
    attempt = 0
    
    while attempt < max_attempts:
        attempt += 1
        time.sleep(5)
        
        status_response = requests.get(f"{BASE_URL}/status/{generation_id}")
        status_data = status_response.json()
        
        status = status_data.get("status")
        print(f"   Attempt {attempt}: Status = {status}")
        
        if status == "completed":
            print("\n🎉 Video generation completed!")
            print(f"   Video URL: {status_data.get('video_url', 'N/A')}")
            print(f"   Video Path: {status_data.get('video_path', 'N/A')}")
            break
        elif status == "failed":
            print(f"\n❌ Generation failed!")
            print(f"   Error: {status_data.get('error')}")
            print(f"   Full response: {json.dumps(status_data, indent=2)}")
            break
        elif status in ["engineering_prompt", "generating"]:
            continue
        else:
            print(f"   Unknown status: {status}")
    
    if attempt >= max_attempts:
        print("\n⏱️ Timeout: Video generation took too long")
    
except requests.exceptions.Timeout:
    print("\n❌ Request timeout!")
except requests.exceptions.RequestException as e:
    print(f"\n❌ Request error: {e}")
except Exception as e:
    print(f"\n❌ Unexpected error: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("🤖 TEST COMPLETE")
print("=" * 60)
