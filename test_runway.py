"""
Test script to diagnose Runway API issues
"""
import os
import requests
from dotenv import load_dotenv

load_dotenv()

RUNWAY_API_KEY = os.getenv("RUNWAY_API_KEY")

print("=" * 60)
print("RUNWAY API DIAGNOSTIC TEST")
print("=" * 60)

# Test 1: Check API Key
print(f"\n1. API Key: {RUNWAY_API_KEY[:20]}...")

# Test 2: Try to get account info or list models
print("\n2. Testing API Connection...")

headers = {
    "Authorization": f"Bearer {RUNWAY_API_KEY}",
    "Content-Type": "application/json"
}

# Try different endpoints to find the right one
endpoints = [
    ("https://api.dev.runwayml.com/v1/models", "GET"),
    ("https://api.runwayml.com/v1/models", "GET"),
    ("https://api.dev.runwayml.com/v1/user", "GET"),
]

for url, method in endpoints:
    print(f"\nTrying: {method} {url}")
    try:
        if method == "GET":
            response = requests.get(url, headers=headers)
        else:
            response = requests.post(url, headers=headers, json={})
        
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.text[:200]}")
    except Exception as e:
        print(f"   Error: {e}")

# Test 3: Try minimal generation request
print("\n3. Testing Generation Endpoint...")
test_payloads = [
    {
        "promptText": "a red car"
    },
    {
        "prompt": "a red car"  
    },
    {
        "text_prompt": "a red car",
        "model": "gen3a_turbo"
    }
]

for i, payload in enumerate(test_payloads):
    print(f"\n   Test {i+1}: {payload}")
    try:
        response = requests.post(
            "https://api.dev.runwayml.com/v1/generations",
            headers=headers,
            json=payload
        )
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.text[:300]}")
    except Exception as e:
        print(f"   Error: {e}")

print("\n" + "=" * 60)
print("DIAGNOSTIC COMPLETE")
print("=" * 60)
