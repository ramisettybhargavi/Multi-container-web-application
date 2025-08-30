from typing import List, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from datetime import datetime
import logging
from app.models.user import User, UserCreate, UserUpdate
from app.core.database import get_database
from app.core.redis import get_redis
from app.core.metrics import CACHE_HITS, CACHE_MISSES

logger = logging.getLogger(__name__)

class UserService:
    def __init__(self):
        self.db: AsyncIOMotorDatabase = get_database()
        self.redis = get_redis()
        self.collection = self.db.users

    async def create_user(self, user_data: UserCreate) -> Optional[User]:
        """Create a new user with duplicate email check."""
        try:
            # Check if user already exists
            existing_user = await self.collection.find_one({"email": user_data.email})
            if existing_user:
                return None
            
            # Create user document
            user_dict = user_data.dict()
            user_dict["created_at"] = datetime.utcnow()
            user_dict["updated_at"] = datetime.utcnow()
            
            # Insert user
            result = await self.collection.insert_one(user_dict)
            
            # Retrieve created user
            created_user = await self.collection.find_one({"_id": result.inserted_id})
            
            # Cache the user
            cache_key = f"user:{str(result.inserted_id)}"
            await self.redis.set(cache_key, created_user)
            
            return User(**created_user)
        
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            raise

    async def get_user(self, user_id: str) -> Optional[User]:
        """Get user by ID with caching."""
        try:
            # Check cache first
            cache_key = f"user:{user_id}"
            cached_user = await self.redis.get(cache_key)
            
            if cached_user:
                CACHE_HITS.inc()
                logger.info(f"Cache hit for user: {user_id}")
                return User(**cached_user)
            
            # Cache miss - query database
            CACHE_MISSES.inc()
            logger.info(f"Cache miss for user: {user_id}")
            
            user_doc = await self.collection.find_one({"_id": ObjectId(user_id)})
            
            if user_doc:
                # Cache the result
                await self.redis.set(cache_key, user_doc)
                return User(**user_doc)
            
            return None
        
        except Exception as e:
            logger.error(f"Error getting user {user_id}: {e}")
            raise

    async def get_users(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Get users with pagination and caching."""
        try:
            # Check cache for user list
            cache_key = f"users:skip:{skip}:limit:{limit}"
            cached_users = await self.redis.get(cache_key)
            
            if cached_users:
                CACHE_HITS.inc()
                logger.info(f"Cache hit for users list: skip={skip}, limit={limit}")
                return [User(**user) for user in cached_users]
            
            # Cache miss - query database
            CACHE_MISSES.inc()
            logger.info(f"Cache miss for users list: skip={skip}, limit={limit}")
            
            cursor = self.collection.find().skip(skip).limit(limit).sort("created_at", -1)
            users = []
            
            async for user_doc in cursor:
                users.append(User(**user_doc))
            
            # Cache the result (shorter TTL for lists)
            users_dict = [user.dict() for user in users]
            await self.redis.set(cache_key, users_dict, expire=60)  # 1 minute cache
            
            return users
        
        except Exception as e:
            logger.error(f"Error getting users: {e}")
            raise

    async def update_user(self, user_id: str, user_update: UserUpdate) -> Optional[User]:
        """Update user with cache invalidation."""
        try:
            # Prepare update data
            update_data = {k: v for k, v in user_update.dict().items() if v is not None}
            
            if not update_data:
                # Return existing user if no updates
                return await self.get_user(user_id)
            
            update_data["updated_at"] = datetime.utcnow()
            
            # Update user
            result = await self.collection.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": update_data}
            )
            
            if result.modified_count == 0:
                return None
            
            # Invalidate cache
            cache_key = f"user:{user_id}"
            await self.redis.delete(cache_key)
            
            # Return updated user
            return await self.get_user(user_id)
        
        except Exception as e:
            logger.error(f"Error updating user {user_id}: {e}")
            raise

    async def delete_user(self, user_id: str) -> bool:
        """Delete user with cache cleanup."""
        try:
            # Delete user
            result = await self.collection.delete_one({"_id": ObjectId(user_id)})
            
            if result.deleted_count == 0:
                return False
            
            # Invalidate cache
            cache_key = f"user:{user_id}"
            await self.redis.delete(cache_key)
            
            # Also delete related tasks
            await self.db.tasks.delete_many({"user_id": user_id})
            
            logger.info(f"User {user_id} and related data deleted")
            return True
        
        except Exception as e:
            logger.error(f"Error deleting user {user_id}: {e}")
            raise