from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Payment Service"
    MONGO_URI: str = "mongodb://admin:password@localhost:27017"
    DATABASE_NAME: str = "payflow_payments"
    
    REDIS_URL: str = "redis://localhost:6379"
    
    KAFKA_BOOTSTRAP_SERVERS: str = "localhost:9092"
    KAFKA_TOPIC_PAYMENTS: str = "payment.created"

    class Config:
        env_file = ".env"

settings = Settings()
