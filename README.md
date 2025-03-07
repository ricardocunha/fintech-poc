# Web3 + AI Fintech

This project is a recruiter-focused PoC aligned to a Senior Fintech Engineer role.

## Tracks Covered

1. **Payments**
- Event-driven payment orchestration with REST APIs.
- AI risk scoring via LangGraph before settlement.
- Stablecoin settlement simulator with deterministic transaction hash.

3. **GRC / KYC**
- KYC case ingestion and compliance screening workflow.
- LangGraph state machine + LangChain prompt templating for explainable outcomes.
- Signals and risk scoring that drive `approved` vs `flagged` decisions.

## What this PoC demonstrates

- Hexagonal architecture on backend (domain/application/infrastructure/API)
- Event-driven workflow (`payment.*` and `grc.*` events)
- AI risk/compliance pipelines with LangGraph
- LangChain integration for structured decision summaries
- GCP mapping (Cloud Run, Pub/Sub, Firestore, BigQuery)
- React operations console for both tracks
- Automated tests with coverage

## System Diagram

```mermaid
graph TD
  A[React Ops Console] -->|REST| B[FastAPI Service]
  B --> C[Payments Service]
  B --> D[GRC Service]
  C --> E[Payment Risk Graph]
  C --> F[Stablecoin Gateway]
  D --> G[KYC Compliance Graph]
  C --> H[Event Bus]
  D --> H
  H --> I[(Pub/Sub)]
  C --> J[(Firestore)]
  D --> J
  H --> K[(BigQuery)]
```

## Key APIs

- `POST /api/v1/payments`
- `GET /api/v1/payments`
- `POST /api/v1/grc/kyc-cases`
- `GET /api/v1/grc/kyc-cases`
- `GET /api/v1/events`

## Run locally

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

If needed:

```bash
export VITE_API_BASE="http://localhost:8000/api/v1"
```

## Tests

Frontend:
```bash
cd frontend
npm run test
```

Backend:
```bash
cd backend
source .venv/bin/activate
pytest
```
