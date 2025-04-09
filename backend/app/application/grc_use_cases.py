from __future__ import annotations

from dataclasses import dataclass
from uuid import uuid4

from app.domain.entities import KycCase, KycStatus
from app.domain.events import DomainEvent
from app.domain.ports import ComplianceScreeningEngine, EventBus, KycCaseRepository


@dataclass(slots=True)
class CreateKycCaseCommand:
    user_id: str
    full_name: str
    country_code: str
    declared_monthly_volume_usd: float
    wallet_address: str


class GrcService:
    def __init__(
        self,
        repository: KycCaseRepository,
        screening_engine: ComplianceScreeningEngine,
        event_bus: EventBus,
    ) -> None:
        self.repository = repository
        self.screening_engine = screening_engine
        self.event_bus = event_bus

    def create_and_evaluate_case(self, command: CreateKycCaseCommand) -> KycCase:
        kyc_case = KycCase(
            id=f"kyc_{uuid4().hex[:12]}",
            user_id=command.user_id,
            full_name=command.full_name,
            country_code=command.country_code.upper(),
            declared_monthly_volume_usd=command.declared_monthly_volume_usd,
            wallet_address=command.wallet_address,
        )
        self.repository.save(kyc_case)
        self.event_bus.publish(DomainEvent(name="grc.kyc_submitted", payload={"case_id": kyc_case.id}))

        score, summary, signals = self.screening_engine.evaluate_case(kyc_case)
        kyc_case.risk_score = score
        kyc_case.risk_summary = summary
        kyc_case.signals = signals

        if score >= 0.6:
            kyc_case.status = KycStatus.FLAGGED
            self.event_bus.publish(
                DomainEvent(
                    name="grc.kyc_flagged",
                    payload={"case_id": kyc_case.id, "risk_score": score, "signals": signals},
                )
            )
        else:
            kyc_case.status = KycStatus.APPROVED
            self.event_bus.publish(
                DomainEvent(
                    name="grc.kyc_approved",
                    payload={"case_id": kyc_case.id, "risk_score": score},
                )
            )

        return self.repository.save(kyc_case)

    def get_case(self, case_id: str) -> KycCase | None:
        return self.repository.get(case_id)

    def list_cases(self) -> list[KycCase]:
        return self.repository.list_all()
