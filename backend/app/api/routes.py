from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.api.schemas import (
    CreateKycCaseRequest,
    CreatePaymentRequest,
    HealthResponse,
    KycCaseResponse,
    PaymentResponse,
)
from app.application.grc_use_cases import CreateKycCaseCommand
from app.application.use_cases import CreatePaymentCommand
from app.dependencies import event_bus, grc_service, payment_service
from app.infrastructure.cloud.gcp_adapters import GcpDeploymentHints

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", service="web3-ai-fintech-poc")


@router.get("/meta/gcp")
def gcp_meta() -> dict[str, str]:
    return GcpDeploymentHints().as_dict()


@router.post("/payments", response_model=PaymentResponse, status_code=201)
def create_payment(body: CreatePaymentRequest) -> PaymentResponse:
    payment = payment_service.create_and_process_payment(
        CreatePaymentCommand(
            user_id=body.user_id,
            amount_usd=body.amount_usd,
            destination_wallet=body.destination_wallet,
        )
    )
    return PaymentResponse.model_validate(payment, from_attributes=True)


@router.get("/payments", response_model=list[PaymentResponse])
def list_payments() -> list[PaymentResponse]:
    payments = payment_service.list_payments()
    return [PaymentResponse.model_validate(p, from_attributes=True) for p in payments]


@router.get("/payments/{payment_id}", response_model=PaymentResponse)
def get_payment(payment_id: str) -> PaymentResponse:
    payment = payment_service.get_payment(payment_id)
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    return PaymentResponse.model_validate(payment, from_attributes=True)


@router.get("/events")
def list_events() -> list[dict]:
    events = event_bus.list_events()
    return [{"name": e.name, "payload": e.payload, "occurred_at": e.occurred_at.isoformat()} for e in events]


@router.post("/grc/kyc-cases", response_model=KycCaseResponse, status_code=201)
def create_kyc_case(body: CreateKycCaseRequest) -> KycCaseResponse:
    kyc_case = grc_service.create_and_evaluate_case(
        CreateKycCaseCommand(
            user_id=body.user_id,
            full_name=body.full_name,
            country_code=body.country_code,
            declared_monthly_volume_usd=body.declared_monthly_volume_usd,
            wallet_address=body.wallet_address,
        )
    )
    return KycCaseResponse.model_validate(kyc_case, from_attributes=True)


@router.get("/grc/kyc-cases", response_model=list[KycCaseResponse])
def list_kyc_cases() -> list[KycCaseResponse]:
    kyc_cases = grc_service.list_cases()
    return [KycCaseResponse.model_validate(c, from_attributes=True) for c in kyc_cases]


@router.get("/grc/kyc-cases/{case_id}", response_model=KycCaseResponse)
def get_kyc_case(case_id: str) -> KycCaseResponse:
    kyc_case = grc_service.get_case(case_id)
    if not kyc_case:
        raise HTTPException(status_code=404, detail="KYC case not found")
    return KycCaseResponse.model_validate(kyc_case, from_attributes=True)
