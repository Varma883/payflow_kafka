# PayFlow

A Production-Grade Async Payment Processing Platform built with FastAPI, MongoDB, Kafka, and Redis.

## Architecture

1.  **Auth Service**: Handles User Login (Google OAuth) and JWT Issuance.
2.  **Payment Service**: Accepts Payment Intents, checks Idempotency, and publishes events.
3.  **Processor Service**: Consumes events, calls Mock Gateway (with retries), and updates status.
4.  **Infrastructure**: Docker Compose (MongoDB, Redis, Kafka, Zookeeper).

## Prerequisites

- Docker & Docker Compose
- Python 3.9+

## Setup

1.  **Install Python Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
    *(Note: You may need to create a requirements.txt from the imports used)*
    Key libs: `fastapi`, `uvicorn`, `beanie`, `motor`, `redis`, `aiokafka`, `pydantic-settings`, `python-jose`, `httpx`.

2.  **Start Infrastructure**:
    ```bash
    docker-compose up -d
    ```

## Running the Services

You will need 3 separate terminal windows:

### 1. Auth Service
```bash
uvicorn auth_service.main:app --reload --port 8001
```

### 2. Payment Service
```bash
uvicorn payment_service.main:app --reload --port 8002
```

### 3. Processor Service
```bash
python -m processor_service.main
```

## API Usage

### Auth (Port 8001)
- `POST /auth/google-login?code=...` -> Returns JWT

### Payment (Port 8002)
- `POST /api/v1/payments`
- Headers:
    - `Authorization`: `Bearer <JWT>` (Note: currently skipped mock user)
    - `Idempotency-Key`: `unique-uuid-here`
- Body:
    ```json
    {
      "amount": 100.00,
      "currency": "USD"
    }
    ```

## Features Implemented
- **Async/Await**: Non-blocking I/O.
- **Kafka**: Decoupled event-driven architecture.
- **Redis**: Caching and Idempotency keys.
- **MongoDB**: Flexible document storage with Beanie.
- **Reliability**: Exponential backoff retries for gateway failures.
