"""
Verifier agent — closes the loop.

Two modes, used for two different honest purposes:

  verify_real(payment_link_id) — calls the REAL Razorpay API to check a
  link's status. Use this for the handful of real test-mode links you
  create and click through yourself during the demo.

  verify_simulated(segment, channel) — uses the hidden ground-truth
  probability (never seen by the Strategist) to decide recovered/not,
  standing in for "wait a few days and see if the customer paid." This
  is what runs across the full 150-case synthetic batch, since a 3-day
  build can't wait for real customers to act on 150 real payment links.

State this split plainly in your README — it's a deliberate, defensible
scope decision, not something to obscure.
"""

from models.schemas import Segment, Channel, Outcome
from razorpay_client import check_payment_status
from generate_data import simulate_outcome


def verify_real(case_id: str, channel: Channel, segment: Segment,
                 payment_link_id: str, amount_due: float) -> Outcome:
    status = check_payment_status(payment_link_id)
    recovered = status == "paid"
    return Outcome(
        case_id=case_id,
        channel=channel,
        segment=segment,
        recovered=recovered,
        amount_recovered=amount_due if recovered else 0.0,
    )


def verify_simulated(case_id: str, channel: Channel, segment: Segment, amount_due: float) -> Outcome:
    recovered = simulate_outcome(segment, channel)
    return Outcome(
        case_id=case_id,
        channel=channel,
        segment=segment,
        recovered=recovered,
        amount_recovered=amount_due if recovered else 0.0,
    )