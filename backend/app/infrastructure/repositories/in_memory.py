from __future__ import annotations

from app.domain.entities import Payment
from app.domain.ports import PaymentRepository


class InMemoryPaymentRepository(PaymentRepository):
    def __init__(self) -> None:
        self._storage: dict[str, Payment] = {}

    def save(self, payment: Payment) -> Payment:
        self._storage[payment.id] = payment
        return payment

    def get(self, payment_id: str) -> Payment | None:
        return self._storage.get(payment_id)

    def list_all(self) -> list[Payment]:
        return list(self._storage.values())
