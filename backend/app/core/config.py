from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "sqlite:///./app.db"
    
    # JWT
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Encryption
    ENCRYPTION_KEY: str = "u7LpvqCsGnelkhTlzuxVOhFDntGrvRLO8YWrO32V1sA="
    
    # AI Settings
    OPENAI_API_KEY: Optional[str] = None
    
    # Execution Settings
    EXECUTION_ENGINE: str = "docker"  # docker or nsjail
    MAX_CONCURRENT_EXECUTIONS: int = 2
    EXECUTION_TIMEOUT_SECONDS: int = 10
    
    # Docker settings
    DOCKER_IMAGE: str = "python:3.13-alpine"
    
    class Config:
        env_file = ".env"

settings = Settings()
