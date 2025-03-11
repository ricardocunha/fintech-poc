# Backend

FastAPI microservice for a fintech PoC with:
- Hexagonal architecture
- Event-driven flow
- AI risk scoring with LangChain + LangGraph
- Stablecoin settlement simulator

## Quick start

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
uvicorn app.main:app --reload
```

Run tests:

```bash
pytest
```
