from email.utils import parseaddr

IGNORED_LABELS = {"SENT", "CATEGORY_PROMOTIONS", "CATEGORY_SOCIAL", "CATEGORY_UPDATES"}
AUTOMATED_PREFIXES = ("noreply@", "no-reply@", "donotreply@", "do-not-reply@", "notifications@")


def skip_reason(message: dict, headers: dict[str, str], own_address: str) -> str | None:
    """Return why the bot must not answer this message, or None when it may."""
    labels = set(message.get("labelIds", []))
    if "SENT" in labels:
        return "sent by us"
    if labels & IGNORED_LABELS:
        return "ignored gmail category"
    sender = parseaddr(headers.get("from", ""))[1].lower()
    if sender == own_address.lower():
        return "from our own address"
    if sender.startswith(AUTOMATED_PREFIXES):
        return "automated sender"
    if "list-unsubscribe" in headers:
        return "mailing list or marketing email"
    auto_submitted = headers.get("auto-submitted", "no").strip().lower()
    if auto_submitted != "no":
        return f"auto-submitted: {auto_submitted}"
    if headers.get("precedence", "").strip().lower() in {"bulk", "list", "junk"}:
        return "bulk or list mail"
    return None