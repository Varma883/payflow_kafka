from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from auth_service.core.config import settings
from auth_service.models.user import User

async def init_db():
    client = AsyncIOMotorClient(settings.MONGO_URI)
    await init_beanie(database=client[settings.DATABASE_NAME], document_models=[User])
