
import numpy as np
from models.schemas import Segment, Channel, ChannelSelection

ALL_CHANNELS = list(Channel)


class SegmentBandit:
    """One independent Beta-Bernoulli bandit for a single segment."""

    def __init__(self):
        self.alpha = {ch: 1.0 for ch in ALL_CHANNELS}
        self.beta = {ch: 1.0 for ch in ALL_CHANNELS}

    def sample_scores(self) -> dict[Channel, float]:
        return {
            ch: float(np.random.beta(self.alpha[ch], self.beta[ch]))
            for ch in ALL_CHANNELS
        }

    def select_arm(self) -> tuple[Channel, float]:
        scores = self.sample_scores()
        best_channel = max(scores, key=scores.get)
        return best_channel, scores[best_channel]

    def update(self, channel: Channel, recovered: bool):
        if recovered:
            self.alpha[channel] += 1
        else:
            self.beta[channel] += 1

    def snapshot(self) -> dict:
        """For the live dashboard: current belief state per channel."""
        return {
            ch.value: {
                "alpha": self.alpha[ch],
                "beta": self.beta[ch],
                "mean_estimate": self.alpha[ch] / (self.alpha[ch] + self.beta[ch]),
            }
            for ch in ALL_CHANNELS
        }


class Strategist:
    """Holds one SegmentBandit per Segment. This is the object the
    orchestrator imports and calls."""

    def __init__(self):
        self.bandits: dict[Segment, SegmentBandit] = {
            seg: SegmentBandit() for seg in Segment
        }

    def choose_channel(self, segment: Segment, case_id: str) -> ChannelSelection:
        bandit = self.bandits[segment]
        channel, score = bandit.select_arm()
        return ChannelSelection(
            case_id=case_id,
            segment=segment,
            channel=channel,
            sampled_score=score,
        )

    def record_outcome(self, segment: Segment, channel: Channel, recovered: bool):
        self.bandits[segment].update(channel, recovered)

    def full_snapshot(self) -> dict:
        """Everything the live dashboard needs in one call."""
        return {seg.value: self.bandits[seg].snapshot() for seg in Segment}
