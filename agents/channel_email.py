"""
Email channel agent.

Tone: professional, slightly formal, detail-oriented — email is the
channel for customers who want documentation and don't mind a bit of
length. This is deliberately DIFFERENT from the SMS agent's tone (short,
urgent) and the Voice agent's tone (conversational, spoken) — the whole
point of the bandit having 3 distinct arms is that the arms actually
behave differently, not just render on different channels with the same content.
"""

from llm_client import chat
from models.schemas import RecoveryCase, DraftedMessage, Channel

SYSTEM_PROMPT = """You are a payment recovery specialist writing on behalf of a subscription business.
Write a short, professional email (under 100 words) to a customer whose payment failed.
Tone: polite, clear, slightly formal. Explain briefly what happened, and give one clear
call to action (update payment method / retry payment). Never sound desperate or use
guilt-tripping language. Do not include a subject line, just the email body."""


def draft_email(case: RecoveryCase, payment_link: str = "[PAYMENT_LINK]") -> DraftedMessage:
    user_prompt = (
        f"Customer's first name: {case.customer_name}. "
        f"Customer's subscription payment of INR {case.amount_due:.2f} failed. "
        f"Reason: {case.failure_reason.value.replace('_', ' ')}. "
        f"This is contact attempt #{case.contact_count + 1} of 3. "
        f"Payment link to include: {payment_link}"
    )
    content = chat(SYSTEM_PROMPT, user_prompt, max_tokens=200, temperature=0.6)
    return DraftedMessage(case_id=case.case_id, channel=Channel.EMAIL, content=content)
