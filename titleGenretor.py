from app import *
import  requests
import os
import json,re
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

def generate_chat_title(message: str, lang="en") -> str:
    prompt = (
        f"Generate a short title for a car issue and return it in this format: {{\"result\": \"title\"}}. Description: '{message}'"
        if lang == "en"
        else f"أنشئ عنوانًا قصيرًا لمشكلة سيارة وأعده بهذا التنسيق: {{\"result\": \"title\"}}. الوصف: '{message}'"
    )

    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "deepseek/deepseek-chat-v3-0324:free",
        "messages": [{"role": "user", "content": prompt}]
    }

    try:
        resp = requests.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"]
        cleaned = re.sub(r"^```json|```$", "", content.strip(), flags=re.IGNORECASE).strip()
        result = json.loads(cleaned)
        return result.get("result", "New Chat" if lang == "en" else "محادثة جديدة")
    except Exception as e:
        print("Error:", e)
        return "محادثة جديدة" if lang == "ar" else "New Chat"