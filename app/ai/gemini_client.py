import os
import google.generativeai as genai

def get_gemini():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GOOGLE_API_KEY in environment")
    genai.configure(api_key=api_key)
    return genai.GenerativeModel("gemini-1.5-pro")

def generate_text(prompt: str) -> str:
    model = get_gemini()
    resp = model.generate_content(prompt)
    return getattr(resp, "text", "") or ""
