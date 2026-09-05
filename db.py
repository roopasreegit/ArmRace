import os
from datetime import datetime
from sqlalchemy import create_engine, Column, String, Float, Boolean, DateTime, Integer
from sqlalchemy.orm import declarative_base, sessionmaker

from models.schemas import AuditEntry

Base = declarative_base()


class AuditEntryDB(Base):
    __tablename__ = "audit_entries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    case_id = Column(String, index=True, nullable=False)
    segment = Column(String, nullable=True)
    channel = Column(String, nullable=True)
    compliance_approved = Column(Boolean, nullable=False)
    compliance_reason = Column(String, nullable=True)
    message_preview = Column(String, nullable=True)
    payment_link = Column(String, nullable=True)
    outcome_recovered = Column(Boolean, nullable=True)
    amount_recovered = Column(Float, default=0.0)
    timestamp = Column(DateTime, default=datetime.utcnow)


_engine = None
_SessionLocal = None


def _get_engine():
    global _engine, _SessionLocal
    if _engine is None:
        db_url = os.environ.get("DATABASE_URL")
        if not db_url:
            raise RuntimeError(
                "DATABASE_URL not set. Set it to your Supabase Postgres "
                "connection string (Project Settings -> Database -> Connection string)."
            )
        _engine = create_engine(db_url, pool_pre_ping=True)
        _SessionLocal = sessionmaker(bind=_engine)
    return _engine


def init_db():
    engine = _get_engine()
    Base.metadata.create_all(engine)


def save_audit_entry(entry: AuditEntry):
    _get_engine()
    session = _SessionLocal()
    try:
        row = AuditEntryDB(
            case_id=entry.case_id,
            segment=entry.segment.value if entry.segment else None,
            channel=entry.channel.value if entry.channel else None,
            compliance_approved=entry.compliance_approved,
            compliance_reason=entry.compliance_reason,
            message_preview=entry.message_preview,
            payment_link=entry.payment_link,
            outcome_recovered=entry.outcome_recovered,
            amount_recovered=entry.amount_recovered,
            timestamp=entry.timestamp,
        )
        session.add(row)
        session.commit()
    finally:
        session.close()


def get_all_audit_entries(limit: int = 500) -> list[dict]:
    _get_engine()
    session = _SessionLocal()
    try:
        rows = (
            session.query(AuditEntryDB)
            .order_by(AuditEntryDB.id.desc())
            .limit(limit)
            .all()
        )
        return [
            {
                "case_id": r.case_id,
                "segment": r.segment,
                "channel": r.channel,
                "compliance_approved": r.compliance_approved,
                "compliance_reason": r.compliance_reason,
                "message_preview": r.message_preview,
                "payment_link": r.payment_link,
                "outcome_recovered": r.outcome_recovered,
                "amount_recovered": r.amount_recovered,
                "timestamp": r.timestamp.isoformat() if r.timestamp else None,
            }
            for r in rows
        ]
    finally:
        session.close()