import base64

from app.gmail import format_thread, get_body, get_headers, has_attachments, strip_quoted


def _b64(text: str) -> str:
    return base64.urlsafe_b64encode(text.encode("utf-8")).decode("ascii")


def test_get_headers_lowercases_names() -> None:
    msg = {
        "payload": {
            "headers": [
                {"name": "From", "value": "Jane <jane@example.com>"},
                {"name": "Subject", "value": "Help"},
            ]
        }
    }
    assert get_headers(msg) == {"from": "Jane <jane@example.com>", "subject": "Help"}


def test_get_body_reads_nested_plain_text_or_falls_back_to_snippet() -> None:
    multipart = {
        "snippet": "fallback",
        "payload": {
            "mimeType": "multipart/alternative",
            "parts": [
                {"mimeType": "text/html", "body": {"data": _b64("<p>Hi</p>")}},
                {"mimeType": "text/plain", "body": {"data": _b64("Hello plain text")}},
            ],
        },
    }
    assert get_body(multipart) == "Hello plain text"

    snippet_only = {"snippet": "Snippet preview", "payload": {"mimeType": "text/html", "parts": []}}
    assert get_body(snippet_only) == "Snippet preview"


def test_has_attachments_detects_nested_filename() -> None:
    without_att = {"payload": {"parts": [{"mimeType": "text/plain", "filename": ""}]}}
    with_att = {
        "payload": {
            "parts": [
                {"mimeType": "text/plain", "filename": ""},
                {"mimeType": "image/jpeg", "filename": "damage.jpg"},
            ]
        }
    }
    assert not has_attachments(without_att)
    assert has_attachments(with_att)


def test_strip_quoted_removes_reply_history() -> None:
    raw = "Yes, I tightened the valve.\n\n> Earlier quote\nOn Mon, Jan 1, Support wrote:\nOld text"
    assert strip_quoted(raw) == "Yes, I tightened the valve."


def test_format_thread_labels_roles_chronologically() -> None:
    thread = {
        "messages": [
            {
                "payload": {
                    "headers": [
                        {"name": "Subject", "value": "Board leak"},
                        {"name": "From", "value": "Mia <mia@example.com>"},
                    ],
                    "mimeType": "text/plain",
                    "body": {"data": _b64("My board leaks.")},
                }
            },
            {
                "payload": {
                    "headers": [
                        {"name": "Subject", "value": "Re: Board leak"},
                        {"name": "From", "value": "support@harborandpine.com"},
                    ],
                    "mimeType": "text/plain",
                    "body": {"data": _b64("Please check the valve.")},
                }
            },
        ]
    }
    formatted = format_thread(thread, "support@harborandpine.com")
    assert formatted.startswith("Subject: Board leak")
    assert "Customer (Mia <mia@example.com>):\nMy board leaks." in formatted
    assert "Harbor & Pine support (support@harborandpine.com):\nPlease check the valve." in formatted
