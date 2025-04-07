from __future__ import annotations

from fastapi import FastAPI

from app.api.routes import router

app = FastAPI(
    title="Web3 + AI Fintech PoC",
    description="Portfolio project: payments microservice with risk graph and stablecoin settlement simulation.",
    version="0.1.0",
)
app.include_router(router, prefix="/api/v1", tags=["fintech"])
