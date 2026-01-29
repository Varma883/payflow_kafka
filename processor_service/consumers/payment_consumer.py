from aiokafka import AIOKafkaConsumer
import json
import asyncio
from payment_service.core.config import settings # reusing config for simplicity, or duplicate for decoupling

async def format_message(msg):
    return json.loads(msg.value.decode('utf-8'))

from processor_service.workers.gateway import charge_card, PaymentGatewayError
import asyncio

async def process_payment(payment_data: dict):
    payment_id = payment_data['payment_id']
    amount = payment_data['amount']
    currency = payment_data['currency']
    
    print(f"Processing payment: {payment_id}")
    
    # Retry Logic (Exponential Backoff)
    max_retries = 3
    for attempt in range(max_retries):
        try:
            await charge_card(amount, currency)
            print(f"Payment {payment_id} PROCESSED successfully.")
            # TODO: Update DB status to COMPLETED
            return
        except PaymentGatewayError:
            wait_time = 2 ** attempt
            print(f"  Retry {attempt+1}/{max_retries} for {payment_id} in {wait_time}s...")
            await asyncio.sleep(wait_time)
    
    print(f"Payment {payment_id} FAILED after {max_retries} retries.")
    # TODO: Update DB status to FAILED

async def consume_payments():
    consumer = AIOKafkaConsumer(
        settings.KAFKA_TOPIC_PAYMENTS,
        bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
        group_id="payment_processor_group",
        value_deserializer=lambda m: json.loads(m.decode('utf-8'))
    )
    await consumer.start()
    try:
        async for msg in consumer:
            payment_data = msg.value
            await process_payment(payment_data)
    finally:
        await consumer.stop()
