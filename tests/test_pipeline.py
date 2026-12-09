import base64

import pytest

from app import pipeline
from app.ai.schemas import Decision
from app.gmail import ESCALATED_LABEL, PROCESSED_LABEL


def _b64(text: str) -> str:
    return base64.urlsafe_b64encode(text.encode("utf-8")).decode("ascii")


class FakeGmail:
    def __init__(self, message: dict, thread: dict | None = None, escalated: bool = False) -> None:
        self.address = "support@harborandpine.com"
        self._message = message
        self._thread = thread or {"messages": [message]}
        self._escalated = escalated
        self.labels_added: list[tuple[str, str]] = []
        self.replies_sent: list[tuple[str, str]] = []

    def add_label(self, message_id: str, name: str) -> None:
        self.labels_added.append((message_id, name))

    def get_message(self, _message_id: str) -> dict:
        return self._message

    def get_thread(self, _thread_id: str) -> dict:
        return self._thread

    def is_escalated(self, _thread: dict) -> bool:
        return self._escalated

    def send_reply(self, message: dict, body: str) -> dict:
        self.replies_sent.append((message["id"], body))
        return {"id": "out-msg-1"}


def _customer_message(msg_id: str = "msg-1") -> dict:
    return {
        "id": msg_id,
        "threadId": "thread-1",
        "labelIds": ["INBOX"],
        "payload": {
            "headers": [
                {"name": "From", "value": "Alex <alex@example.com>"},
                {"name": "Subject", "value": "Board question"},
            ],
            "mimeType": "text/plain",
            "body": {"data": _b64("Which board for 80kg?")},
        },
    }


def test_handle_message_returns_early_when_already_claimed(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(pipeline.db, "start_event", lambda _id: None)
    gmail = FakeGmail(_customer_message())

    pipeline.handle_message(gmail, "msg-1")
    assert gmail.labels_added == [("msg-1", PROCESSED_LABEL)]


def test_handle_message_reply_updates_ticket_and_labels(monkeypatch: pytest.MonkeyPatch) -> None:
    finished: list[tuple[int, str, dict]] = []
    updated_tickets: list[tuple[int, str, str | None, str | None]] = []
    saved_messages: list[tuple[int, str, str]] = []

    monkeypatch.setattr(pipeline.db, "start_event", lambda _id: {"id": 10, "attempts": 1})
    monkeypatch.setattr(pipeline.db, "upsert_ticket", lambda *_args: 42)
    monkeypatch.setattr(
        pipeline.db,
        "save_message",
        lambda ticket_id, msg_id, direction, *_rest: saved_messages.append(
            (ticket_id, msg_id, direction)
        ),
    )
    monkeypatch.setattr(
        pipeline.db,
        "update_ticket",
        lambda tid, status, cat=None, prop=None: updated_tickets.append((tid, status, cat, prop)),
    )
    monkeypatch.setattr(
        pipeline.db,
        "finish_event",
        lambda eid, status, res: finished.append((eid, status, res)),
    )
    monkeypatch.setattr(
        pipeline,
        "decide",
        lambda *_args: Decision(
            action="reply",
            section="paddle-boards",
            reply="Go with the 10'6\" board.",
            reason="Weight match",
        ),
    )

    gmail = FakeGmail(_customer_message())
    pipeline.handle_message(gmail, "msg-1")

    assert gmail.replies_sent == [("msg-1", "Go with the 10'6\" board.")]
    assert gmail.labels_added == [("msg-1", PROCESSED_LABEL)]
    assert saved_messages == [(42, "msg-1", "in"), (42, "out-msg-1", "out")]
    assert updated_tickets == [(42, "answered", "paddle-boards", None)]
    assert finished[0][0:2] == (10, "processed")


def test_handle_message_escalate_adds_needs_human_label(monkeypatch: pytest.MonkeyPatch) -> None:
    updated_tickets: list[tuple[int, str, str | None, str | None]] = []

    monkeypatch.setattr(pipeline.db, "start_event", lambda _id: {"id": 11, "attempts": 1})
    monkeypatch.setattr(pipeline.db, "upsert_ticket", lambda *_args: 99)
    monkeypatch.setattr(pipeline.db, "save_message", lambda *_args: None)
    monkeypatch.setattr(
        pipeline.db,
        "update_ticket",
        lambda tid, status, cat=None, prop=None: updated_tickets.append((tid, status, cat, prop)),
    )
    monkeypatch.setattr(pipeline.db, "finish_event", lambda *_args: None)
    monkeypatch.setattr(
        pipeline,
        "decide",
        lambda *_args: Decision(
            action="escalate",
            section="shelving",
            reply="A colleague will follow up.",
            reason="Next step: ship-panels",
            proposed_action="ship-panels",
        ),
    )

    gmail = FakeGmail(_customer_message())
    pipeline.handle_message(gmail, "msg-1")

    assert gmail.labels_added == [("msg-1", ESCALATED_LABEL), ("msg-1", PROCESSED_LABEL)]
    assert updated_tickets == [(99, "escalated", "shelving", "ship-panels")]


def test_handle_message_marks_processed_after_max_attempts_on_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    failed: list[tuple[int, str]] = []
    monkeypatch.setattr(
        pipeline.db,
        "start_event",
        lambda _id: {"id": 12, "attempts": pipeline.MAX_ATTEMPTS},
    )
    monkeypatch.setattr(pipeline.db, "fail_event", lambda eid, err: failed.append((eid, err)))
    monkeypatch.setattr(
        pipeline,
        "process",
        lambda *_args: (_ for _ in ()).throw(RuntimeError("boom")),
    )

    gmail = FakeGmail(_customer_message())
    with pytest.raises(RuntimeError, match="boom"):
        pipeline.handle_message(gmail, "msg-1")

    assert failed == [(12, "boom")]
    assert gmail.labels_added == [("msg-1", PROCESSED_LABEL)]
