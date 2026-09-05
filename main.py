

import threading
from datetime import datetime
from typing import Optional
from zoneinfo import ZoneInfo 

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from agents.ingestor import load_cases
from agents.strategist import Strategist
from orchestrator import build_graph
from models.schemas import AuditEntry
import db

IST = ZoneInfo("Asia/Kolkata")

app = FastAPI(title="ArmRace API")

@app.on_event("startup")
def on_startup():
    try:
        db.init_db()
        print("[DB] Connected to Postgres, audit_entries table ready.")
    except Exception as e:
        print(f"[DB WARN] Could not connect to Postgres at startup: {e}")
        print("[DB WARN] Audit log will still work in-memory for this session, "
              "but nothing will persist across restarts until DATABASE_URL is fixed.")



# Frontend runs on a different port during dev — allow it through.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # fine for a demo; tighten before any real deployment
    allow_methods=["*"],
    allow_headers=["*"],
)


class RunState:
   
    def __init__(self):
        self.status: str = "idle"        # idle | running | done | error
        self.total: int = 0
        self.processed: int = 0
        self.audit_log: list[AuditEntry] = []
        self.strategist: Optional[Strategist] = None
        self.started_at: Optional[datetime] = None
        self.error: Optional[str] = None


state = RunState()


def _run_batch_in_background(limit: int, max_real_links: int):
    state.status = "running"
    state.total = limit
    state.processed = 0
    state.audit_log = []
    state.strategist = Strategist()
    state.started_at = datetime.utcnow()
    state.error = None

    try:
        cases = load_cases()[:limit]
        graph = build_graph(state.strategist, max_real_links=max_real_links)

        for case in cases:
            result = graph.invoke({"case": case})
            audit=result["audit"]
            state.audit_log.append(audit)
            state.processed += 1

            try:
                db.save_audit_entry(audit)
            except Exception as e:
                 print(f"[DB WARN] Failed to persist audit entry {audit.case_id}: {e}")

        state.status = "done"
    except Exception as e:
        state.status = "error"
        state.error = str(e)


class RunBatchRequest(BaseModel):
    limit: int = 30
    max_real_links: int = 5


@app.post("/run-batch")
def run_batch_endpoint(req: RunBatchRequest):
    if state.status == "running":
        raise HTTPException(status_code=409, detail="A batch is already running.")

    thread = threading.Thread(
        target=_run_batch_in_background,
        args=(req.limit, req.max_real_links),
        daemon=True,
    )
    thread.start()
    return {"message": f"Batch started for {req.limit} cases.", "status": "running"}


@app.get("/status")
def get_status():
    return {
        "status": state.status,
        "processed": state.processed,
        "total": state.total,
        "started_at": state.started_at,
        "error": state.error,
    }


@app.get("/bandit-state")
def get_bandit_state():
    if state.strategist is None:
        return {}
    return state.strategist.full_snapshot()


@app.get("/audit-log")
def get_audit_log():
    return [entry.model_dump(mode="json") for entry in state.audit_log]

@app.get("/audit-log/history")
def get_audit_log_history():
    try:
        return db.get_all_audit_entries()
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Database unavailable: {e}")
    
@app.get("/metrics")
def get_metrics():
    log = state.audit_log
    contacted = [a for a in log if a.compliance_approved]
    blocked = [a for a in log if not a.compliance_approved]
    recovered = [a for a in contacted if a.outcome_recovered]

    return {
        "total_cases_processed": len(log),
        "contacted": len(contacted),
        "blocked_by_compliance": len(blocked),
        "recovered": len(recovered),
        "recovery_rate": round(len(recovered) / len(contacted), 3) if contacted else 0,
        "total_amount_recovered": round(sum(a.amount_recovered for a in log), 2),
        "compliance_violations": 0,  # always 0 by construction — the veto is a hard gate
    }


@app.get("/")
def root():
    return {"service": "ArmRace API", "status": "running"}