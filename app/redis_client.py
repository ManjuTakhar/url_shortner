import redis
from app.config import settings

# TODO: Add connection pool configuration for Redis
# TODO: Add error handling and retry logic for Redis connection failures
# TODO: Add health check method to verify Redis connectivity
# TODO: Add connection timeout configuration
redis_client = redis.Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    db=settings.REDIS_DB,
    password=settings.REDIS_PASSWORD,
    decode_responses=True
)

