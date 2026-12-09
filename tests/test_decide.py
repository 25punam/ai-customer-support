import pytest
from pydantic_ai import ModelRetry, RunContext
from pydantic_ai.models.test import TestModel
from pydantic_ai.usage import RunUsage

from app.ai import decide as decide_module
from app.ai.agent import check_reply
from app.ai.schemas import AgentReply, Classification, Issue


def _make_classification(**overrides: object) -> Classification:
    data: dict[str, object] = {
        "section": "paddle-boards",
        "language": "English",
        "needs_human": False,
        "ignore": False,
        "reason": "Customer asked about board sizing.",
        "acknowledgement": "Thanks for reaching out. A colleague will reply within one business day.",
    }
    data.update(overrides)
    return Classification(**data)


def _make_reply(**overrides: object) -> AgentReply:
    data: dict[str, object] = {
        "action": "reply",
        "reply": "For 90 kg, we recommend the 11' board.",
        "reasoning": "Matched weight guide in paddle-boards.",
        "enough_information": True,
        "promises_an_action": False,
        "issue": None,
    }
    data.update(overrides)
    return AgentReply(**data)


def test_decide_escalates_when_has_attachments(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(decide_module, "classify", lambda _: _make_classification())
    called = False

    def fail_if_called(*_args: object) -> AgentReply:
        nonlocal called
        called = True
        return _make_reply()

    monkeypatch.setattr(decide_module, "write_reply", fail_if_called)

    decision = decide_module.decide("Subject: Photo\n\nSee attached.", has_attachments=True)
    assert decision.action == "escalate"
    assert decision.reason == "The email has attachments"
    assert not called


def test_decide_ignores_non_customer_emails(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        decide_module,
        "classify",
        lambda _: _make_classification(section="other", ignore=True, reason="Security OTP"),
    )

    decision = decide_module.decide("Your verification code is 123456")
    assert decision.action == "ignore"
    assert decision.reply == ""


def test_decide_escalates_when_needs_human(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        decide_module,
        "classify",
        lambda _: _make_classification(needs_human=True, reason="Customer requested a call"),
    )

    decision = decide_module.decide("Please call me")
    assert decision.action == "escalate"
    assert decision.reason == "Customer requested a call"


def test_decide_escalates_when_promises_action(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(decide_module, "classify", lambda _: _make_classification())
    monkeypatch.setattr(
        decide_module,
        "write_reply",
        lambda *_args: _make_reply(promises_an_action=True),
    )

    decision = decide_module.decide("Can you ship a pump?")
    assert decision.action == "escalate"
    assert decision.reason == "The reply promises an action"


def test_decide_escalates_when_insufficient_kb_info(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(decide_module, "classify", lambda _: _make_classification())
    monkeypatch.setattr(
        decide_module,
        "write_reply",
        lambda *_args: _make_reply(enough_information=False),
    )

    decision = decide_module.decide("Do you sell gift cards?")
    assert decision.action == "escalate"
    assert decision.reason == "The knowledge base does not answer this"


def test_decide_uses_rules_and_normalizes_section_from_issue(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        decide_module,
        "classify",
        lambda _: _make_classification(section="shipping"),
    )
    monkeypatch.setattr(
        decide_module,
        "write_reply",
        lambda *_args: _make_reply(
            issue=Issue(
                product="shelving",
                problem="damaged-panels",
                order_number="112-5520341-0093312",
                part_numbers=["HP-S3-04"],
            )
        ),
    )

    decision = decide_module.decide("Panel 4 cracked. Order 112-5520341-0093312.")
    assert decision.action == "escalate"
    assert decision.section == "shelving"
    assert decision.proposed_action == "ship-panels"


def test_decide_replies_for_customer_step(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(decide_module, "classify", lambda _: _make_classification())
    monkeypatch.setattr(
        decide_module,
        "write_reply",
        lambda *_args: _make_reply(
            reply="Please share your order number so we can look into the missing pump.",
            issue=Issue(product="paddle-board", problem="missing-accessory"),
        ),
    )

    decision = decide_module.decide("My pump is missing.")
    assert decision.action == "reply"
    assert decision.section == "paddle-boards"
    assert "order number" in decision.reply


def test_check_reply_validator_rejects_empty_and_ai_mentions() -> None:
    ctx = RunContext(deps=None, model=TestModel(), usage=RunUsage())

    with pytest.raises(ModelRetry):
        check_reply(ctx, _make_reply(reply="   "))

    with pytest.raises(ModelRetry):
        check_reply(ctx, _make_reply(reply="According to our knowledge base, try tightening it."))

    with pytest.raises(ModelRetry):
        check_reply(ctx, _make_reply(reply="As an AI assistant, I can help."))

    valid = _make_reply(reply="Please tighten the valve and let us know.")
    assert check_reply(ctx, valid) == valid
