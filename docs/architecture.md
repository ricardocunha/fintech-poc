# Architecture Notes

## Track 1: Payments

- `PaymentService` orchestrates payment creation, AI risk scoring, and settlement.
- Emits lifecycle events: `payment.created`, `payment.approved`, `payment.review_required`, `payment.rejected`, `payment.settled`.
- Uses `StablecoinSettlementSimulator` to emulate USDC-like transfers.

## Track 3: GRC/KYC

- `GrcService` orchestrates onboarding/compliance evaluation.
- LangGraph flow: `check_identity -> screen_compliance -> compute_risk`.
- LangChain `PromptTemplate` creates human-readable compliance summary.
- Emits `grc.kyc_submitted`, `grc.kyc_approved`, `grc.kyc_flagged`.

## Shared principles

- Hexagonal boundaries keep core business logic independent from framework and vendor.
- In-memory adapters map directly to production replacements:
  - API runtime -> Cloud Run
  - Event bus -> Pub/Sub
  - Repositories -> Firestore/Cloud SQL
  - Event analytics -> BigQuery

## Suggested next iteration

- JWT + RBAC for operations APIs.
- Idempotency key support for payment/KYC submissions.
- External sanctions/KYC providers integration.
- Feature flags for compliance policy experiments.
