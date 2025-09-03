"""
Celery application configuration for CrokBot worker.
"""

from celery import Celery
from celery.schedules import crontab
import structlog
import os

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

# Get Redis configuration from environment
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = os.getenv("REDIS_PORT", "6379")
REDIS_DB = os.getenv("REDIS_DB", "0")
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD", "")

# Build Redis URL
if REDIS_PASSWORD:
    REDIS_URL = f"redis://:{REDIS_PASSWORD}@{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}"
else:
    REDIS_URL = f"redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}"

# Create Celery application
celery_app = Celery(
    "crokbot",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=[
        "apps.worker.tasks.enrichment",
        "apps.worker.tasks.scraping",
        "apps.worker.tasks.validation",
        "apps.worker.tasks.export"
    ]
)

# Celery configuration
celery_app.conf.update(
    # Task serialization
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    
    # Task execution
    task_always_eager=False,
    task_eager_propagates=True,
    task_ignore_result=False,
    task_store_errors_even_if_ignored=True,
    
    # Worker configuration
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
    worker_disable_rate_limits=False,
    
    # Task routing
    task_routes={
        "enrichment.*": {"queue": "enrichment"},
        "scraping.*": {"queue": "scraping"},
        "validation.*": {"queue": "validation"},
        "export.*": {"queue": "export"},
        "maintenance.*": {"queue": "maintenance"}
    },
    
    # Queue configuration
    task_default_queue="default",
    task_default_exchange="default",
    task_default_routing_key="default",
    
    # Result backend
    result_expires=3600,  # 1 hour
    result_persistent=True,
    
    # Task retry configuration
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    task_remote_tracebacks=True,
    
    # Beat scheduler configuration
    beat_schedule={
        "refresh-stale-leads": {
            "task": "enrichment.refresh_stale_leads",
            "schedule": crontab(hour=2, minute=0),  # Daily at 2 AM
            "options": {"queue": "maintenance"}
        },
        "cleanup-old-evidence": {
            "task": "enrichment.cleanup_old_evidence",
            "schedule": crontab(hour=3, minute=0),  # Daily at 3 AM
            "options": {"queue": "maintenance"}
        },
        "health-check": {
            "task": "maintenance.health_check",
            "schedule": crontab(minute="*/15"),  # Every 15 minutes
            "options": {"queue": "maintenance"}
        }
    },
    
    # Logging
    worker_log_format="[%(asctime)s: %(levelname)s/%(processName)s] %(message)s",
    worker_task_log_format="[%(asctime)s: %(levelname)s/%(processName)s] [%(task_name)s(%(task_id)s)] %(message)s"
)

# Task error handling
@celery_app.task_failure.connect
def handle_task_failure(sender, task_id, exception, args, kwargs, traceback, einfo):
    """Handle task failures."""
    logger.error(
        "Task failed",
        task_id=task_id,
        task_name=sender.name,
        exception=str(exception),
        args=args,
        kwargs=kwargs,
        traceback=traceback,
        exc_info=einfo
    )

@celery_app.task_success.connect
def handle_task_success(sender, result, args, kwargs):
    """Handle task successes."""
    logger.info(
        "Task completed successfully",
        task_id=sender.request.id,
        task_name=sender.name,
        result=result
    )

@celery_app.task_revoked.connect
def handle_task_revoked(sender, request, terminated, signum, expired):
    """Handle task revocations."""
    logger.warning(
        "Task revoked",
        task_id=request.id,
        task_name=sender.name,
        terminated=terminated,
        signum=signum,
        expired=expired
    )

# Health check task
@celery_app.task(name="maintenance.health_check")
def health_check():
    """Worker health check task."""
    logger.info("Worker health check completed")
    return {"status": "healthy", "worker": "crokbot"}

if __name__ == "__main__":
    celery_app.start()
