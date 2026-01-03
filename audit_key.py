# audit_key.py
import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("❌ Error: No API Key found in .env")
    exit()

genai.configure(api_key=api_key)

print(f"🔑 Testing Key: {api_key[:5]}...{api_key[-5:]}")
print("------------------------------------------------")

# List of candidates to try
candidates = [
    "gemini-1.5-flash",
    "gemini-1.5-flash-latest",
    "gemini-1.5-pro",
    "gemini-1.0-pro",
    "gemini-pro",
    "gemini-2.0-flash-exp",
]

for model_name in candidates:
    print(f"Testing model: {model_name.ljust(25)}", end="")
    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content("Say 'OK'")
        print(f"✅ SUCCESS! (Use this one)")
    except Exception as e:
        error_msg = str(e)
        if "404" in error_msg:
            print("❌ Not Found")
        elif "429" in error_msg:
            print("⚠️ Quota Exceeded")
        else:
            print(f"❌ Error: {error_msg[:20]}...")