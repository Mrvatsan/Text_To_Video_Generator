"""
Quick test to verify the application setup
"""
import os
from dotenv import load_dotenv

print("=" * 60)
print("TEXT-TO-VIDEO PROJECT - QUICK TEST")
print("=" * 60)

# Test 1: Load environment variables
print("\n1. Testing environment variables...")
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
RUNWAY_API_KEY = os.getenv("RUNWAY_API_KEY")

if GROQ_API_KEY:
    print(f"   ✅ GROQ_API_KEY found: {GROQ_API_KEY[:20]}...")
else:
    print("   ❌ GROQ_API_KEY not found!")

if RUNWAY_API_KEY:
    print(f"   ✅ RUNWAY_API_KEY found: {RUNWAY_API_KEY[:20]}...")
else:
    print("   ❌ RUNWAY_API_KEY not found!")

# Test 2: Import dependencies
print("\n2. Testing dependencies...")
try:
    from groq import Groq
    print("   ✅ groq imported successfully")
except ImportError as e:
    print(f"   ❌ groq import failed: {e}")

try:
    import requests
    print("   ✅ requests imported successfully")
except ImportError as e:
    print(f"   ❌ requests import failed: {e}")

try:
    from flask import Flask
    print("   ✅ Flask imported successfully")
except ImportError as e:
    print(f"   ❌ Flask import failed: {e}")

# Test 3: Test Groq API connection
print("\n3. Testing Groq API connection...")
try:
    groq_client = Groq(api_key=GROQ_API_KEY)
    response = groq_client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": "Say 'API works!'"
            }
        ],
        model="llama-3.3-70b-versatile",
        temperature=0.5,
        max_tokens=10
    )
    print(f"   ✅ Groq API response: {response.choices[0].message.content}")
except Exception as e:
    print(f"   ❌ Groq API test failed: {e}")

# Test 4: Test Runway API connection
print("\n4. Testing Runway API connection...")
try:
    import requests
    headers = {
        "Authorization": f"Bearer {RUNWAY_API_KEY}",
        "Content-Type": "application/json",
        "X-Runway-Version": "2024-11-06"
    }
    
    # Try to make a simple request
    response = requests.get("https://api.dev.runwayml.com/v1/models", headers=headers, timeout=10)
    if response.status_code == 200:
        print(f"   ✅ Runway API connection successful!")
    else:
        print(f"   ⚠️  Runway API responded with status {response.status_code}")
        print(f"       Response: {response.text[:150]}")
except Exception as e:
    print(f"   ⚠️  Runway API test: {e}")
    print(f"       (This is normal if the endpoint requires specific permissions)")

# Test 5: Check directory structure
print("\n5. Checking directory structure...")
required_files = [
    "app.py",
    "text_to_video.py",
    "templates/index.html",
    "static/style.css",
    "requirements.txt",
    ".env"
]

for file in required_files:
    if os.path.exists(file):
        print(f"   ✅ {file} exists")
    else:
        print(f"   ❌ {file} missing!")

print("\n" + "=" * 60)
print("TEST COMPLETE!")
print("=" * 60)
print("\nTo run the web application, execute:")
print("   python app.py")
print("\nTo run the CLI version, execute:")
print("   python text_to_video.py")
print("=" * 60)
