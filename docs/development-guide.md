# Development Guide

## Prerequisites

- Python 3.11+
- Node.js 20+

## Local setup

1. Backend:
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
uvicorn app.main:app --reload
```

2. Frontend:
```bash
cd frontend
npm install
npm run dev
```

## Demo scripts

Payments demo:
```bash
curl -X POST 'http://localhost:8000/api/v1/payments' \
  -H 'Content-Type: application/json' \
  -d '{"user_id":"user_pay","amount_usd":180.0,"destination_wallet":"0xabc123456789"}'
```

GRC demo:
```bash
curl -X POST 'http://localhost:8000/api/v1/grc/kyc-cases' \
  -H 'Content-Type: application/json' \
  -d '{"user_id":"user_kyc","full_name":"John Carter","country_code":"BR","declared_monthly_volume_usd":4200,"wallet_address":"0xabc777888999"}'
```

List all events:
```bash
curl 'http://localhost:8000/api/v1/events'
```

## Quality checks

```bash
cd backend
source .venv/bin/activate
pytest
ruff check .
```
