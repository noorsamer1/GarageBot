"""One-off script: test Hugging Face BLIP image captioning. Run from project root: python scripts/test.py"""
import os
import sys
from pathlib import Path

# Ensure project root is on path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv
load_dotenv(ROOT / ".env")

import requests

API_URL = "https://api-inference.huggingface.co/models/Salesforce/blip-image-captioning-base"
HF_API_TOKEN = os.getenv("HF_API_TOKEN")

if not HF_API_TOKEN:
    raise ValueError("❌ HF_API_TOKEN not found in environment. Check your .env file!")
else:
    print("HF_API_TOKEN exists")
headers = {"Authorization": f"Bearer {HF_API_TOKEN}"}

from app.paths import ASSETS_DIR_STR
test_image = os.path.join(ASSETS_DIR_STR, "car-crash-accident-isolated-on-transparent-background-broken-headlight-png.png")

try:
    with open(test_image, "rb") as f:
        response = requests.post(API_URL, headers=headers, data=f.read())
        print("Status code:", response.status_code)
except Exception as e:
    print(repr(e))
