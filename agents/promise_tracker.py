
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
    if not detect_promise(customer_reply):
        return None

    now = datetime.utcnow()
    return PromiseToPay(
        case_id=case_id,
        promised_at=now,
        follow_up_at=now + timedelta(days=FOLLOW_UP_DELAY_DAYS),
    )