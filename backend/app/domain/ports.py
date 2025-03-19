from __future__ import annotations

from abc import ABC, abstractmethod

from app.domain.entities import KycCase, Payment
from app.domain.events import DomainEvent


class PaymentRepository(ABC):
    @abstractmethod
    def save(self, payment: Payment) -> Payment:
        raise NotImplementedError

    @abstractmethod
    def get(self, payment_id: str) -> Payment | None:
        raise NotImplementedError

    @abstractmethod
    def list_all(self) -> list[Payment]:
        raise NotImplementedError


class RiskScoringEngine(ABC):
    @abstractmethod
    def score_payment(self, payment: Payment) -> tuple[float, str]:
        raise NotImplementedError


class ComplianceScreeningEngine(ABC):
    @abstractmethod
    def evaluate_case(self, kyc_case: KycCase) -> tuple[float, str, list[str]]:
        raise NotImplementedError


class StablecoinGateway(ABC):
    @abstractmethod
    def settle(self, payment: Payment) -> str:
        raise NotImplementedError


class KycCaseRepository(ABC):
    @abstractmethod
    def save(self, kyc_case: KycCase) -> KycCase:
        raise NotImplementedError

    @abstractmethod
    def get(self, case_id: str) -> KycCase | None:
        raise NotImplementedError

    @abstractmethod
    def list_all(self) -> list[KycCase]:
        raise NotImplementedError


class EventBus(ABC):
    @abstractmethod
    def publish(self, event: DomainEvent) -> None:
        raise NotImplementedError

    @abstractmethod
    def list_events(self) -> list[DomainEvent]:
        raise NotImplementedError
