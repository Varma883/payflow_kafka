import asyncio
from processor_service.consumers.payment_consumer import consume_payments

async def main():
    print("Starting Payment Processor Service...")
    await consume_payments()

if __name__ == "__main__":
    # We need to make sure the payment_service module is in python path or use relative imports carefully.
    # For now, running as a module: python -m processor_service.main
    asyncio.run(main())
