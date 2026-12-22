import secrets
from pathlib import Path

from fastapi import APIRouter, Depends, FastAPI, HTTPException
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app import db, demo_data
from app.config import settings
from app.poller import poll_once

app = FastAPI(title="AI customer support")
security = HTTPBasic(auto_error=False)


def is_admin(credentials: HTTPBasicCredentials | None) -> bool:
    return (
        credentials is not None
        and settings.dashboard_password != ""
        and secrets.compare_digest(
            credentials.username.encode(), settings.dashboard_username.encode()
        )
        and secrets.compare_digest(
            credentials.password.encode(), settings.dashboard_password.encode()
        )
    )


def require_login(credentials: HTTPBasicCredentials | None = Depends(security)) -> None:
    if not is_admin(credentials):
        raise HTTPException(status_code=401, detail="Wrong username or password")


def is_admin_or_demo(credentials: HTTPBasicCredentials | None = Depends(security)) -> bool:
    """Return True for valid admin credentials, False for anonymous demo visitors.

    Rejects explicitly supplied invalid credentials with 401.
    """
    if credentials is None:
        return False
    if not is_admin(credentials):
        raise HTTPException(status_code=401, detail="Wrong username or password")
    return True


class EntryUpdate(BaseModel):
    title: str
    content: str


public_api = APIRouter(prefix="/api")
admin_api = APIRouter(prefix="/api", dependencies=[Depends(require_login)])


@public_api.get("/session")
def session(admin: bool = Depends(is_admin_or_demo)) -> dict:
    return {"mode": "admin" if admin else "demo"}


@public_api.get("/events")
def events(admin: bool = Depends(is_admin_or_demo)) -> list[dict]:
    return db.list_events() if admin else demo_data.DEMO_EVENTS


@public_api.get("/tickets")
def tickets(admin: bool = Depends(is_admin_or_demo)) -> list[dict]:
    return db.list_tickets() if admin else demo_data.DEMO_TICKETS


@public_api.get("/tickets/{ticket_id}/messages")
def ticket_messages(ticket_id: int, admin: bool = Depends(is_admin_or_demo)) -> list[dict]:
    return db.list_messages(ticket_id) if admin else demo_data.DEMO_MESSAGES.get(ticket_id, [])


@public_api.get("/knowledge-base")
def knowledge_base(admin: bool = Depends(is_admin_or_demo)) -> list[dict]:
    return db.list_knowledge_base() if admin else demo_data.DEMO_KNOWLEDGE_BASE


@admin_api.get("/login")
def login() -> dict:
    return {"ok": True}


@admin_api.put("/knowledge-base/{entry_id}")
def update_entry(entry_id: int, update: EntryUpdate) -> dict:
    entry = db.update_knowledge_base_entry(entry_id, update.title, update.content)
    if entry is None:
        raise HTTPException(status_code=404, detail="Entry not found")
    return entry


@admin_api.post("/poll")
def poll() -> dict:
    return {"messages": poll_once()}


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


app.include_router(public_api)
app.include_router(admin_api)

# The built dashboard. Mounted last, so the API routes above take precedence.
dashboard = Path(__file__).resolve().parent.parent / "dashboard" / "dist"
if dashboard.exists():
    app.mount("/", StaticFiles(directory=dashboard, html=True), name="dashboard")