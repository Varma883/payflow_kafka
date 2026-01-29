# PayFlow - Setup and Testing Guide

## Prerequisites

- Python 3.9+ (you have Python 3.13.2)
- Docker & Docker Compose installed
- Virtual Environment already set up at `venv/`

---

## Step 1: Start Infrastructure Services

Open a terminal and run:

```bash
docker-compose up -d
```

This will start:
- **MongoDB** (port 27017) - User and payment data
- **Redis** (port 6379) - Caching and idempotency keys
- **Zookeeper** (port 2181) - Kafka coordination
- **Kafka** (port 9092) - Event streaming

**Verify services are running:**
```bash
docker-compose ps
```

---

## Step 2: Activate Virtual Environment (Optional)

If not already activated:

```bash
# Windows
venv\Scripts\Activate.ps1

# Or use full path
D:/Back_end/Python/payflow/venv/Scripts/python.exe
```

---

## Step 3: Start the Three Microservices

Open **3 separate terminal windows** in the project root directory:

### Terminal 1: Auth Service (Port 8001)

```bash
D:/Back_end/Python/payflow/venv/Scripts/python.exe -m uvicorn auth_service.main:app --port 8001 --reload
```

Expected output:
```
INFO:     Uvicorn running on http://127.0.0.1:8001 (Press CTRL+C to quit)
INFO:     Application startup complete.
```

### Terminal 2: Payment Service (Port 8002)

```bash
D:/Back_end/Python/payflow/venv/Scripts/python.exe -m uvicorn payment_service.main:app --port 8002 --reload
```

Expected output:
```
INFO:     Uvicorn running on http://127.0.0.1:8002 (Press CTRL+C to quit)
INFO:     Application startup complete.
```

### Terminal 3: Processor Service

```bash
D:/Back_end/Python/payflow/venv/Scripts/python.exe -m processor_service.main
```

Expected output:
```
Starting Payment Processor Service...
```

The processor will start consuming Kafka messages automatically.

---

## Step 4: Test the Services

### 4.1 Health Check - Auth Service

```bash
curl http://localhost:8001/
```

**Expected Response:**
```json
{"status":"ok"}
```

---

### 4.2 Get Test Token - Auth Service

```bash
curl http://localhost:8001/auth/test-token
```

**Expected Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

---

### 4.3 Create Payment Intent - Payment Service

First, get a test token from step 4.2, then use it to create a payment:

```bash
curl -X POST http://localhost:8002/payments \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: unique-key-12345" \
  -d '{
    "amount": 99.99,
    "currency": "USD",
    "payment_method_id": "pm_test_visa"
  }'
```

**Expected Response:**
```json
{
  "id": "507f1f77bcf86cd799439011",
  "user_id": "test_user_123",
  "amount": 99.99,
  "currency": "USD",
  "status": "PENDING",
  "payment_method_id": "pm_test_visa",
  "created_at": "2026-01-10T10:00:00"
}
```

---

### 4.4 Test Idempotency

Send the same payment request again with the **same Idempotency-Key**:

```bash
curl -X POST http://localhost:8002/payments \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: unique-key-12345" \
  -d '{
    "amount": 99.99,
    "currency": "USD",
    "payment_method_id": "pm_test_visa"
  }'
```

**Expected Response:** Same as before (no duplicate payment created)

---

### 4.5 Monitor Processor Service

Check the Terminal 3 output to see payment processing:

```
Starting Payment Processor Service...
Processing payment: 507f1f77bcf86cd799439011
  [Gateway] Charging 99.99 USD...
  [Gateway] Success!
Payment 507f1f77bcf86cd799439011 PROCESSED successfully.
```

---

## Full Testing Workflow (End-to-End)

```bash
# 1. Get auth token
TOKEN=$(curl -s http://localhost:8001/auth/test-token | jq -r '.access_token')

# 2. Create first payment
PAYMENT1=$(curl -s -X POST http://localhost:8002/payments \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: payment-001" \
  -d '{
    "amount": 50.00,
    "currency": "USD",
    "payment_method_id": "pm_test_visa"
  }')

echo $PAYMENT1

# 3. Create second payment (different)
curl -X POST http://localhost:8002/payments \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: payment-002" \
  -d '{
    "amount": 150.00,
    "currency": "EUR",
    "payment_method_id": "pm_test_visa"
  }'

# 4. Check processor logs (look at Terminal 3)
```

---

## Troubleshooting

### Port Already in Use
If port 8001 or 8002 is already in use:

```bash
# Find process using port
netstat -ano | findstr :8001

# Kill process (replace PID)
taskkill /PID <PID> /F

# Or use different ports
uvicorn auth_service.main:app --port 8003
uvicorn payment_service.main:app --port 8004
```

### Kafka Connection Errors
Ensure `docker-compose up -d` was run and all containers are running:

```bash
docker-compose ps

# If not running, start them
docker-compose up -d

# Check logs
docker-compose logs kafka
```

### Database Connection Errors
MongoDB should be running on `mongodb://admin:password@localhost:27017`

```bash
# Test MongoDB connection
mongosh mongodb://admin:password@localhost:27017
```

### Module Import Errors
Ensure you're using the correct Python path:

```bash
D:/Back_end/Python/payflow/venv/Scripts/python.exe -c "import aiokafka; print('OK')"
```

---

## API Endpoints Summary

| Service | Method | Endpoint | Description |
|---------|--------|----------|-------------|
| Auth | GET | `/` | Health check |
| Auth | POST | `/auth/google-login` | Google OAuth login |
| Auth | GET | `/auth/test-token` | Get test JWT token |
| Payment | POST | `/payments` | Create payment intent |
| Payment | GET | `/payments/{id}` | Get payment details |

---

## Architecture Flow

```
User Request
    ↓
[Auth Service] (8001)
    ↓ (JWT Token)
    ↓
[Payment Service] (8002)
    ├→ Check Idempotency (Redis)
    └→ Publish Event (Kafka)
       ↓
    [Processor Service]
       ├→ Consume Event (Kafka)
       ├→ Call Payment Gateway
       └→ Update Status (MongoDB)
```

---

## Environment Variables

The services use these default values from `config.py`:

- **MongoDB**: `mongodb://admin:password@localhost:27017`
- **Redis**: `redis://localhost:6379`
- **Kafka**: `localhost:9092`
- **JWT Secret**: `supersecret` (⚠️ Change in production)
- **Google OAuth**: Configure in `.env` file

---

## Stopping Services

To stop all services:

```bash
# Stop microservices
# Press Ctrl+C in each terminal

# Stop Docker containers
docker-compose down

# Remove volumes (optional)
docker-compose down -v
```
