from beanie import Document
from pydantic import EmailStr
from typing import Optional
from datetime import datetime

class User(Document):
    email: EmailStr
    google_id: str
    full_name: Optional[str] = None
    picture: Optional[str] = None
    created_at: datetime = datetime.utcnow()
    is_active: bool = True
    is_superuser: bool = False

    class Settings:
        name = "users"
