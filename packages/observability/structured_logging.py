"""
Structured logging with correlation IDs for CrokBot.
"""

import asyncio
import json
import logging
import sys
import time
import uuid
from contextlib import asynccontextmanager, contextmanager
from typing import Any, Dict, Optional, Union
from datetime import datetime
import structlog
from structlog.typing import FilteringBoundLogger

# Configure structlog for structured logging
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


class CorrelationContext:
    """Manages correlation IDs and context for distributed tracing."""
    
    def __init__(self):
        self._context = asyncio.create_task_local()
    
    @property
    def correlation_id(self) -> Optional[str]:
        """Get the current correlation ID."""
        return getattr(self._context, 'correlation_id', None)
    
    @correlation_id.setter
    def correlation_id(self, value: str):
        """Set the current correlation ID."""
        self._context.correlation_id = value
    
    @property
    def request_id(self) -> Optional[str]:
        """Get the current request ID."""
        return getattr(self._context, 'request_id', None)
    
    @request_id.setter
    def request_id(self, value: str):
        """Set the current request ID."""
        self._context.request_id = value
    
    @property
    def user_id(self) -> Optional[str]:
        """Get the current user ID."""
        return getattr(self._context, 'user_id', None)
    
    @user_id.setter
    def user_id(self, value: str):
        """Set the current user ID."""
        self._context.user_id = value
    
    @property
    def session_id(self) -> Optional[str]:
        """Get the current session ID."""
        return getattr(self._context, 'session_id', None)
    
    @session_id.setter
    def session_id(self, value: str):
        """Set the current session ID."""
        self._context.session_id = value
    
    def get_context(self) -> Dict[str, Any]:
        """Get the current context as a dictionary."""
        context = {}
        if self.correlation_id:
            context['correlation_id'] = self.correlation_id
        if self.request_id:
            context['request_id'] = self.request_id
        if self.user_id:
            context['user_id'] = self.user_id
        if self.session_id:
            context['session_id'] = self.session_id
        return context
    
    def clear_context(self):
        """Clear all context values."""
        self._context.correlation_id = None
        self._context.request_id = None
        self._context.user_id = None
        self._context.session_id = None


# Global correlation context
correlation_context = CorrelationContext()


class StructuredLogger:
    """Enhanced structured logger with correlation ID support."""
    
    def __init__(self, name: str):
        self.name = name
        self._logger = structlog.get_logger(name)
    
    def _bind_context(self, **kwargs) -> FilteringBoundLogger:
        """Bind correlation context and additional fields to the logger."""
        context = correlation_context.get_context()
        context.update(kwargs)
        return self._logger.bind(**context)
    
    def debug(self, message: str, **kwargs):
        """Log debug message with correlation context."""
        self._bind_context(**kwargs).debug(message)
    
    def info(self, message: str, **kwargs):
        """Log info message with correlation context."""
        self._bind_context(**kwargs).info(message)
    
    def warning(self, message: str, **kwargs):
        """Log warning message with correlation context."""
        self._bind_context(**kwargs).warning(message)
    
    def error(self, message: str, **kwargs):
        """Log error message with correlation context."""
        self._bind_context(**kwargs).error(message)
    
    def critical(self, message: str, **kwargs):
        """Log critical message with correlation context."""
        self._bind_context(**kwargs).critical(message)
    
    def exception(self, message: str, **kwargs):
        """Log exception message with correlation context."""
        self._bind_context(**kwargs).exception(message)
    
    def log_metric(self, metric_name: str, value: Union[int, float], **kwargs):
        """Log a metric with correlation context."""
        self._bind_context(
            metric_name=metric_name,
            metric_value=value,
            log_type="metric",
            **kwargs
        ).info(f"Metric: {metric_name} = {value}")
    
    def log_event(self, event_name: str, event_data: Dict[str, Any], **kwargs):
        """Log an event with correlation context."""
        self._bind_context(
            event_name=event_name,
            event_data=event_data,
            log_type="event",
            **kwargs
        ).info(f"Event: {event_name}")
    
    def log_performance(self, operation: str, duration_ms: float, **kwargs):
        """Log performance metrics with correlation context."""
        self._bind_context(
            operation=operation,
            duration_ms=duration_ms,
            log_type="performance",
            **kwargs
        ).info(f"Performance: {operation} took {duration_ms:.2f}ms")
    
    def log_business_event(self, event_type: str, entity_id: str, **kwargs):
        """Log business events with correlation context."""
        self._bind_context(
            event_type=event_type,
            entity_id=entity_id,
            log_type="business",
            **kwargs
        ).info(f"Business Event: {event_type} for {entity_id}")


def get_logger(name: str) -> StructuredLogger:
    """Get a structured logger instance."""
    return StructuredLogger(name)


@contextmanager
def correlation_context_manager(
    correlation_id: Optional[str] = None,
    request_id: Optional[str] = None,
    user_id: Optional[str] = None,
    session_id: Optional[str] = None
):
    """Context manager for correlation context."""
    # Store original values
    original_correlation_id = correlation_context.correlation_id
    original_request_id = correlation_context.request_id
    original_user_id = correlation_context.user_id
    original_session_id = correlation_context.session_id
    
    try:
        # Set new values
        if correlation_id:
            correlation_context.correlation_id = correlation_id
        if request_id:
            correlation_context.request_id = request_id
        if user_id:
            correlation_context.user_id = user_id
        if session_id:
            correlation_context.session_id = session_id
        
        yield correlation_context
        
    finally:
        # Restore original values
        correlation_context.correlation_id = original_correlation_id
        correlation_context.request_id = original_request_id
        correlation_context.user_id = original_user_id
        correlation_context.session_id = original_session_id


@asynccontextmanager
async def async_correlation_context_manager(
    correlation_id: Optional[str] = None,
    request_id: Optional[str] = None,
    user_id: Optional[str] = None,
    session_id: Optional[str] = None
):
    """Async context manager for correlation context."""
    # Store original values
    original_correlation_id = correlation_context.correlation_id
    original_request_id = correlation_context.request_id
    original_user_id = correlation_context.user_id
    original_session_id = correlation_context.session_id
    
    try:
        # Set new values
        if correlation_id:
            correlation_context.correlation_id = correlation_id
        if request_id:
            correlation_context.request_id = request_id
        if user_id:
            correlation_context.user_id = user_id
        if session_id:
            correlation_context.session_id = session_id
        
        yield correlation_context
        
    finally:
        # Restore original values
        correlation_context.correlation_id = original_correlation_id
        correlation_context.request_id = original_request_id
        correlation_context.user_id = original_user_id
        correlation_context.session_id = original_session_id


def generate_correlation_id() -> str:
    """Generate a new correlation ID."""
    return str(uuid.uuid4())


def generate_request_id() -> str:
    """Generate a new request ID."""
    return f"req_{int(time.time() * 1000)}_{uuid.uuid4().hex[:8]}"


class LoggingMiddleware:
    """FastAPI middleware for structured logging with correlation IDs."""
    
    def __init__(self, app):
        self.app = app
        self.logger = get_logger("http.middleware")
    
    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        
        # Generate correlation and request IDs
        correlation_id = generate_correlation_id()
        request_id = generate_request_id()
        
        # Set context
        correlation_context.correlation_id = correlation_id
        correlation_context.request_id = request_id
        
        # Log request start
        self.logger.info(
            "HTTP request started",
            method=scope.get("method", "UNKNOWN"),
            path=scope.get("path", "UNKNOWN"),
            correlation_id=correlation_id,
            request_id=request_id
        )
        
        start_time = time.time()
        
        try:
            await self.app(scope, receive, send)
            
            # Log successful completion
            duration = (time.time() - start_time) * 1000
            self.logger.info(
                "HTTP request completed",
                method=scope.get("method", "UNKNOWN"),
                path=scope.get("path", "UNKNOWN"),
                duration_ms=duration,
                correlation_id=correlation_id,
                request_id=request_id
            )
            
        except Exception as e:
            # Log error
            duration = (time.time() - start_time) * 1000
            self.logger.error(
                "HTTP request failed",
                method=scope.get("method", "UNKNOWN"),
                path=scope.get("path", "UNKNOWN"),
                duration_ms=duration,
                error=str(e),
                correlation_id=correlation_id,
                request_id=request_id,
                exc_info=True
            )
            raise
        finally:
            # Clear context
            correlation_context.clear_context()


class PerformanceLogger:
    """Performance logging utility with correlation context."""
    
    def __init__(self, logger: StructuredLogger):
        self.logger = logger
    
    @contextmanager
    def log_operation(self, operation_name: str, **kwargs):
        """Context manager for logging operation performance."""
        start_time = time.time()
        try:
            yield
        finally:
            duration = (time.time() - start_time) * 1000
            self.logger.log_performance(operation_name, duration, **kwargs)
    
    @asynccontextmanager
    async def log_async_operation(self, operation_name: str, **kwargs):
        """Async context manager for logging operation performance."""
        start_time = time.time()
        try:
            yield
        finally:
            duration = (time.time() - start_time) * 1000
            self.logger.log_performance(operation_name, duration, **kwargs)


class AuditLogger:
    """Audit logging utility for compliance and tracking."""
    
    def __init__(self, logger: StructuredLogger):
        self.logger = logger
    
    def log_data_access(self, user_id: str, resource_type: str, resource_id: str, action: str, **kwargs):
        """Log data access for audit purposes."""
        self.logger.log_business_event(
            event_type="data_access",
            entity_id=resource_id,
            user_id=user_id,
            resource_type=resource_type,
            action=action,
            **kwargs
        )
    
    def log_data_modification(self, user_id: str, resource_type: str, resource_id: str, action: str, changes: Dict[str, Any], **kwargs):
        """Log data modifications for audit purposes."""
        self.logger.log_business_event(
            event_type="data_modification",
            entity_id=resource_id,
            user_id=user_id,
            resource_type=resource_type,
            action=action,
            changes=changes,
            **kwargs
        )
    
    def log_compliance_event(self, event_type: str, user_id: str, details: Dict[str, Any], **kwargs):
        """Log compliance-related events."""
        self.logger.log_business_event(
            event_type=event_type,
            entity_id=user_id,
            compliance_details=details,
            **kwargs
        )


# Convenience functions
def log_with_correlation(
    correlation_id: str,
    message: str,
    level: str = "info",
    **kwargs
):
    """Log a message with a specific correlation ID."""
    with correlation_context_manager(correlation_id=correlation_id):
        logger = get_logger("correlation")
        getattr(logger, level)(message, **kwargs)


def log_performance_with_correlation(
    correlation_id: str,
    operation: str,
    duration_ms: float,
    **kwargs
):
    """Log performance metrics with a specific correlation ID."""
    with correlation_context_manager(correlation_id=correlation_id):
        logger = get_logger("performance")
        logger.log_performance(operation, duration_ms, **kwargs)


def log_business_event_with_correlation(
    correlation_id: str,
    event_type: str,
    entity_id: str,
    **kwargs
):
    """Log business events with a specific correlation ID."""
    with correlation_context_manager(correlation_id=correlation_id):
        logger = get_logger("business")
        logger.log_business_event(event_type, entity_id, **kwargs)
