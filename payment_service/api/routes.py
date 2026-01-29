from fastapi import APIRouter, Depends, HTTPException
from payment_service.models.payment import PaymentIntent, PaymentCreate, PaymentStatus
from payment_service.core.kafka import get_kafka_producer
from payment_service.core.redis import get_redis
from payment_service.core.config import settings
from aiokafka import AIOKafkaProducer
from redis.asyncio import Redis
import uuid

router = APIRouter()

# TODO: Add specific user authentication dependency
# For now, we will simulate a user_id
async def get_current_user_id():
    return "test_user_123" 

from fastapi import APIRouter, Depends, HTTPException, Header
    
# ... imports ...

@router.post("/payments", response_model=PaymentIntent)
async def create_payment(
    payload: PaymentCreate,
    idempotency_key: str = Header(..., alias="Idempotency-Key"),
    user_id: str = Depends(get_current_user_id),
    producer: AIOKafkaProducer = Depends(get_kafka_producer),
    redis: Redis = Depends(get_redis)
):
    # 1. Idempotency Check
    # Check if we have already processed this key
    cached_key = f"idempotency:{idempotency_key}"
    if await redis.exists(cached_key):
        raise HTTPException(
            status_code=409, 
            detail="Request already processed (Idempotency Key used)"
        )
    
    # Lock/Mark this key as being processed (or store result)
    # Ideally we store the result and return it if called again.
    # For now, we block reuse.
    await redis.setex(cached_key, 24 * 3600, "processed")

    # 2. Save to MongoDB (Pending)
    payment = PaymentIntent(
        user_id=user_id,
        amount=payload.amount,
        currency=payload.currency,
        status=PaymentStatus.PENDING
    )
    await payment.create()

    # 3. Cache in Redis
    await redis.setex(f"payment:{payment.id}", 3600, payment.json())

    # 4. Publish Event to Kafka
    event = {
        "payment_id": str(payment.id),
        "user_id": payment.user_id,
        "amount": payment.amount,
        "currency": payment.currency,
        "status": payment.status
    }
    await producer.send_and_wait(settings.KAFKA_TOPIC_PAYMENTS, event)

    return payment
