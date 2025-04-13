from __future__ import annotations

from app.domain.entities import KycCase
from app.domain.ports import KycCaseRepository


class InMemoryKycCaseRepository(KycCaseRepository):
    def __init__(self) -> None:
        self._storage: dict[str, KycCase] = {}

    def save(self, kyc_case: KycCase) -> KycCase:
        self._storage[kyc_case.id] = kyc_case
        return kyc_case

    def get(self, case_id: str) -> KycCase | None:
        return self._storage.get(case_id)

    def list_all(self) -> list[KycCase]:
        return list(self._storage.values())
