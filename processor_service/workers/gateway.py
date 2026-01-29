import random
import asyncio

class PaymentGatewayError(Exception):
    pass

async def charge_card(amount: float, currency: str) -> bool:
    """
    Simulate an external payment gateway call (e.g., Stripe).
    Randomly fails to demonstrate retry logic.
    """
    print(f"  [Gateway] Charging {amount} {currency}...")
    await asyncio.sleep(1) # Network latency
    
    # 20% chance of random network failure
    if random.random() < 0.2:
        print("  [Gateway] Network Error!")
        raise PaymentGatewayError("Gateway unavailable")
        
    print("  [Gateway] Success!")
    return True
