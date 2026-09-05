
from datetime import datetime, time
from zoneinfo import ZoneInfo
from models.schemas import RecoveryCase, ComplianceVerdict

IST = ZoneInfo("Asia/Kolkata")
QUIET_START = time(23, 0)   # 11:00 PM
QUIET_END = time(8, 0)      # 8:00 AM
MAX_CONTACTS = 3


def _in_quiet_hours(now: datetime) -> bool:
    now_ist = now.astimezone(IST).time()
    # Window wraps past midnight (21:00 -> 08:00 next day)
    if QUIET_START <= QUIET_END:
        return QUIET_START <= now_ist < QUIET_END
    return now_ist >= QUIET_START or now_ist < QUIET_END


def check_compliance(case: RecoveryCase, now: datetime | None = None) -> ComplianceVerdict:
    now = now or datetime.now(tz=IST)

    if case.opted_out:
        return ComplianceVerdict(
            approved=False,
            reason="Customer has opted out of contact.",
            terminal=True,
        )

    if case.contact_count >= MAX_CONTACTS:
        return ComplianceVerdict(
            approved=False,
            reason=f"Max contact cap ({MAX_CONTACTS}) already reached.",
            terminal=True,
        )

    if _in_quiet_hours(now):
        return ComplianceVerdict(
            approved=False,
            reason=f"Within quiet hours ({QUIET_START}-{QUIET_END} IST) — deferring, not blocking.",
            terminal=False,
        )

    return ComplianceVerdict(approved=True, reason="All checks passed.", terminal=True)
