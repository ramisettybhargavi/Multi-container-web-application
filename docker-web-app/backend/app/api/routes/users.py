from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from typing import List
import logging
from app.models.user import User, UserCreate, UserUpdate
from app.services.user_service import UserService
from app.core.metrics import CACHE_HITS, CACHE_MISSES

router = APIRouter()
logger = logging.getLogger(__name__)
limiter = Limiter(key_func=get_remote_address)

@router.post("/users", response_model=User, status_code=status.HTTP_201_CREATED)
@limiter.limit("10/minute")
async def create_user(user: UserCreate, request):
    """Create a new user with rate limiting."""
    try:
        logger.info(f"Creating user with email: {user.email}")
        user_service = UserService()
        created_user = await user_service.create_user(user)
        
        if not created_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User with this email already exists"
            )
        
        logger.info(f"User created successfully: {created_user.id}")
        return created_user
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating user: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create user"
        )

@router.get("/users", response_model=List[User])
@limiter.limit("30/minute")
async def get_users(request, skip: int = 0, limit: int = 100):
    """Get users with pagination and caching."""
    try:
        if limit > 100:
            limit = 100
        
        logger.info(f"Getting users: skip={skip}, limit={limit}")
        user_service = UserService()
        users = await user_service.get_users(skip=skip, limit=limit)
        
        logger.info(f"Retrieved {len(users)} users")
        return users
    
    except Exception as e:
        logger.error(f"Error getting users: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve users"
        )

@router.get("/users/{user_id}", response_model=User)
@limiter.limit("60/minute")
async def get_user(request, user_id: str):
    """Get user by ID with caching."""
    try:
        logger.info(f"Getting user: {user_id}")
        user_service = UserService()
        user = await user_service.get_user(user_id)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        return user
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting user {user_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve user"
        )

@router.put("/users/{user_id}", response_model=User)
@limiter.limit("20/minute")
async def update_user(request, user_id: str, user_update: UserUpdate):
    """Update user with validation and cache invalidation."""
    try:
        logger.info(f"Updating user: {user_id}")
        user_service = UserService()
        updated_user = await user_service.update_user(user_id, user_update)
        
        if not updated_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        logger.info(f"User updated successfully: {user_id}")
        return updated_user
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating user {user_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update user"
        )

@router.delete("/users/{user_id}")
@limiter.limit("10/minute")
async def delete_user(request, user_id: str):
    """Delete user with related data cleanup."""
    try:
        logger.info(f"Deleting user: {user_id}")
        user_service = UserService()
        success = await user_service.delete_user(user_id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        logger.info(f"User deleted successfully: {user_id}")
        return JSONResponse(
            content={"message": "User deleted successfully"},
            status_code=status.HTTP_200_OK
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting user {user_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete user"
        )