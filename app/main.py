from fastapi import FastAPI, Request, UploadFile, Form
from fastapi.responses import HTMLResponse, RedirectResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from app.core.db import init_db, get_session
from app.core.extract import extract_text_any
from app.core.models import Policy, Gap, Quiz, QuizResult
from app.services.audit_service import audit_policies
from app.services.dashboard_service import coverage_to_chart_data
from app.services.quiz_service import make_quiz_from_gaps, grade_quiz
import json

app = FastAPI(title="Policy AI Suite")
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")
init_db()

@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    with get_session() as s:
        policies = s.query(Policy).count()
        gaps = s.query(Gap).count()
        quizzes = s.query(Quiz).count()
    return templates.TemplateResponse("index.html", {
        "request": request, "policies": policies, "gaps": gaps, "quizzes": quizzes
    })

@app.get("/upload", response_class=HTMLResponse)
def upload_page(request: Request):
    return templates.TemplateResponse("upload.html", {"request": request})

@app.post("/upload")
async def upload_policy(request: Request, file: UploadFile):
    path = f"/tmp/{file.filename}"
    with open(path, "wb") as f:
        f.write(await file.read())
    text = extract_text_any(path)
    data = audit_policies(text)

    with get_session() as s:
        p = Policy(title=file.filename, content=text)
        s.add(p); s.commit(); s.refresh(p)
        for g in data.get("gaps", []):
            gp = Gap(
                risk=g.get("risk",""),
                reason=g.get("reason",""),
                suggested_policy_title=g.get("suggested_policy_title",""),
                suggested_controls=json.dumps(g.get("suggested_policy_controls",[]), ensure_ascii=False)
            )
            s.add(gp)
        s.commit()

    labels, values = coverage_to_chart_data(data.get("coverage", {}))
    return templates.TemplateResponse("gaps.html", {
        "request": request,
        "policies": data.get("policies", []),
        "coverage_labels": json.dumps(labels),
        "coverage_values": json.dumps(values),
        "gaps": data.get("gaps", [])
    })

@app.post("/quiz/generate")
async def quiz_generate():
    with get_session() as s:
        gaps = s.query(Gap).order_by(Gap.id.desc()).limit(10).all()
        gaps_json = [{"risk":g.risk,"reason":g.reason,"suggested_policy_title":g.suggested_policy_title} for g in gaps]
    items = make_quiz_from_gaps(gaps_json)
    with get_session() as s:
        q = Quiz(gaps_ref=json.dumps(gaps_json, ensure_ascii=False), items_json=json.dumps(items, ensure_ascii=False))
        s.add(q); s.commit(); s.refresh(q)
        quiz_id = q.id
    return RedirectResponse(f"/quiz/{quiz_id}", status_code=303)

@app.get("/quiz/{quiz_id}", response_class=HTMLResponse)
def quiz_page(request: Request, quiz_id: int):
    with get_session() as s:
        q = s.get(Quiz, quiz_id)
    items = json.loads(q.items_json)
    return templates.TemplateResponse("quiz.html", {"request": request, "quiz_id": quiz_id, "items": items})

@app.post("/quiz/{quiz_id}/submit", response_class=HTMLResponse)
async def quiz_submit(request: Request, quiz_id: int, username: str = Form(...)):
    form = await request.form()
    with get_session() as s:
        q = s.get(Quiz, quiz_id)
    items = json.loads(q.items_json)
    answers = [int(form.get(f"q{i}", 0)) for i in range(len(items))]
    score, details = grade_quiz(items, answers)
    with get_session() as s:
        r = QuizResult(quiz_id=quiz_id, username=username, score=score, detail_json=json.dumps(details, ensure_ascii=False))
        s.add(r); s.commit()
    return templates.TemplateResponse("quiz.html", {"request": request, "quiz_id": quiz_id, "items": items, "submitted": True, "score": score, "details": details})

@app.post("/report", response_class=PlainTextResponse)
async def generate_report():
    with get_session() as s:
        gaps = s.query(Gap).order_by(Gap.id.desc()).limit(10).all()
        gaps_list = [{"risk":g.risk,"reason":g.reason,"suggested_policy_title":g.suggested_policy_title} for g in gaps]
        policies = s.query(Policy).order_by(Policy.id.desc()).limit(1).all()
        latest_policy_title = policies[0].title if policies else "N/A"
    coverage = {"User":0,"Workstation":0,"LAN":0,"LAN-to-WAN":0,"WAN":0,"System/Application":0,"Remote Access":0}
    from app.ai.gemini_client import generate_text
    from app.ai.prompts import REPORT_PROMPT
    prompt = REPORT_PROMPT.format(
        policies=[latest_policy_title],
        coverage=coverage,
        gaps=gaps_list
    )
    md = generate_text(prompt).strip()
    return md
