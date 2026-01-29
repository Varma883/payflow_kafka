from jose import jwt
from datetime import datetime, timedelta

def create_access_token(data: dict):
    payload = data.copy()
    payload["exp"] = datetime.utcnow() + timedelta(hours=1)
    return jwt.encode(payload, "supersecret", algorithm="HS256")
