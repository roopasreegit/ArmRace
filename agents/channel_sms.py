"""
SMS channel agent.

Tone: short, direct, urgent — SMS has a character budget and gets read in
2 seconds on a lock screen. Deliberately terser and more action-oriented
than the Email agent's tone.
"""

from llm_client import chat
from models.schemas import RecoveryCase, DraftedMessage, Channel

SYSTEM_PROMPT = """You write SMS messages for a payment recovery system.
Write ONE short SMS (under 160 characters, no line breaks) telling a customer
their subscription payment failed and giving them a link to fix it. Be direct
and create mild urgency without being pushy or using ALL CAPS. No greeting,
no sign-off — just the message."""


def draft_sms(case: RecoveryCase, payment_link: str = "[PAYMENT_LINK]") -> DraftedMessage:
    user_prompt = (
        f"Payment of INR {case.amount_due:.2f} failed ({case.failure_reason.value.replace('_', ' ')}). "
        f"Attempt #{case.contact_count + 1} of 3. Link: {payment_link}"
    )
    content = chat(SYSTEM_PROMPT, user_prompt, max_tokens=400, temperature=0.6)
    return DraftedMessage(case_id=case.case_id, channel=Channel.SMS, content=content)
