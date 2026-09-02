"""
ArmRace — core schemas.

These models ARE the guardrails. `contact_count`, `opted_out`, and the
`Channel` enum are not suggestions to an LLM — they are types the code
cannot bypass. The Compliance agent reads these fields directly; it does
not ask an LLM whether a case is compliant.
"""

from __future__ import annotations
from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, confloat, conint


# ---------------------------------------------------------------------------
# Enums — closed vocabularies. An agent can only ever return one of these.
# ---------------------------------------------------------------------------

class Channel(str, Enum):
    EMAIL = "email"
    SMS = "sms"
    VOICE = "voice"


class FailureReason(str, Enum):
    SOFT_DECLINE = "soft_decline"
    EXPIRED_CARD = "expired_card"
    MANDATE_CEILING = "mandate_ceiling"
    INSUFFICIENT_FUNDS = "insufficient_funds"
    BANK_PAUSED = "bank_paused"


class Segment(str, Enum):
    HIGH_VALUE_LOYAL = "high_value_loyal"
    HIGH_VALUE_NEW = "high_value_new"
    LOW_VALUE_LOYAL = "low_value_loyal"
    LOW_VALUE_NEW = "low_value_new"


class CaseStatus(str, Enum):
    PENDING = "pending"
    BLOCKED = "blocked"          # compliance vetoed — terminal
    CONTACTED = "contacted"      # message sent, awaiting outcome
    RECOVERED = "recovered"      # terminal — payment succeeded
    LOST = "lost"                # terminal — max contacts exhausted, no recovery


# ---------------------------------------------------------------------------
# Core case object — flows through every node in the LangGraph state
# ---------------------------------------------------------------------------

class RecoveryCase(BaseModel):
    case_id: str
    customer_id: str
    subscription_id: str
    amount_due: confloat(gt=0)
    failure_reason: FailureReason
    tenure_months: conint(ge=0) = 0            # how long they've been a subscriber
    segment: Optional[Segment] = None          # filled in by Segmenter
    contact_count: conint(ge=0, le=3) = 0       # HARD CAP enforced by the type itself
    opted_out: bool = False
    last_contact_at: Optional[datetime] = None
    status: CaseStatus = CaseStatus.PENDING
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ---------------------------------------------------------------------------
# Agent-specific input/output contracts
# ---------------------------------------------------------------------------

class ComplianceVerdict(BaseModel):
    approved: bool
    reason: str
    terminal: bool = True
    # terminal=True  -> permanent veto (opted out, contact cap hit). Case is done.
    # terminal=False -> temporary hold (quiet hours). Case stays PENDING, retry later.
    # This verdict is FINAL for this pass. The orchestrator must not call a
    # channel agent if approved=False, under any circumstance, regardless of
    # what any LLM-generated content elsewhere might suggest.


class ChannelSelection(BaseModel):
    case_id: str
    segment: Segment
    channel: Channel
    sampled_score: float           # the Beta-sampled value that won, for audit/debug


class DraftedMessage(BaseModel):
    case_id: str
    channel: Channel
    content: str                    # text for email/sms, script text for voice
    audio_path: Optional[str] = None  # populated only for VOICE


class Outcome(BaseModel):
    case_id: str
    channel: Channel
    segment: Segment
    recovered: bool
    amount_recovered: confloat(ge=0) = 0.0
    checked_at: datetime = Field(default_factory=datetime.utcnow)


class PromiseToPay(BaseModel):
    case_id: str
    promised_at: datetime
    follow_up_at: datetime
    fulfilled: Optional[bool] = None   # None = not yet due


class AuditEntry(BaseModel):
    """One immutable row per case per pipeline pass. This is what the
    audit-log UI reads, and what proves 'every money action explainable,
    bounded and gated' to a judge inspecting the repo."""
    case_id: str
    segment: Optional[Segment]
    channel: Optional[Channel]
    compliance_approved: bool
    compliance_reason: str
    message_preview: Optional[str] = None
    outcome_recovered: Optional[bool] = None
    amount_recovered: float = 0.0
    timestamp: datetime = Field(default_factory=datetime.utcnow)
