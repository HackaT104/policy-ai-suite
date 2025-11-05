import json
from app.ai.gemini_client import generate_text
from app.ai.prompts import QUIZ_PROMPT

def make_quiz_from_gaps(gaps: list[dict]) -> list[dict]:
    prompt = QUIZ_PROMPT.format(gaps=json.dumps(gaps, ensure_ascii=False))
    res = generate_text(prompt).strip()
    start = res.find("["); end = res.rfind("]")
    return json.loads(res[start:end+1])

def grade_quiz(items: list[dict], answers: list[int]) -> tuple[int, list[dict]]:
    score = 0; details = []
    for i, it in enumerate(items):
        correct = it["answer_index"]
        ok = (answers[i] == correct)
        score += int(ok)
        details.append({
            "q": it["q"], "your": answers[i], "correct": correct,
            "explain": it.get("explain",""), "ok": ok
        })
    return score, details
