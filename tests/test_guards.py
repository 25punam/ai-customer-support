import pytest

from app.guards import skip_reason


def test_allows_normal_customer_email() -> None:
    message = {"labelIds": ["INBOX", "UNREAD"]}
    headers = {"from": "Jane Doe <jane@example.com>", "subject": "Board question"}
    assert skip_reason(message, headers, "support@harborandpine.com") is None


@pytest.mark.parametrize(
    ("labels", "expected"),
    [
        (["SENT"], "sent by us"),
        (["INBOX", "CATEGORY_PROMOTIONS"], "ignored gmail category"),
        (["INBOX", "CATEGORY_SOCIAL"], "ignored gmail category"),
        (["INBOX", "CATEGORY_UPDATES"], "ignored gmail category"),
    ],
)
def test_skips_ignored_labels(labels: list[str], expected: str) -> None:
    message = {"labelIds": labels}
    headers = {"from": "customer@example.com"}
    assert skip_reason(message, headers, "support@harborandpine.com") == expected


def test_skips_own_address_case_insensitive() -> None:
    message = {"labelIds": ["INBOX"]}
    headers = {"from": "Harbor & Pine <Support@HarborAndPine.com>"}
    assert skip_reason(message, headers, "support@harborandpine.com") == "from our own address"


@pytest.mark.parametrize(
    "sender",
    [
        "noreply@amazon.com",
        "no-reply@example.com",
        "donotreply@service.com",
        "do-not-reply@service.com",
        "notifications@github.com",
    ],
)
def test_skips_automated_senders(sender: str) -> None:
    message = {"labelIds": ["INBOX"]}
    headers = {"from": sender}
    assert skip_reason(message, headers, "support@harborandpine.com") == "automated sender"


def test_skips_list_unsubscribe() -> None:
    message = {"labelIds": ["INBOX"]}
    headers = {"from": "news@shop.com", "list-unsubscribe": "<mailto:unsub@shop.com>"}
    assert (
        skip_reason(message, headers, "support@harborandpine.com")
        == "mailing list or marketing email"
    )


def test_skips_auto_submitted_headers() -> None:
    message = {"labelIds": ["INBOX"]}
    headers = {"from": "mailer@example.com", "auto-submitted": "auto-replied"}
    assert skip_reason(message, headers, "support@harborandpine.com") == "auto-submitted: auto-replied"


@pytest.mark.parametrize("precedence", ["bulk", "list", "junk"])
def test_skips_bulk_precedence(precedence: str) -> None:
    message = {"labelIds": ["INBOX"]}
    headers = {"from": "digest@example.com", "precedence": precedence}
    assert skip_reason(message, headers, "support@harborandpine.com") == "bulk or list mail"
