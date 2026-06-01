from redis.asyncio import Redis
from ..config.setttings import settings

redis_client = Redis(
    host="localhost",
    port=6380,
    password=settings.redis_password,
    decode_responses=True
)