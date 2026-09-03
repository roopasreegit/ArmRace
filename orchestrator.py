
from typing import TypedDict, Optional
import uuid
from langgraph.graph import StateGraph, END

from models.schemas import (
    RecoveryCase, Segment, Channel, ChannelSelection,
    ComplianceVerdict, DraftedMessage, Outcome, AuditEntry,
)
from agents.segmenter import segment_case
from agents.strategist import Strategist
from agents.compliance import check_compliance
from agents.channel_email import draft_email
from agents.channel_sms import draft_sms
from agents.channel_voice import draft_voice
from agents.verifier import verify_simulated
from razorpay_client import create_payment_link


class GraphState(TypedDict, total=False):
    case: RecoveryCase
    channel_selection: ChannelSelection
    compliance: ComplianceVerdict
    message: DraftedMessage
    outcome: Outcome
    audit: AuditEntry


def build_graph(strategist: Strategist, max_real_links: int = 5):
    

    real_link_count = {"n": 0}

    def segment_node(state: GraphState) -> GraphState:
        case = state["case"]
        case.segment = segment_case(case)
        return {"case": case}

    def strategize_node(state: GraphState) -> GraphState:
        case = state["case"]
        selection = strategist.choose_channel(case.segment, case.case_id)
        return {"channel_selection": selection}

    def compliance_node(state: GraphState) -> GraphState:
        verdict = check_compliance(state["case"])
        return {"compliance": verdict}

    def route_after_compliance(state: GraphState) -> str:
        if not state["compliance"].approved:
            return "blocked"
        return state["channel_selection"].channel.value  # "email" | "sms" | "voice"

    def _get_payment_link(case: RecoveryCase) -> str:
        """Real Razorpay test-mode link, with a safe fallback. A single
        rate-limited or network-flaky call must not take down the whole
        batch — this is what makes sequential real API calls survivable."""
        if real_link_count["n"] >= max_real_links:
            return "[PAYMENT_LINK]"  # cap reached, don't even attempt the call
        try:
            link = create_payment_link(
                case_id=f"{case.case_id}-{uuid.uuid4().hex[:6]}",  # unique per attempt —
                # case_id alone collides with links from earlier test runs,
                # since Razorpay rejects a repeated reference_id
                amount_rupees=case.amount_due,
                customer_note=f"Recovery for {case.customer_name}",
            )
            real_link_count["n"] += 1
            return link
        except Exception as e:
            print(f"[WARN] Razorpay link creation failed for {case.case_id}: {e} — using placeholder")
            return "[PAYMENT_LINK]"

    def draft_email_node(state: GraphState) -> GraphState:
        link = _get_payment_link(state["case"])
        msg = draft_email(state["case"], payment_link=link)
        msg.payment_link = link
        return {"message": msg}

    def draft_sms_node(state: GraphState) -> GraphState:
        link = _get_payment_link(state["case"])
        msg = draft_sms(state["case"], payment_link=link)
        msg.payment_link = link
        return {"message": msg}

    def draft_voice_node(state: GraphState) -> GraphState:
        # Voice doesn't speak a URL aloud — in a real deployment the link
        # goes out via a follow-up SMS. We still generate a real link here
        # so the audit trail records genuine Razorpay evidence for every
        # contacted case, regardless of channel.
        link = _get_payment_link(state["case"])
        msg = draft_voice(state["case"])
        msg.payment_link = link
        return {"message": msg}

    def blocked_node(state: GraphState) -> GraphState:
        verdict = state["compliance"]
        audit = AuditEntry(
            case_id=state["case"].case_id,
            segment=state["case"].segment,
            channel=None,
            compliance_approved=False,
            compliance_reason=verdict.reason,
        )
        return {"audit": audit}

    def verify_node(state: GraphState) -> GraphState:
        case = state["case"]
        selection = state["channel_selection"]
        outcome = verify_simulated(case.case_id, selection.channel, case.segment, case.amount_due)
        strategist.record_outcome(case.segment, selection.channel, outcome.recovered)

        audit = AuditEntry(
            case_id=case.case_id,
            segment=case.segment,
            channel=selection.channel,
            compliance_approved=True,
            compliance_reason=state["compliance"].reason,
            message_preview=state["message"].content[:80],
            payment_link=state["message"].payment_link,
            outcome_recovered=outcome.recovered,
            amount_recovered=outcome.amount_recovered,
        )
        return {"outcome": outcome, "audit": audit}

    graph = StateGraph(GraphState)
    graph.add_node("segment", segment_node)
    graph.add_node("strategize", strategize_node)
    graph.add_node("compliance", compliance_node)
    graph.add_node("draft_email", draft_email_node)
    graph.add_node("draft_sms", draft_sms_node)
    graph.add_node("draft_voice", draft_voice_node)
    graph.add_node("blocked", blocked_node)
    graph.add_node("verify", verify_node)

    graph.set_entry_point("segment")
    graph.add_edge("segment", "strategize")
    graph.add_edge("strategize", "compliance")
    graph.add_conditional_edges(
        "compliance",
        route_after_compliance,
        {"email": "draft_email", "sms": "draft_sms", "voice": "draft_voice", "blocked": "blocked"},
    )
    graph.add_edge("draft_email", "verify")
    graph.add_edge("draft_sms", "verify")
    graph.add_edge("draft_voice", "verify")
    graph.add_edge("verify", END)
    graph.add_edge("blocked", END)

    return graph.compile()


def run_batch(cases: list[RecoveryCase], strategist: Optional[Strategist] = None,
              max_real_links: int = 5) -> list[AuditEntry]:
    strategist = strategist or Strategist()
    app = build_graph(strategist, max_real_links=max_real_links)

    audit_log = []
    for case in cases:
        result = app.invoke({"case": case})
        audit_log.append(result["audit"])

    return audit_log