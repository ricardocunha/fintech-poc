from __future__ import annotations

from typing import TypedDict

from langchain_core.prompts import PromptTemplate

from app.domain.entities import KycCase
from app.domain.ports import ComplianceScreeningEngine

try:
    from langgraph.graph import END, START, StateGraph
except Exception:  # pragma: no cover
    StateGraph = None
    START = "start"
    END = "end"


class GrcState(TypedDict):
    case_id: str
    full_name: str
    country_code: str
    declared_volume: float
    wallet_address: str
    signals: list[str]
    score: float
    summary: str


class LangGraphGrcEngine(ComplianceScreeningEngine):
    def __init__(self) -> None:
        self._compiled = self._build_graph() if StateGraph else None
        self._summary_prompt = PromptTemplate.from_template(
            "KYC decision for {full_name} ({country_code}). "
            "Signals: {signals}. Final score={score}. Outcome={outcome}."
        )

    def _build_graph(self):
        graph = StateGraph(GrcState)
        graph.add_node("check_identity", self._check_identity)
        graph.add_node("screen_compliance", self._screen_compliance)
        graph.add_node("compute_risk", self._compute_risk)
        graph.add_edge(START, "check_identity")
        graph.add_edge("check_identity", "screen_compliance")
        graph.add_edge("screen_compliance", "compute_risk")
        graph.add_edge("compute_risk", END)
        return graph.compile()

    def _check_identity(self, state: GrcState) -> GrcState:
        signals = list(state["signals"])
        if len(state["full_name"].split()) < 2:
            signals.append("incomplete_name")
        return {**state, "signals": signals}

    def _screen_compliance(self, state: GrcState) -> GrcState:
        high_risk_countries = {"IR", "KP", "SY", "CU", "RU"}
        pep_keywords = {"minister", "senator", "governor", "ambassador"}

        signals = list(state["signals"])
        lower_name = state["full_name"].lower()

        if state["country_code"] in high_risk_countries:
            signals.append("high_risk_country")
        if any(word in lower_name for word in pep_keywords):
            signals.append("pep_hit")
        if state["wallet_address"].lower().startswith("0x00"):
            signals.append("wallet_pattern_watchlist")

        return {**state, "signals": signals}

    def _compute_risk(self, state: GrcState) -> GrcState:
        score = min(state["declared_volume"] / 50_000, 1.0)
        score += 0.25 if "high_risk_country" in state["signals"] else 0.0
        score += 0.2 if "pep_hit" in state["signals"] else 0.0
        score += 0.15 if "wallet_pattern_watchlist" in state["signals"] else 0.0
        score += 0.1 if "incomplete_name" in state["signals"] else 0.0
        score = min(round(score, 3), 1.0)
        outcome = "FLAGGED" if score >= 0.6 else "APPROVED"
        summary = self._summary_prompt.format(
            full_name=state["full_name"],
            country_code=state["country_code"],
            signals=", ".join(state["signals"]) or "none",
            score=score,
            outcome=outcome,
        )
        return {**state, "score": score, "summary": summary}

    def evaluate_case(self, kyc_case: KycCase) -> tuple[float, str, list[str]]:
        initial: GrcState = {
            "case_id": kyc_case.id,
            "full_name": kyc_case.full_name,
            "country_code": kyc_case.country_code,
            "declared_volume": kyc_case.declared_monthly_volume_usd,
            "wallet_address": kyc_case.wallet_address,
            "signals": [],
            "score": 0.0,
            "summary": "",
        }

        if self._compiled is None:
            score = min(kyc_case.declared_monthly_volume_usd / 50_000, 1.0)
            return round(score, 3), "Fallback KYC scoring (LangGraph unavailable).", []

        result = self._compiled.invoke(initial)
        return float(result["score"]), str(result["summary"]), list(result["signals"])
