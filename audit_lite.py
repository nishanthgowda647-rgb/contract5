import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Specific preview models that often have separate quotas
candidates = [
    "gemini-2.0-flash-lite-preview-02-05",  # The specific lite preview
    "gemini-exp-1206",                       # The specific 1206 experiment
    "gemini-2.0-flash-lite",                 # Generic lite alias
    "gemini-2.0-pro-exp-02-05"               # Pro preview
]

print(f"🔍 Searching for a working model...")
for model_name in candidates:
    print(f"Testing: {model_name.ljust(35)}", end="")
    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content("Test")
        print(f"✅ WORKS!")
    except Exception as e:
        if "429" in str(e):
            print("⚠️ Full")
        elif "404" in str(e):
            print("❌ No Access")
        else:
            print(f"❌ Error: {str(e)[:20]}")