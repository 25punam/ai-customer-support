"""Sample Harbor & Pine data served to unauthenticated visitors in public read-only demo mode."""

DEMO_EVENTS: list[dict] = [
    {
        "id": 107,
        "gmail_message_id": "demo-msg-107",
        "status": "processed",
        "attempts": 1,
        "error": None,
        "created_at": "2026-12-22T07:12:00Z",
    },
    {
        "id": 106,
        "gmail_message_id": "demo-msg-106",
        "status": "processed",
        "attempts": 1,
        "error": None,
        "created_at": "2026-12-22T06:40:00Z",
    },
    {
        "id": 105,
        "gmail_message_id": "demo-msg-105",
        "status": "skipped",
        "attempts": 1,
        "error": None,
        "created_at": "2026-12-22T05:55:00Z",
    },
    {
        "id": 104,
        "gmail_message_id": "demo-msg-104",
        "status": "processed",
        "attempts": 1,
        "error": None,
        "created_at": "2026-12-21T21:18:00Z",
    },
    {
        "id": 103,
        "gmail_message_id": "demo-msg-103",
        "status": "processed",
        "attempts": 1,
        "error": None,
        "created_at": "2026-12-21T18:04:00Z",
    },
    {
        "id": 102,
        "gmail_message_id": "demo-msg-102",
        "status": "failed",
        "attempts": 3,
        "error": "Temporary upstream rate limit while classifying email (sample event)",
        "created_at": "2026-12-21T14:32:00Z",
    },
    {
        "id": 101,
        "gmail_message_id": "demo-msg-101",
        "status": "skipped",
        "attempts": 1,
        "error": None,
        "created_at": "2026-12-21T11:09:00Z",
    },
]

DEMO_TICKETS: list[dict] = [
    {
        "id": 1,
        "subject": "Slow air leak on 11' All-round paddle board",
        "customer_email": "maya.patel@example.com",
        "category": "paddle-boards",
        "status": "answered",
        "proposed_action": None,
        "updated_at": "2026-12-22T07:12:00Z",
    },
    {
        "id": 2,
        "subject": "Missing center fin from my order #114-8829103-4412",
        "customer_email": "daniel.rivera@example.com",
        "category": "paddle-boards",
        "status": "escalated",
        "proposed_action": "ship-part (PB-FIN)",
        "updated_at": "2026-12-22T06:40:00Z",
    },
    {
        "id": 3,
        "subject": "Garage shelving unit arrived with 2 bent brackets",
        "customer_email": "claire.nguyen@example.com",
        "category": "shelving",
        "status": "escalated",
        "proposed_action": "ship-hardware-kit",
        "updated_at": "2026-12-21T21:18:00Z",
    },
    {
        "id": 4,
        "subject": "Which paddle board size for a 95 kg rider?",
        "customer_email": "thomas.miller@example.com",
        "category": "paddle-boards",
        "status": "answered",
        "proposed_action": None,
        "updated_at": "2026-12-21T18:04:00Z",
    },
    {
        "id": 5,
        "subject": "Can you check tracking for my Amazon delivery?",
        "customer_email": "sofia.lopez@example.com",
        "category": "shipping",
        "status": "answered",
        "proposed_action": None,
        "updated_at": "2026-12-21T15:20:00Z",
    },
]

DEMO_MESSAGES: dict[int, list[dict]] = {
    1: [
        {
            "id": 1001,
            "direction": "in",
            "from_address": "maya.patel@example.com",
            "body": (
                "Hi Harbor & Pine team,\n\n"
                "My 11' All-round board seems to lose about 4 PSI over 24 hours. "
                "I just took it out twice last weekend. Is there something I should check first?"
            ),
            "created_at": "2026-12-22T07:10:00Z",
        },
        {
            "id": 1002,
            "direction": "out",
            "from_address": "support@harborandpine.example.com",
            "body": (
                "Hi Maya,\n\n"
                "Thanks for reaching out. Most slow leaks come from a slightly loose valve core rather "
                "than the board itself. Could you try this quick valve check?\n\n"
                "1. Inflate the board to 15 PSI.\n"
                "2. Spray soapy water around the valve — bubbles show if air is escaping there.\n"
                "3. Use the valve wrench from your bag and turn the valve core a quarter turn clockwise.\n"
                "4. Spray again to confirm, then check the pressure after 24 hours.\n\n"
                "If it still loses more than 2 PSI in 24 hours, reply with your order number, board size, "
                "and how many days ago it arrived so a colleague can take the next step.\n\n"
                "Best,\nHarbor & Pine Support"
            ),
            "created_at": "2026-12-22T07:12:00Z",
        },
    ],
    2: [
        {
            "id": 2001,
            "direction": "in",
            "from_address": "daniel.rivera@example.com",
            "body": (
                "Hello,\n\n"
                "I received my 10'6\" All-round paddle board yesterday (Order #114-8829103-4412), "
                "and everything is in the bag except the removable center fin (PB-FIN). "
                "Can you send one out?"
            ),
            "created_at": "2026-12-22T06:38:00Z",
        },
        {
            "id": 2002,
            "direction": "out",
            "from_address": "support@harborandpine.example.com",
            "body": (
                "Hi Daniel,\n\n"
                "Sorry the center fin was missing from your order. Since you already shared your "
                "order number and part number (PB-FIN), I have passed this to a colleague to arrange "
                "the replacement fin shipment. You do not need to return the board.\n\n"
                "A team member will follow up with the next update.\n\n"
                "Best,\nHarbor & Pine Support"
            ),
            "created_at": "2026-12-22T06:40:00Z",
        },
    ],
    3: [
        {
            "id": 3001,
            "direction": "in",
            "from_address": "claire.nguyen@example.com",
            "body": (
                "Hi,\n\n"
                "Two of the corner brackets in my 5-tier steel shelving unit arrived bent. "
                "Order #112-5541209-7781. All the panels look fine."
            ),
            "created_at": "2026-12-21T21:15:00Z",
        },
        {
            "id": 3002,
            "direction": "out",
            "from_address": "support@harborandpine.example.com",
            "body": (
                "Hi Claire,\n\n"
                "Thanks for letting us know about the bent brackets on order #112-5541209-7781. "
                "I have escalated this to a colleague so they can review the order and arrange a "
                "replacement hardware kit. You will hear back from our team shortly.\n\n"
                "Best,\nHarbor & Pine Support"
            ),
            "created_at": "2026-12-21T21:18:00Z",
        },
    ],
    4: [
        {
            "id": 4001,
            "direction": "in",
            "from_address": "thomas.miller@example.com",
            "body": (
                "Hi there, I weigh around 95 kg and plan to paddle on calm lakes with a small dry bag. "
                "Should I choose the 10'6\" or the 11' All-round board?"
            ),
            "created_at": "2026-12-21T18:02:00Z",
        },
        {
            "id": 4002,
            "direction": "out",
            "from_address": "support@harborandpine.example.com",
            "body": (
                "Hi Thomas,\n\n"
                "The 11' All-round is the best fit for you. The 10'6\" All-round is rated for riders "
                "up to 85 kg, while the 11' All-round supports up to 110 kg including gear and offers "
                "our highest stability on calm lakes.\n\n"
                "Enjoy getting out on the water!\n\n"
                "Best,\nHarbor & Pine Support"
            ),
            "created_at": "2026-12-21T18:04:00Z",
        },
    ],
    5: [
        {
            "id": 5001,
            "direction": "in",
            "from_address": "sofia.lopez@example.com",
            "body": (
                "Hi, my package is supposed to arrive tomorrow. Can you update my delivery "
                "address or share the live tracking number?"
            ),
            "created_at": "2026-12-21T15:18:00Z",
        },
        {
            "id": 5002,
            "direction": "out",
            "from_address": "support@harborandpine.example.com",
            "body": (
                "Hi Sofia,\n\n"
                "All Harbor & Pine orders are shipped directly by Amazon, so we cannot view live "
                "tracking or change delivery addresses. You can check the latest delivery status and "
                "manage delivery options inside Your Orders on Amazon.\n\n"
                "Best,\nHarbor & Pine Support"
            ),
            "created_at": "2026-12-21T15:20:00Z",
        },
    ],
}

DEMO_KNOWLEDGE_BASE: list[dict] = [
    {
        "id": 1,
        "section": "paddle-boards",
        "title": "Sizes",
        "content": (
            "We sell three inflatable paddle boards. Pick the size by rider weight, including any gear.\n"
            "- 10'6\" All-round: riders up to 85 kg. Best for beginners and calm water.\n"
            "- 11' All-round: riders up to 110 kg. The most stable board, also good for two light riders.\n"
            "- 12'6\" Touring: riders up to 130 kg. Faster and longer, for trips and experienced paddlers.\n"
            "A rider between two sizes should take the larger board."
        ),
    },
    {
        "id": 2,
        "section": "paddle-boards",
        "title": "Valve check for slow leaks",
        "content": (
            "Most slow leaks come from a loose valve core, not from the board. Ask the customer to do this first:\n"
            "1. Inflate the board to 15 PSI.\n"
            "2. Spray soapy water on the valve. Bubbles mean air escapes there.\n"
            "3. Put the valve wrench on the valve core and turn it a quarter turn clockwise.\n"
            "4. Spray again, then check the pressure after 24 hours.\n"
            "If the board still loses more than 2 PSI in 24 hours, ask for the order number, the board size, "
            "and how many days ago the board arrived."
        ),
    },
    {
        "id": 3,
        "section": "paddle-boards",
        "title": "What is in the box",
        "content": (
            "Every board comes with: the board, a 3-piece adjustable paddle, a double-action hand pump "
            "with gauge, a removable center fin, a coiled leash, a valve wrench, and a carry bag.\n"
            "Part numbers: fin PB-FIN, pump PB-PUMP, paddle PB-PADDLE, leash PB-LEASH, "
            "valve wrench PB-WRENCH, carry bag PB-BAG."
        ),
    },
    {
        "id": 4,
        "section": "shelving",
        "title": "Damaged or missing parts",
        "content": (
            "If hardware or brackets are bent or missing, collect the order number and part description "
            "and escalate to a colleague for a replacement hardware kit.\n"
            "Never promise a shipment date or replacement directly in the automated reply."
        ),
    },
    {
        "id": 5,
        "section": "shipping",
        "title": "Orders",
        "content": (
            "Amazon ships every order. Delivery dates and tracking are in Your Orders on Amazon. "
            "We cannot see or change an Amazon delivery."
        ),
    },
    {
        "id": 6,
        "section": "shipping",
        "title": "Replacement parts",
        "content": (
            "Replacement parts and kits ship from our own warehouse, free of charge. "
            "They leave within 2 business days and arrive in 3 to 7 business days. "
            "The customer receives a tracking link by email when the parcel leaves."
        ),
    },
    {
        "id": 7,
        "section": "escalation-rules",
        "title": "When to escalate",
        "content": (
            "Always escalate emails with attachments, split seams, refunds, missing or damaged parts "
            "requiring shipment, or any request that needs a human promise or date."
        ),
    },
]
