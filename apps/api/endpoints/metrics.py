"""
Metrics endpoints for CrokBot API.
"""

from fastapi import APIRouter, Response, HTTPException
from fastapi.responses import PlainTextResponse
import structlog
from typing import Dict, Any

from packages.observability import get_metrics, get_logger

logger = get_logger("metrics")

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.get("/", response_class=PlainTextResponse)
async def get_prometheus_metrics():
    """Get Prometheus metrics in Prometheus format."""
    try:
        metrics = get_metrics()
        metrics_output = metrics.generate_metrics()
        
        logger.debug("Prometheus metrics requested")
        
        return Response(
            content=metrics_output,
            media_type="text/plain; version=0.0.4; charset=utf-8"
        )
        
    except Exception as e:
        logger.error(f"Failed to generate Prometheus metrics: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate metrics: {str(e)}")


@router.get("/summary")
async def get_metrics_summary():
    """Get a summary of current metrics in JSON format."""
    try:
        metrics = get_metrics()
        summary = metrics.get_metrics_summary()
        
        logger.debug("Metrics summary requested")
        
        return {
            "status": "success",
            "data": summary,
            "timestamp": "2025-01-01T00:00:00Z"  # Placeholder
        }
        
    except Exception as e:
        logger.error(f"Failed to get metrics summary: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get metrics summary: {str(e)}")


@router.get("/health")
async def get_metrics_health():
    """Get metrics system health status."""
    try:
        metrics = get_metrics()
        
        # Check if metrics are working
        test_output = metrics.generate_metrics()
        
        if test_output:
            health_status = "healthy"
            message = "Metrics system is operational"
        else:
            health_status = "unhealthy"
            message = "Metrics system is not generating output"
        
        logger.debug("Metrics health check requested", status=health_status)
        
        return {
            "status": health_status,
            "message": message,
            "component": "prometheus_metrics",
            "timestamp": "2025-01-01T00:00:00Z"  # Placeholder
        }
        
    except Exception as e:
        logger.error(f"Metrics health check failed: {e}")
        return {
            "status": "unhealthy",
            "message": f"Metrics health check failed: {str(e)}",
            "component": "prometheus_metrics",
            "timestamp": "2025-01-01T00:00:00Z"  # Placeholder
        }
