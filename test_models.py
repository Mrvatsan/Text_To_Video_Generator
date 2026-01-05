"""
Test different model names for Runway API
"""
import os
import requests
from dotenv import load_dotenv

load_dotenv()

RUNWAY_API_KEY = os.getenv("RUNWAY_API_KEY")

headers = {
    "Authorization": f"Bearer {RUNWAY_API_KEY}",
    "Content-Type": "application/json",
    "X-Runway-Version": "2024-11-06"
}

print("Testing different model names...\n")

url = "https://api.dev.runwayml.com/v1/text_to_video"

# Test different model names
models = [
    "gen3",
    "gen3a",
    "gen-3",
    "gen-3-turbo",
    "runway-gen3"
]

for model in models:
    test_payload = {
        "promptText": "a red car",
        "model": model
    }
    
    print(f"Testing model: {model}")
    
    try:
        response = requests.post(url, headers=headers, json=test_payload, timeout=10)
        print(f"  Status: {response.status_code}")
        if response.status_code in [200, 201]:
            print(f"  ✅ SUCCESS with model: {model}")
            print(f"  Response: {response.json()}")
            break
        else:
            print(f"  Response: {response.text[:200]}")
    except Exception as e:
        print(f"  Error: {e}")
    print()

# Also try without model parameter
print("\nTrying without model parameter...")
test_payload = {
    "promptText": "a red car"
}

try:
    response = requests.post(url, headers=headers, json=test_payload, timeout=10)
    print(f"  Status: {response.status_code}")
    print(f"  Response: {response.text[:300]}")
except Exception as e:
    print(f"  Error: {e}")
