from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
import asyncio
import time
import logging
from app.core.database import get_database
from app.core.redis import get_redis
import psutil

router = APIRouter()
logger = logging.getLogger(__name__)

@router.get("/health")
async def health_check():
    """Comprehensive health check endpoint."""
    start_time = time.time()
    health_status = {
        "status": "healthy",
        "timestamp": time.time(),
        "version": "1.0.0",
        "services": {},
        "system": {}
    }
    
    # Database health check
    try:
        db = get_database()
        await db.command("ping")
        health_status["services"]["database"] = {
            "status": "healthy",
            "response_time": round((time.time() - start_time) * 1000, 2)
        }
    except Exception as e:
        health_status["services"]["database"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        health_status["status"] = "degraded"
    
    # Redis health check
    redis_start = time.time()
    try:
        redis_client = get_redis()
        if redis_client.redis:
            await redis_client.redis.ping()
            health_status["services"]["cache"] = {
                "status": "healthy",
                "response_time": round((time.time() - redis_start) * 1000, 2)
            }
        else:
            raise Exception("Redis client not initialized")
    except Exception as e:
        health_status["services"]["cache"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        health_status["status"] = "degraded"
    
    # System health
    try:
        health_status["system"] = {
            "cpu_percent": psutil.cpu_percent(),
            "memory_percent": psutil.virtual_memory().percent,
            "disk_percent": psutil.disk_usage('/').percent,
            "uptime": time.time() - psutil.boot_time()
        }
    except Exception as e:
        health_status["system"] = {"error": str(e)}
    
    # Overall response time
    health_status["response_time"] = round((time.time() - start_time) * 1000, 2)
    
    status_code = 200 if health_status["status"] == "healthy" else 503
    return JSONResponse(content=health_status, status_code=status_code)

@router.get("/ready")
async def readiness_check():
    """Kubernetes readiness probe endpoint."""
    try:
        # Quick checks for essential services
        db = get_database()
        await db.command("ping")
        
        redis_client = get_redis()
        if redis_client.redis:
            await redis_client.redis.ping()
        
        return {"status": "ready"}
    except Exception as e:
        logger.error(f"Readiness check failed: {e}")
        return JSONResponse(
            content={"status": "not ready", "error": str(e)},
            status_code=503
        )

@router.get("/live")
async def liveness_check():
    """Kubernetes liveness probe endpoint."""
    return {"status": "alive", "timestamp": time.time()}