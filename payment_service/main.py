from fastapi import FastAPI
from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from payment_service.core.config import settings
from payment_service.models.payment import PaymentIntent
from payment_service.api.routes import router as payment_router
from payment_service.core.kafka import close_kafka_producer

app = FastAPI(title="Payment Service")

@app.on_event("startup")
async def on_startup():
    # Init MongoDB
    client = AsyncIOMotorClient(settings.MONGO_URI)
    await init_beanie(database=client[settings.DATABASE_NAME], document_models=[PaymentIntent])

@app.on_event("shutdown")
async def on_shutdown():
    await close_kafka_producer()

app.include_router(payment_router, prefix="/api/v1")

@app.get("/health")
def health():
    return {"status": "ok"}
