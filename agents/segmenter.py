"""
Segmenter agent.

Deliberately deterministic, not LLM-based — segmentation here is a lookup
against two known numeric fields, and an LLM call would add latency and
cost for zero benefit. This is a design choice worth stating explicitly
in your pitch: agents that don't need language reasoning shouldn't use it.

Thresholds:
  - "high value"  : amount_due >= HIGH_VALUE_THRESHOLD
  - "loyal"       : tenure_months >= LOYAL_THRESHOLD
"""

from models.schemas import RecoveryCase, Segment

HIGH_VALUE_THRESHOLD = 1500.0   # rupees
LOYAL_THRESHOLD = 18            # months — median of the 0-36 generator range,
                                 # keeps the loyal/new split close to 50/50


def segment_case(case: RecoveryCase) -> Segment:
    is_high_value = case.amount_due >= HIGH_VALUE_THRESHOLD
    is_loyal = case.tenure_months >= LOYAL_THRESHOLD

    if is_high_value and is_loyal:
        return Segment.HIGH_VALUE_LOYAL
    if is_high_value and not is_loyal:
        return Segment.HIGH_VALUE_NEW
    if not is_high_value and is_loyal:
        return Segment.LOW_VALUE_LOYAL
    return Segment.LOW_VALUE_NEW


def segment_batch(cases: list[RecoveryCase]) -> list[RecoveryCase]:
    for case in cases:
        case.segment = segment_case(case)
    return cases
