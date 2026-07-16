import os
from dotenv import load_dotenv

load_dotenv()

key = os.getenv("GROQ_API_KEY")

if key:
    print("✅ API Key Loaded Successfully!")
    print(key[:10] + "...")
else:
    print("❌ API Key NOT Found!")