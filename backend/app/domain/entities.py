from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum


class PaymentStatus(str, Enum):
    CREATED = "created"
    REVIEW_REQUIRED = "review_required"
    APPROVED = "approved"
    REJECTED = "rejected"
    SETTLED = "settled"


class KycStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    FLAGGED = "flagged"


@dataclass(slots=True)
class Payment:
    id: str
    user_id: str
    amount_usd: float
    destination_wallet: str
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    status: PaymentStatus = PaymentStatus.CREATED
    risk_score: float = 0.0
    risk_summary: str = ""
    tx_hash: str | None = None


@dataclass(slots=True)
class KycCase:
    id: str
    user_id: str
    full_name: str
    country_code: str
    declared_monthly_volume_usd: float
    wallet_address: str
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    status: KycStatus = KycStatus.PENDING
    risk_score: float = 0.0
    risk_summary: str = ""
    signals: list[str] = field(default_factory=list)
