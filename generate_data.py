"""
Synthetic data generator for ArmRace.

DESIGN DECISION (state this explicitly in your README/demo):
We bake a HIDDEN ground-truth recovery probability for every
(segment, channel) pair. The Strategist agent never sees these numbers —
it only sees outcomes (recovered / not recovered) after acting. This is
what lets you HONESTLY demonstrate the bandit "learning": you can prove,
by comparing final bandit allocation to the hidden ground truth, that it
converged toward the actually-best channel per segment.

Without a hidden ground truth, you have no way to verify the bandit is
doing anything real — you'd just be trusting random outcomes. This one
design choice is what makes your demo scientifically honest instead of
hand-wavy, and it's worth explaining to judges as a deliberate decision.
"""

import json
import random
import uuid
from datetime import datetime, timedelta

from models.schemas import RecoveryCase, FailureReason, Segment, Channel

random.seed(42)  # reproducible batch for demo reliability

# ---------------------------------------------------------------------------
# Hidden ground truth: P(recovery | segment, channel)
# Deliberately designed so each segment has a genuinely different "best"
# channel — this is what the bandit needs to discover live.
# ---------------------------------------------------------------------------
GROUND_TRUTH = {
    Segment.HIGH_VALUE_LOYAL: {Channel.EMAIL: 0.35, Channel.SMS: 0.40, Channel.VOICE: 0.72},
    Segment.HIGH_VALUE_NEW:   {Channel.EMAIL: 0.55, Channel.SMS: 0.30, Channel.VOICE: 0.38},
    Segment.LOW_VALUE_LOYAL:  {Channel.EMAIL: 0.60, Channel.SMS: 0.45, Channel.VOICE: 0.20},
    Segment.LOW_VALUE_NEW:    {Channel.EMAIL: 0.25, Channel.SMS: 0.62, Channel.VOICE: 0.28},
}

SEGMENTS = list(Segment)
FAILURE_REASONS = list(FailureReason)
AMOUNT_RANGES = {
    Segment.HIGH_VALUE_LOYAL: (2000, 8000),
    Segment.HIGH_VALUE_NEW:   (2000, 8000),
    Segment.LOW_VALUE_LOYAL:  (150, 900),
    Segment.LOW_VALUE_NEW:    (150, 900),
}


def generate_batch(n: int = 150) -> list[dict]:
    cases = []
    for _ in range(n):
        segment = random.choice(SEGMENTS)
        lo, hi = AMOUNT_RANGES[segment]
        case = RecoveryCase(
            case_id=str(uuid.uuid4())[:8],
            customer_id=f"cust_{uuid.uuid4().hex[:6]}",
            subscription_id=f"sub_{uuid.uuid4().hex[:6]}",
            amount_due=round(random.uniform(lo, hi), 2),
            failure_reason=random.choice(FAILURE_REASONS),
            tenure_months=random.randint(0, 36),
            opted_out=random.random() < 0.05,   # 5% pre-opted-out, tests Compliance
            created_at=datetime.utcnow() - timedelta(hours=random.randint(1, 72)),
        )
        cases.append(case.model_dump(mode="json"))
    return cases


def save_ground_truth():
    """Saved separately — the Strategist/orchestrator code must NEVER import
    this file at runtime. It's for post-hoc evaluation and your demo chart
    only (e.g. 'did the bandit converge toward the true best channel?')."""
    gt = {seg.value: {ch.value: p for ch, p in chans.items()} for seg, chans in GROUND_TRUTH.items()}
    with open("ground_truth_EVAL_ONLY.json", "w") as f:
        json.dump(gt, f, indent=2)


def simulate_outcome(segment: Segment, channel: Channel) -> bool:
    """Used ONLY by the Verifier agent's simulation mode, to stand in for
    'wait a few days and check if the customer actually paid.' Reads the
    hidden ground truth — the Strategist never touches this function."""
    p = GROUND_TRUTH[segment][channel]
    return random.random() < p


if __name__ == "__main__":
    batch = generate_batch()
    with open("synthetic_cases.json", "w") as f:
        json.dump(batch, f, indent=2)
    save_ground_truth()
    print(f"Generated {len(batch)} cases -> synthetic_cases.json")
    print("Hidden ground truth -> ground_truth_EVAL_ONLY.json (do not read from orchestrator code)")
