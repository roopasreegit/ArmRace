"""
Razorpay API wrapper — test-mode only.

Reads RAZORPAY_KEY_ID / RAZORPAY_KEY_SECRET from environment. 

Two functions, matching the two real Razorpay touchpoints in ArmRace:
  1. create_payment_link() — used by channel agents so the link in an
     email/SMS/voice-followup is a real, clickable Razorpay test-mode link.
  2. check_payment_status() — used by the Verifier agent to check whether
     a specific payment actually went through.
"""

import os
import razorpay

_client: razorpay.Client | None = None


def get_client() -> razorpay.Client:
    global _client
    if _client is None:
        key_id = os.environ.get("RAZORPAY_KEY_ID")
        key_secret = os.environ.get("RAZORPAY_KEY_SECRET")
        if not key_id or not key_secret:
            raise RuntimeError(
                "RAZORPAY_KEY_ID / RAZORPAY_KEY_SECRET not set. "
                "Set them as environment variables (test-mode keys from your "
                "Razorpay dashboard) — never hardcode them in source."
            )
        _client = razorpay.Client(auth=(key_id, key_secret))
    return _client


def create_payment_link(case_id: str, amount_rupees: float, customer_note: str = "") -> str:
    """Creates a real Razorpay test-mode Payment Link and returns its short URL.
    amount must be in paise (INR * 100) per Razorpay's API convention."""
    client = get_client()
    link = client.payment_link.create({
        "amount": int(round(amount_rupees * 100)),
        "currency": "INR",
        "description": f"Subscription payment recovery — case {case_id}",
        "reference_id": case_id,
        "notes": {"case_id": case_id, "note": customer_note},
        "callback_url": "https://example.com/payment-callback",  # placeholder for demo
        "callback_method": "get",
    })
    return link["short_url"]


def check_payment_status(payment_link_id: str) -> str:
    """Returns the Razorpay-reported status of a payment link:
    'created' | 'paid' | 'expired' | 'cancelled'."""
    client = get_client()
    link = client.payment_link.fetch(payment_link_id)
    return link["status"]