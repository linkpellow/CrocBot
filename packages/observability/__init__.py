"""
Observability package for CrokBot.
"""

from .structured_logging import (
    StructuredLogger,
    CorrelationContext,
    LoggingMiddleware,
    PerformanceLogger,
    AuditLogger,
    get_logger,
    correlation_context_manager,
    async_correlation_context_manager,
    generate_correlation_id,
    generate_request_id,
    log_with_correlation,
    log_performance_with_correlation,
    log_business_event_with_correlation
)

from .prometheus_metrics import (
    CrokBotMetrics,
    get_metrics,
    start_metrics_collection
)

__all__ = [
    "StructuredLogger",
    "CorrelationContext",
    "LoggingMiddleware",
    "PerformanceLogger",
    "AuditLogger",
    "get_logger",
    "correlation_context_manager",
    "async_correlation_context_manager",
    "generate_correlation_id",
    "generate_request_id",
    "log_with_correlation",
    "log_performance_with_correlation",
    "log_business_event_with_correlation",
    "CrokBotMetrics",
    "get_metrics",
    "start_metrics_collection"
]
