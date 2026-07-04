from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

from app.models import NegotiationRequest, RegisterRequest, LoginRequest
from app.orchestrator import run_negotiation
from app.database import init_db, save_report, list_reports_for_user, get_report
from app.auth import register, login, logout, get_current_username

app = FastAPI(
    title="Multi-Agent SDG Budget Negotiator",
    description="Five SDG-focused AI agents debate a city budget, mediated by a neutral Mediator Agent.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()

STATIC_DIR = os.path.join(os.path.dirname(__file__), "..", "static")


@app.get("/health")
def health():
    """Used by the keep-alive cron job so the free Render instance doesn't sleep."""
    return {"status": "ok"}


@app.get("/")
def serve_frontend():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


# ---------- Auth ----------

@app.post("/auth/register")
def auth_register(payload: RegisterRequest):
    token = register(payload.username, payload.password)
    return {"token": token, "username": payload.username.strip().lower()}


@app.post("/auth/login")
def auth_login(payload: LoginRequest):
    token = login(payload.username, payload.password)
    return {"token": token, "username": payload.username.strip().lower()}


@app.post("/auth/logout")
def auth_logout(authorization: str = Header(default=None)):
    if authorization and authorization.startswith("Bearer "):
        token = authorization.removeprefix("Bearer ").strip()
        logout(token)
    return {"status": "logged out"}


# ---------- Negotiation (requires login) ----------

@app.post("/negotiate")
def negotiate(payload: NegotiationRequest, username: str = Depends(get_current_username)):
    try:
        result = run_negotiation(
            city=payload.city,
            population=payload.population,
            total_budget_crore=payload.total_budget_crore,
            problems=payload.problems,
        )
        report_id = save_report(
            username=username,
            city=payload.city,
            request_data=payload.model_dump(),
            result_data=result,
        )
        result["report_id"] = report_id
        return result
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/reports")
def get_my_reports(username: str = Depends(get_current_username)):
    """Returns saved report summaries (id, city, date) for the logged-in user only."""
    return list_reports_for_user(username)


@app.get("/reports/{report_id}")
def get_single_report(report_id: int, username: str = Depends(get_current_username)):
    """Returns one full saved report - only if it belongs to the logged-in user."""
    report = get_report(report_id, username)
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found.")
    return report


# Mount static assets after routes above so "/" still serves index.html explicitly
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
