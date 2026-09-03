"""
Promise-to-Pay Tracker agent.

Separate from the main bandit loop by design: if a customer replies to a
recovery message with something like "I'll pay tomorrow," that's a signal
worth tracking on its own timeline, independent of whether the Strategist
decides to try another channel. This agent logs the commitment and a single
follow-up date — it does NOT retry endlessly; one follow-up check, then done.

Intent detection uses a lightweight LLM call (cheap, low reasoning effort)
since "did this reply contain a payment promise" is a genuine language
understanding task, unlike Segmenter/Compliance which are pure lookups.
"""

from datetime import datetime, timedelta
from llm_client import chat
from models.schemas import PromiseToPay

INTENT_SYSTEM_PROMPT = """You detect whether a customer's message contains a promise to pay soon
(e.g. "I'll pay tomorrow", "will do it this weekend", "paying today evening").
Reply with EXACTLY one word: YES or NO. Nothing else."""

FOLLOW_UP_DELAY_DAYS = 2


def detect_promise(customer_reply: str) -> bool:
    result = chat(INTENT_SYSTEM_PROMPT, customer_reply, max_tokens=100, temperature=0.0)
    return result.strip().upper().startswith("YES")


def track_promise(case_id: str, customer_reply: str) -> PromiseToPay | None:
    """Returns a PromiseToPay record if a promise was detected, else None
    (meaning: no promise found, case continues through the normal bandit loop)."""
    if not detect_promise(customer_reply):
        return None

    now = datetime.utcnow()
    return PromiseToPay(
        case_id=case_id,
        promised_at=now,
        follow_up_at=now + timedelta(days=FOLLOW_UP_DELAY_DAYS),
    )