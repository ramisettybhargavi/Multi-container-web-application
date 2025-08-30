from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
import psutil
import asyncio
from fastapi import FastAPI, Response
from fastapi.routing import APIRoute
import logging

logger = logging.getLogger(__name__)

# Metrics definitions
REQUESTS_TOTAL = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

REQUEST_DURATION = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration in seconds',
    ['method', 'endpoint']
)

ACTIVE_CONNECTIONS = Gauge(
    'active_connections_total',
    'Total active connections'
)

DATABASE_CONNECTIONS = Gauge(
    'database_connections_active',
    'Active database connections'
)

CACHE_HITS = Counter(
    'cache_hits_total',
    'Total cache hits'
)

CACHE_MISSES = Counter(
    'cache_misses_total',
    'Total cache misses'
)

# System metrics
CPU_USAGE = Gauge(
    'system_cpu_usage_percent',
    'System CPU usage percentage'
)

MEMORY_USAGE = Gauge(
    'system_memory_usage_bytes',
    'System memory usage in bytes'
)

DISK_USAGE = Gauge(
    'system_disk_usage_percent',
    'System disk usage percentage'
)

def setup_metrics(app: FastAPI):
    """Setup metrics endpoint and background tasks."""
    
    @app.get("/metrics")
    async def metrics():
        """Prometheus metrics endpoint."""
        # Update system metrics
        await update_system_metrics()
        
        return Response(
            generate_latest(),
            media_type=CONTENT_TYPE_LATEST
        )
    
    # Start background metrics collection
    asyncio.create_task(collect_system_metrics())

async def update_system_metrics():
    """Update system metrics."""
    try:
        # CPU usage
        cpu_percent = psutil.cpu_percent(interval=1)
        CPU_USAGE.set(cpu_percent)
        
        # Memory usage
        memory = psutil.virtual_memory()
        MEMORY_USAGE.set(memory.used)
        
        # Disk usage
        disk = psutil.disk_usage('/')
        DISK_USAGE.set((disk.used / disk.total) * 100)
        
    except Exception as e:
        logger.error(f"Error updating system metrics: {e}")

async def collect_system_metrics():
    """Background task to collect system metrics."""
    while True:
        try:
            await update_system_metrics()
            await asyncio.sleep(30)  # Update every 30 seconds
        except Exception as e:
            logger.error(f"Error in metrics collection task: {e}")
            await asyncio.sleep(30)
