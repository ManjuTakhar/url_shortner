from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database settings
    # TODO: Add connection pool settings (pool_size, max_overflow)
    # TODO: Add database connection timeout settings
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/urlshortener"
    
    # Redis settings
    # TODO: Add Redis connection pool settings
    # TODO: Add Redis connection timeout settings
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None
    
    # Application settings
    BASE_URL: str = "http://localhost:8000"
    SHORT_CODE_LENGTH: int = 6
    
    # TODO: Add cache TTL configuration
    # CACHE_TTL: int = 3600
    
    # TODO: Add rate limiting configuration
    # RATE_LIMIT_PER_MINUTE: int = 60
    
    # TODO: Add URL expiration default days
    # DEFAULT_URL_EXPIRATION_DAYS: int = 365
    
    # TODO: Add maximum URL length validation
    # MAX_URL_LENGTH: int = 2048
    
    # TODO: Add maximum retry attempts for code generation
    # MAX_CODE_GENERATION_RETRIES: int = 100
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

