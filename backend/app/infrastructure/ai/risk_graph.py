from __future__ import annotations

from typing import TypedDict

from app.domain.entities import Payment
from app.domain.ports import RiskScoringEngine

try:
    from langgraph.graph import END, START, StateGraph
except Exception:  # pragma: no cover
    StateGraph = None
    START = "start"
    END = "end"


class RiskState(TypedDict):
    payment_id: str
    amount_usd: float
    wallet: str
    user_id: str
    heuristic_score: float
    policy_adjustment: float
    summary: str


class LangGraphRiskEngine(RiskScoringEngine):
    """Risk flow expressed as a graph: gather context -> score -> apply policy."""

    def __init__(self) -> None:
        self._compiled = self._build_graph() if StateGraph else None

    def _build_graph(self):
        graph = StateGraph(RiskState)
        graph.add_node("collect_context", self._collect_context)
        graph.add_node("assess_risk", self._assess_risk)
        graph.add_node("apply_policy", self._apply_policy)
        graph.add_edge(START, "collect_context")
        graph.add_edge("collect_context", "assess_risk")
        graph.add_edge("assess_risk", "apply_policy")
        graph.add_edge("apply_policy", END)
        return graph.compile()

    def _collect_context(self, state: RiskState) -> RiskState:
        return {**state, "summary": "Context collected for KYC/AML checks."}

    def _assess_risk(self, state: RiskState) -> RiskState:
        amount_factor = min(state["amount_usd"] / 20_000, 1.0)
        wallet_factor = 0.25 if state["wallet"].lower().startswith("0x00") else 0.05
        user_factor = 0.15 if state["user_id"].lower().endswith("x") else 0.0
        heuristic_score = min(amount_factor + wallet_factor + user_factor, 1.0)
        return {**state, "heuristic_score": round(heuristic_score, 3)}

    def _apply_policy(self, state: RiskState) -> RiskState:
        policy_adjustment = 0.1 if state["amount_usd"] > 10_000 else 0.0
        final = min(state["heuristic_score"] + policy_adjustment, 1.0)
        status = "High risk" if final >= 0.8 else "Medium risk" if final >= 0.55 else "Low risk"
        summary = f"{status}: score={final:.3f}, amount=${state['amount_usd']:.2f}"
        return {
            **state,
            "policy_adjustment": policy_adjustment,
            "heuristic_score": round(final, 3),
            "summary": summary,
        }

    def score_payment(self, payment: Payment) -> tuple[float, str]:
        initial: RiskState = {
            "payment_id": payment.id,
            "amount_usd": payment.amount_usd,
            "wallet": payment.destination_wallet,
            "user_id": payment.user_id,
            "heuristic_score": 0.0,
            "policy_adjustment": 0.0,
            "summary": "",
        }

        if self._compiled is None:
            fallback_score = min(payment.amount_usd / 20_000, 1.0)
            return round(fallback_score, 3), "Fallback risk scoring (LangGraph unavailable)."

        result = self._compiled.invoke(initial)
        return float(result["heuristic_score"]), str(result["summary"])
