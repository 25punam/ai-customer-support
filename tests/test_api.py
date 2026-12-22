import pytest
from fastapi.testclient import TestClient

from app import main
from app.config import settings

client = TestClient(main.app)
AUTH = ("admin", "test-password")


def test_health_is_public() -> None:
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_api_requires_basic_auth(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "dashboard_username", "admin")
    monkeypatch.setattr(settings, "dashboard_password", "test-password")

    assert client.get("/api/login").status_code == 401
    assert client.get("/api/login", auth=("admin", "wrong")).status_code == 401
    assert client.put("/api/knowledge-base/1", json={"title": "x", "content": "y"}).status_code == 401
    assert client.post("/api/poll").status_code == 401

    ok = client.get("/api/login", auth=AUTH)
    assert ok.status_code == 200
    assert ok.json() == {"ok": True}


def test_empty_dashboard_password_blocks_all_logins(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "dashboard_password", "")
    assert client.get("/api/login", auth=("admin", "")).status_code == 401


def test_unauthenticated_reads_return_demo_data_without_touching_db(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(settings, "dashboard_username", "admin")
    monkeypatch.setattr(settings, "dashboard_password", "test-password")

    def fail_if_called(*_args, **_kwargs):
        raise AssertionError("Database or poller must not be called in demo mode")

    monkeypatch.setattr(main.db, "list_events", fail_if_called)
    monkeypatch.setattr(main.db, "list_tickets", fail_if_called)
    monkeypatch.setattr(main.db, "list_messages", fail_if_called)
    monkeypatch.setattr(main.db, "list_knowledge_base", fail_if_called)
    monkeypatch.setattr(main.db, "update_knowledge_base_entry", fail_if_called)
    monkeypatch.setattr(main, "poll_once", fail_if_called)

    assert client.get("/api/session").json() == {"mode": "demo"}
    assert client.get("/api/events").json() == main.demo_data.DEMO_EVENTS
    assert client.get("/api/tickets").json() == main.demo_data.DEMO_TICKETS
    assert client.get("/api/tickets/1/messages").json() == main.demo_data.DEMO_MESSAGES[1]
    assert client.get("/api/knowledge-base").json() == main.demo_data.DEMO_KNOWLEDGE_BASE

    # Explicitly wrong credentials must be rejected with 401
    assert client.get("/api/session", auth=("admin", "wrong")).status_code == 401
    assert client.get("/api/events", auth=("admin", "wrong")).status_code == 401
    assert client.get("/api/tickets", auth=("admin", "wrong")).status_code == 401

    # Mutations stay protected
    assert client.put("/api/knowledge-base/1", json={"title": "x", "content": "y"}).status_code == 401
    assert client.post("/api/poll").status_code == 401


def test_api_endpoints_delegate_to_db_and_poller(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "dashboard_username", "admin")
    monkeypatch.setattr(settings, "dashboard_password", "test-password")

    monkeypatch.setattr(main.db, "list_events", lambda: [{"id": 1, "status": "processed"}])
    monkeypatch.setattr(main.db, "list_tickets", lambda: [{"id": 2, "status": "answered"}])
    monkeypatch.setattr(main.db, "list_messages", lambda tid: [{"id": 3, "ticket_id": tid}])
    monkeypatch.setattr(
        main.db,
        "list_knowledge_base",
        lambda: [{"id": 4, "section": "shipping", "title": "Times", "content": "3-5 days"}],
    )
    monkeypatch.setattr(
        main.db,
        "update_knowledge_base_entry",
        lambda entry_id, title, content: (
            {"id": entry_id, "title": title, "content": content} if entry_id == 4 else None
        ),
    )
    monkeypatch.setattr(main, "poll_once", lambda: 5)

    assert client.get("/api/session", auth=AUTH).json() == {"mode": "admin"}
    assert client.get("/api/events", auth=AUTH).json() == [{"id": 1, "status": "processed"}]
    assert client.get("/api/tickets", auth=AUTH).json() == [{"id": 2, "status": "answered"}]
    assert client.get("/api/tickets/2/messages", auth=AUTH).json() == [{"id": 3, "ticket_id": 2}]
    assert client.get("/api/knowledge-base", auth=AUTH).json()[0]["section"] == "shipping"

    updated = client.put(
        "/api/knowledge-base/4",
        json={"title": "Shipping", "content": "2-4 days"},
        auth=AUTH,
    )
    assert updated.status_code == 200
    assert updated.json()["content"] == "2-4 days"

    missing = client.put(
        "/api/knowledge-base/999",
        json={"title": "None", "content": "None"},
        auth=AUTH,
    )
    assert missing.status_code == 404

    polled = client.post("/api/poll", auth=AUTH)
    assert polled.status_code == 200
    assert polled.json() == {"messages": 5}
