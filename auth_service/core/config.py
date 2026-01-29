from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    GOOGLE_CLIENT_ID: str = "your-google-client-id"
    GOOGLE_CLIENT_SECRET: str = "your-google-client-secret"
    JWT_SECRET: str = "supersecret"
    JWT_ALGO: str = "HS256"
    MONGO_URI: str = "mongodb://admin:password@localhost:27017"
    DATABASE_NAME: str = "payflow_auth"

    class Config:
        env_file = ".env"

settings = Settings()
