from app.ai.rules import next_step, resolve_issue
from app.ai.schemas import Issue


def test_paddle_board_missing_accessory_requires_order_number() -> None:
    without_order = Issue(product="paddle-board", problem="missing-accessory")
    with_order = Issue(
        product="paddle-board",
        problem="missing-accessory",
        order_number="112-4839201-5528341",
    )
    assert resolve_issue(without_order) == "ask-details"
    assert resolve_issue(with_order) == "ship-part"


def test_paddle_board_slow_leak_flow() -> None:
    first_contact = Issue(product="paddle-board", problem="slow-leak", valve_checked=False)
    assert resolve_issue(first_contact) == "valve-check"

    missing_days = Issue(
        product="paddle-board",
        problem="slow-leak",
        valve_checked=True,
        order_number="112-7712093-1180045",
    )
    assert resolve_issue(missing_days) == "ask-details"

    within_warranty = Issue(
        product="paddle-board",
        problem="slow-leak",
        valve_checked=True,
        days_since_delivery=12,
        order_number="112-7712093-1180045",
    )
    assert resolve_issue(within_warranty) == "new-board"

    after_30_days = Issue(
        product="paddle-board",
        problem="slow-leak",
        valve_checked=True,
        days_since_delivery=45,
        order_number="112-7712093-1180045",
    )
    assert resolve_issue(after_30_days) == "patch-kit"


def test_paddle_board_seam_split_always_escalates() -> None:
    issue = Issue(product="paddle-board", problem="seam-split")
    assert next_step(issue) == "escalate"
    assert resolve_issue(issue) == "escalate"


def test_shelving_damaged_panels_thresholds() -> None:
    no_parts = Issue(
        product="shelving",
        problem="damaged-panels",
        order_number="112-5520341-0093312",
    )
    assert resolve_issue(no_parts) == "ask-details"

    two_parts = Issue(
        product="shelving",
        problem="damaged-panels",
        order_number="112-5520341-0093312",
        part_numbers=["HP-S3-01", "HP-S3-04"],
    )
    assert resolve_issue(two_parts) == "ship-panels"

    three_parts = Issue(
        product="shelving",
        problem="damaged-panels",
        order_number="112-5520341-0093312",
        part_numbers=["HP-S3-01", "HP-S3-02", "HP-S3-04"],
    )
    assert resolve_issue(three_parts) == "full-replacement"


def test_shelving_other_problems() -> None:
    assert (
        resolve_issue(
            Issue(
                product="shelving",
                problem="missing-hardware",
                order_number="112-0000000-0000001",
            )
        )
        == "ship-hardware-kit"
    )
    assert (
        resolve_issue(
            Issue(
                product="shelving",
                problem="wrong-finish",
                order_number="112-0000000-0000001",
            )
        )
        == "exchange"
    )
    assert (
        resolve_issue(
            Issue(
                product="shelving",
                problem="damaged-frame",
                order_number="112-0000000-0000001",
            )
        )
        == "full-replacement"
    )
