from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    # Application
    PROJECT_NAME: str = "DevOps Web Stack"
    VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Security
    SECRET_KEY: str = "your-super-secret-key-change-in-production"
    ALLOWED_HOSTS: List[str] = ["*"]
    
    # Database
    MONGODB_URL: str = "mongodb://mongo:27017"
    DATABASE_NAME: str = "devops_app"
    
    # Redis
    REDIS_URL: str = "redis://redis:6379"
    CACHE_TTL: int = 300  # 5 minutes
    
    # Monitoring
    METRICS_PORT: int = 8001
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()