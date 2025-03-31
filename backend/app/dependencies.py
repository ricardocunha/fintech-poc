from __future__ import annotations

from app.application.grc_use_cases import GrcService
from app.application.use_cases import PaymentService
from app.infrastructure.ai.grc_graph import LangGraphGrcEngine
from app.infrastructure.ai.risk_graph import LangGraphRiskEngine
from app.infrastructure.blockchain.stablecoin import StablecoinSettlementSimulator
from app.infrastructure.event_bus.in_memory import InMemoryEventBus
from app.infrastructure.repositories.in_memory_grc import InMemoryKycCaseRepository
from app.infrastructure.repositories.in_memory import InMemoryPaymentRepository


repository = InMemoryPaymentRepository()
kyc_repository = InMemoryKycCaseRepository()
event_bus = InMemoryEventBus()
risk_engine = LangGraphRiskEngine()
grc_engine = LangGraphGrcEngine()
stablecoin_gateway = StablecoinSettlementSimulator()

payment_service = PaymentService(
    repository=repository,
    risk_engine=risk_engine,
    stablecoin_gateway=stablecoin_gateway,
    event_bus=event_bus,
)

grc_service = GrcService(
    repository=kyc_repository,
    screening_engine=grc_engine,
    event_bus=event_bus,
)
