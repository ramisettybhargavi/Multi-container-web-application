import aioredis
import json
import logging
from typing import Optional, Any
from app.core.config import settings

logger = logging.getLogger(__name__)

class RedisClient:
    def __init__(self):
        self.redis: Optional[aioredis.Redis] = None
    
    async def connect(self):
        """Connect to Redis."""
        try:
            logger.info("Connecting to Redis...")
            self.redis = aioredis.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True,
                retry_on_timeout=True,
                socket_keepalive=True,
                socket_keepalive_options={},
                health_check_interval=30
            )
            
            # Test connection
            await self.redis.ping()
            logger.info("Successfully connected to Redis")
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            raise
    
    async def disconnect(self):
        """Disconnect from Redis."""
        try:
            if self.redis:
                await self.redis.close()
            logger.info("Disconnected from Redis")
        except Exception as e:
            logger.error(f"Error disconnecting from Redis: {e}")
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from Redis with JSON deserialization."""
        try:
            if not self.redis:
                return None
            
            value = await self.redis.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            logger.error(f"Error getting key {key} from Redis: {e}")
            return None
    
    async def set(self, key: str, value: Any, expire: int = None) -> bool:
        """Set value in Redis with JSON serialization."""
        try:
            if not self.redis:
                return False
            
            serialized_value = json.dumps(value, default=str)
            await self.redis.set(key, serialized_value, ex=expire or settings.CACHE_TTL)
            return True
        except Exception as e:
            logger.error(f"Error setting key {key} in Redis: {e}")
            return False
    
    async def delete(self, key: str) -> bool:
        """Delete key from Redis."""
        try:
            if not self.redis:
                return False
            
            result = await self.redis.delete(key)
            return result > 0
        except Exception as e:
            logger.error(f"Error deleting key {key} from Redis: {e}")
            return False

# Global Redis client instance
redis_client = RedisClient()

async def connect_to_redis():
    """Initialize Redis connection."""
    await redis_client.connect()

async def close_redis_connection():
    """Close Redis connection."""
    await redis_client.disconnect()

def get_redis() -> RedisClient:
    """Get Redis client instance."""
    return redis_client