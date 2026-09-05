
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