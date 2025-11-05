import json
from app.ai.gemini_client import generate_text
from app.ai.prompts import AUDIT_PROMPT

def audit_policies(raw_text: str) -> dict:
    prompt = AUDIT_PROMPT + "\n\nPOLICY_TEXT:\n" + raw_text
    res = generate_text(prompt).strip()
    # parse JSON (fallback cắt chuỗi nếu model kèm text thừa)
    try:
        return json.loads(res)
    except Exception:
        start = res.find("{"); end = res.rfind("}")
        return json.loads(res[start:end+1])
