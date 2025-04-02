from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from app.domain.entities import KycStatus, PaymentStatus


class CreatePaymentRequest(BaseModel):
    user_id: str = Field(min_length=3, max_length=64)
    amount_usd: float = Field(gt=0, le=250_000)
    destination_wallet: str = Field(min_length=8, max_length=120)


class PaymentResponse(BaseModel):
    id: str
    user_id: str
    amount_usd: float
    destination_wallet: str
    created_at: datetime
    status: PaymentStatus
    risk_score: float
    risk_summary: str
    tx_hash: str | None


class HealthResponse(BaseModel):
    status: str
    service: str


class CreateKycCaseRequest(BaseModel):
    user_id: str = Field(min_length=3, max_length=64)
    full_name: str = Field(min_length=3, max_length=120)
    country_code: str = Field(min_length=2, max_length=2)
    declared_monthly_volume_usd: float = Field(gt=0, le=5_000_000)
    wallet_address: str = Field(min_length=8, max_length=120)


class KycCaseResponse(BaseModel):
    id: str
    user_id: str
    full_name: str
    country_code: str
    declared_monthly_volume_usd: float
    wallet_address: str
    created_at: datetime
    status: KycStatus
    risk_score: float
    risk_summary: str
    signals: list[str]
