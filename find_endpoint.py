"""
Test different Runway API endpoints to find the correct one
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

print("Testing Runway API endpoints...\n")

# Test different generation endpoints
endpoints = [
    "/v1/text_to_video",
    "/v1/gen3/text_to_video",
    "/v1/text-to-video",
    "/v1/generations/text",
    "/v1/imageToVideo"
]

test_payload = {
    "promptText": "a red car",
    "model": "gen3a_turbo"
}

for endpoint in endpoints:
    url = f"https://api.dev.runwayml.com{endpoint}"
    print(f"Testing: {url}")
    
    try:
        response = requests.post(url, headers=headers, json=test_payload, timeout=10)
        print(f"  Status: {response.status_code}")
        if response.status_code == 200:
            print(f"  ✅ SUCCESS!")
            print(f"  Response: {response.json()}")
        else:
            print(f"  Response: {response.text[:200]}")
    except Exception as e:
        print(f"  Error: {e}")
    print()
