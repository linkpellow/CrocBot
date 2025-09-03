"""
Prometheus metrics for CrokBot observability.
"""

import time
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from prometheus_client import (
    Counter, Histogram, Gauge, Summary, Info,
    generate_latest, CONTENT_TYPE_LATEST, REGISTRY
)
from prometheus_client.core import CollectorRegistry
import psutil
import asyncio

from .structured_logging import get_logger


class CrokBotMetrics:
    """Comprehensive metrics collection for CrokBot."""
    
    def __init__(self):
        self.logger = get_logger("metrics")
        self.registry = CollectorRegistry()
        
        # HTTP Metrics
        self.http_requests_total = Counter(
            'crokbot_http_requests_total',
            'Total number of HTTP requests',
            ['method', 'endpoint', 'status_code'],
            registry=self.registry
        )
        
        self.http_request_duration_seconds = Histogram(
            'crokbot_http_request_duration_seconds',
            'HTTP request duration in seconds',
            ['method', 'endpoint'],
            buckets=[0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0],
            registry=self.registry
        )
        
        # Business Metrics
        self.leads_processed_total = Counter(
            'crokbot_leads_processed_total',
            'Total number of leads processed',
            ['status', 'source', 'lead_type'],
            registry=self.registry
        )
        
        self.leads_enriched_total = Counter(
            'crokbot_leads_enriched_total',
            'Total number of leads enriched',
            ['enrichment_type', 'confidence_level'],
            registry=self.registry
        )
        
        self.exports_generated_total = Counter(
            'crokbot_exports_generated_total',
            'Total number of exports generated',
            ['export_type', 'format', 'status'],
            registry=self.registry
        )
        
        # Validation Metrics
        self.email_validations_total = Counter(
            'crokbot_email_validations_total',
            'Total number of email validations',
            ['validation_type', 'result', 'confidence_level'],
            registry=self.registry
        )
        
        self.phone_validations_total = Counter(
            'crokbot_phone_validations_total',
            'Total number of phone validations',
            ['validation_type', 'result', 'confidence_level'],
            registry=self.registry
        )
        
        # Scraping Metrics
        self.scraping_requests_total = Counter(
            'crokbot_scraping_requests_total',
            'Total number of scraping requests',
            ['source', 'status', 'scraper_type'],
            registry=self.registry
        )
        
        self.scraping_duration_seconds = Histogram(
            'crokbot_scraping_duration_seconds',
            'Scraping operation duration in seconds',
            ['source', 'scraper_type'],
            buckets=[1.0, 5.0, 10.0, 30.0, 60.0, 120.0],
            registry=self.registry
        )
        
        # Scheduler Metrics
        self.scheduler_jobs_total = Counter(
            'crokbot_scheduler_jobs_total',
            'Total number of scheduler jobs',
            ['job_type', 'status', 'lead_type'],
            registry=self.registry
        )
        
        self.scheduler_jobs_active = Gauge(
            'crokbot_scheduler_jobs_active',
            'Number of currently active scheduler jobs',
            ['lead_type'],
            registry=self.registry
        )
        
        self.scheduler_jobs_duration_seconds = Histogram(
            'crokbot_scheduler_jobs_duration_seconds',
            'Scheduler job duration in seconds',
            ['job_type', 'lead_type'],
            buckets=[10.0, 30.0, 60.0, 300.0, 600.0, 1800.0],
            registry=self.registry
        )
        
        # ML Metrics
        self.ml_predictions_total = Counter(
            'crokbot_ml_predictions_total',
            'Total number of ML predictions',
            ['model_type', 'prediction_type', 'confidence_level'],
            registry=self.registry
        )
        
        self.ml_prediction_duration_seconds = Histogram(
            'crokbot_ml_prediction_duration_seconds',
            'ML prediction duration in seconds',
            ['model_type', 'prediction_type'],
            buckets=[0.01, 0.05, 0.1, 0.5, 1.0, 5.0],
            registry=self.registry
        )
        
        # System Metrics
        self.system_cpu_usage_percent = Gauge(
            'crokbot_system_cpu_usage_percent',
            'System CPU usage percentage',
            registry=self.registry
        )
        
        self.system_memory_usage_bytes = Gauge(
            'crokbot_system_memory_usage_bytes',
            'System memory usage in bytes',
            registry=self.registry
        )
        
        self.system_disk_usage_bytes = Gauge(
            'crokbot_system_disk_usage_bytes',
            'System disk usage in bytes',
            registry=self.registry
        )
        
        # Queue Metrics
        self.celery_tasks_total = Counter(
            'crokbot_celery_tasks_total',
            'Total number of Celery tasks',
            ['task_name', 'status', 'queue'],
            registry=self.registry
        )
        
        self.celery_tasks_active = Gauge(
            'crokbot_celery_tasks_active',
            'Number of currently active Celery tasks',
            ['queue'],
            registry=self.registry
        )
        
        self.celery_tasks_duration_seconds = Histogram(
            'crokbot_celery_tasks_duration_seconds',
            'Celery task duration in seconds',
            ['task_name', 'queue'],
            buckets=[1.0, 5.0, 10.0, 30.0, 60.0, 300.0],
            registry=self.registry
        )
        
        # Database Metrics
        self.database_connections_active = Gauge(
            'crokbot_database_connections_active',
            'Number of active database connections',
            registry=self.registry
        )
        
        self.database_queries_total = Counter(
            'crokbot_database_queries_total',
            'Total number of database queries',
            ['operation', 'table', 'status'],
            registry=self.registry
        )
        
        self.database_query_duration_seconds = Histogram(
            'crokbot_database_query_duration_seconds',
            'Database query duration in seconds',
            ['operation', 'table'],
            buckets=[0.001, 0.01, 0.1, 0.5, 1.0, 5.0],
            registry=self.registry
        )
        
        # Error Metrics
        self.errors_total = Counter(
            'crokbot_errors_total',
            'Total number of errors',
            ['error_type', 'component', 'severity'],
            registry=self.registry
        )
        
        # Business Intelligence Metrics
        self.data_freshness_hours = Gauge(
            'crokbot_data_freshness_hours',
            'Data freshness in hours',
            ['data_type', 'source'],
            registry=self.registry
        )
        
        self.data_quality_score = Gauge(
            'crokbot_data_quality_score',
            'Data quality score (0-1)',
            ['data_type', 'metric'],
            registry=self.registry
        )
        
        # Compliance Metrics
        self.compliance_events_total = Counter(
            'crokbot_compliance_events_total',
            'Total number of compliance events',
            ['event_type', 'regulation', 'status'],
            registry=self.registry
        )
        
        self.data_retention_days = Gauge(
            'crokbot_data_retention_days',
            'Data retention period in days',
            ['data_type'],
            registry=self.registry
        )
        
        # API Rate Limiting
        self.api_rate_limit_hits_total = Counter(
            'crokbot_api_rate_limit_hits_total',
            'Total number of API rate limit hits',
            ['endpoint', 'user_id'],
            registry=self.registry
        )
        
        self.api_rate_limit_remaining = Gauge(
            'crokbot_api_rate_limit_remaining',
            'Remaining API rate limit',
            ['endpoint', 'user_id'],
            registry=self.registry
        )
        
        # Cache Metrics
        self.cache_hits_total = Counter(
            'crokbot_cache_hits_total',
            'Total number of cache hits',
            ['cache_type', 'key_pattern'],
            registry=self.registry
        )
        
        self.cache_misses_total = Counter(
            'crokbot_cache_misses_total',
            'Total number of cache misses',
            ['cache_type', 'key_pattern'],
            registry=self.registry
        )
        
        self.cache_size_bytes = Gauge(
            'crokbot_cache_size_bytes',
            'Cache size in bytes',
            ['cache_type'],
            registry=self.registry
        )
        
        # Initialize system info
        self.system_info = Info(
            'crokbot_system',
            'CrokBot system information',
            registry=self.registry
        )
        self.system_info.info({
            'version': '0.1.0',
            'component': 'lead_enrichment_system',
            'environment': 'development'
        })
        
        self.logger.info("Prometheus metrics initialized")
    
    def record_http_request(self, method: str, endpoint: str, status_code: int, duration: float):
        """Record HTTP request metrics."""
        self.http_requests_total.labels(method=method, endpoint=endpoint, status_code=status_code).inc()
        self.http_request_duration_seconds.labels(method=method, endpoint=endpoint).observe(duration)
        
        self.logger.debug(
            "HTTP request metrics recorded",
            method=method,
            endpoint=endpoint,
            status_code=status_code,
            duration=duration
        )
    
    def record_lead_processed(self, status: str, source: str, lead_type: str):
        """Record lead processing metrics."""
        self.leads_processed_total.labels(status=status, source=source, lead_type=lead_type).inc()
        
        self.logger.debug(
            "Lead processed metrics recorded",
            status=status,
            source=source,
            lead_type=lead_type
        )
    
    def record_lead_enriched(self, enrichment_type: str, confidence_level: str):
        """Record lead enrichment metrics."""
        self.leads_enriched_total.labels(enrichment_type=enrichment_type, confidence_level=confidence_level).inc()
        
        self.logger.debug(
            "Lead enriched metrics recorded",
            enrichment_type=enrichment_type,
            confidence_level=confidence_level
        )
    
    def record_export_generated(self, export_type: str, format: str, status: str):
        """Record export generation metrics."""
        self.exports_generated_total.labels(export_type=export_type, format=format, status=status).inc()
        
        self.logger.debug(
            "Export generated metrics recorded",
            export_type=export_type,
            format=format,
            status=status
        )
    
    def record_email_validation(self, validation_type: str, result: str, confidence_level: str):
        """Record email validation metrics."""
        self.email_validations_total.labels(validation_type=validation_type, result=result, confidence_level=confidence_level).inc()
        
        self.logger.debug(
            "Email validation metrics recorded",
            validation_type=validation_type,
            result=result,
            confidence_level=confidence_level
        )
    
    def record_phone_validation(self, validation_type: str, result: str, confidence_level: str):
        """Record phone validation metrics."""
        self.phone_validations_total.labels(validation_type=validation_type, result=result, confidence_level=confidence_level).inc()
        
        self.logger.debug(
            "Phone validation metrics recorded",
            validation_type=validation_type,
            result=result,
            confidence_level=confidence_level
        )
    
    def record_scraping_request(self, source: str, status: str, scraper_type: str, duration: float):
        """Record scraping metrics."""
        self.scraping_requests_total.labels(source=source, status=status, scraper_type=scraper_type).inc()
        self.scraping_duration_seconds.labels(source=source, scraper_type=scraper_type).observe(duration)
        
        self.logger.debug(
            "Scraping metrics recorded",
            source=source,
            status=status,
            scraper_type=scraper_type,
            duration=duration
        )
    
    def record_scheduler_job(self, job_type: str, status: str, lead_type: str, duration: float = None):
        """Record scheduler job metrics."""
        self.scheduler_jobs_total.labels(job_type=job_type, status=status, lead_type=lead_type).inc()
        
        if duration is not None:
            self.scheduler_jobs_duration_seconds.labels(job_type=job_type, lead_type=lead_type).observe(duration)
        
        # Update active jobs count
        if status == "processing":
            self.scheduler_jobs_active.labels(lead_type=lead_type).inc()
        elif status in ["completed", "failed"]:
            self.scheduler_jobs_active.labels(lead_type=lead_type).dec()
        
        self.logger.debug(
            "Scheduler job metrics recorded",
            job_type=job_type,
            status=status,
            lead_type=lead_type,
            duration=duration
        )
    
    def record_ml_prediction(self, model_type: str, prediction_type: str, confidence_level: str, duration: float):
        """Record ML prediction metrics."""
        self.ml_predictions_total.labels(model_type=model_type, prediction_type=prediction_type, confidence_level=confidence_level).inc()
        self.ml_prediction_duration_seconds.labels(model_type=model_type, prediction_type=prediction_type).observe(duration)
        
        self.logger.debug(
            "ML prediction metrics recorded",
            model_type=model_type,
            prediction_type=prediction_type,
            confidence_level=confidence_level,
            duration=duration
        )
    
    def record_celery_task(self, task_name: str, status: str, queue: str, duration: float = None):
        """Record Celery task metrics."""
        self.celery_tasks_total.labels(task_name=task_name, status=status, queue=queue).inc()
        
        if duration is not None:
            self.celery_tasks_duration_seconds.labels(task_name=task_name, queue=queue).observe(duration)
        
        # Update active tasks count
        if status == "started":
            self.celery_tasks_active.labels(queue=queue).inc()
        elif status in ["success", "failure"]:
            self.celery_tasks_active.labels(queue=queue).dec()
        
        self.logger.debug(
            "Celery task metrics recorded",
            task_name=task_name,
            status=status,
            queue=queue,
            duration=duration
        )
    
    def record_database_query(self, operation: str, table: str, status: str, duration: float):
        """Record database query metrics."""
        self.database_queries_total.labels(operation=operation, table=table, status=status).inc()
        self.database_query_duration_seconds.labels(operation=operation, table=table).observe(duration)
        
        self.logger.debug(
            "Database query metrics recorded",
            operation=operation,
            table=table,
            status=status,
            duration=duration
        )
    
    def record_error(self, error_type: str, component: str, severity: str):
        """Record error metrics."""
        self.errors_total.labels(error_type=error_type, component=component, severity=severity).inc()
        
        self.logger.debug(
            "Error metrics recorded",
            error_type=error_type,
            component=component,
            severity=severity
        )
    
    def record_compliance_event(self, event_type: str, regulation: str, status: str):
        """Record compliance event metrics."""
        self.compliance_events_total.labels(event_type=event_type, regulation=regulation, status=status).inc()
        
        self.logger.debug(
            "Compliance event metrics recorded",
            event_type=event_type,
            regulation=regulation,
            status=status
        )
    
    def update_system_metrics(self):
        """Update system-level metrics."""
        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            self.system_cpu_usage_percent.set(cpu_percent)
            
            # Memory usage
            memory = psutil.virtual_memory()
            self.system_memory_usage_bytes.set(memory.used)
            
            # Disk usage
            disk = psutil.disk_usage('/')
            self.system_disk_usage_bytes.set(disk.used)
            
            self.logger.debug(
                "System metrics updated",
                cpu_percent=cpu_percent,
                memory_used_gb=memory.used / (1024**3),
                disk_used_gb=disk.used / (1024**3)
            )
            
        except Exception as e:
            self.logger.error(f"Failed to update system metrics: {e}")
    
    def update_data_freshness(self, data_type: str, source: str, hours_old: float):
        """Update data freshness metrics."""
        self.data_freshness_hours.labels(data_type=data_type, source=source).set(hours_old)
        
        self.logger.debug(
            "Data freshness metrics updated",
            data_type=data_type,
            source=source,
            hours_old=hours_old
        )
    
    def update_data_quality_score(self, data_type: str, metric: str, score: float):
        """Update data quality score metrics."""
        self.data_quality_score.labels(data_type=data_type, metric=metric).set(score)
        
        self.logger.debug(
            "Data quality score metrics updated",
            data_type=data_type,
            metric=metric,
            score=score
        )
    
    def update_cache_metrics(self, cache_type: str, hits: int, misses: int, size_bytes: int):
        """Update cache metrics."""
        self.cache_hits_total.labels(cache_type=cache_type, key_pattern="*").inc(hits)
        self.cache_misses_total.labels(cache_type=cache_type, key_pattern="*").inc(misses)
        self.cache_size_bytes.labels(cache_type=cache_type).set(size_bytes)
        
        self.logger.debug(
            "Cache metrics updated",
            cache_type=cache_type,
            hits=hits,
            misses=misses,
            size_bytes=size_bytes
        )
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """Get a summary of current metrics."""
        try:
            # Collect current metric values
            summary = {
                "http_requests": {
                    "total": self._get_counter_value(self.http_requests_total),
                    "duration_p95": self._get_histogram_quantile(self.http_request_duration_seconds, 0.95)
                },
                "leads_processed": {
                    "total": self._get_counter_value(self.leads_processed_total),
                    "by_status": self._get_counter_by_labels(self.leads_processed_total, "status")
                },
                "scheduler_jobs": {
                    "total": self._get_counter_value(self.scheduler_jobs_total),
                    "active": self._get_gauge_value(self.scheduler_jobs_active)
                },
                "system": {
                    "cpu_percent": self._get_gauge_value(self.system_cpu_usage_percent),
                    "memory_bytes": self._get_gauge_value(self.system_memory_usage_bytes),
                    "disk_bytes": self._get_gauge_value(self.system_disk_usage_bytes)
                },
                "errors": {
                    "total": self._get_counter_value(self.errors_total),
                    "by_type": self._get_counter_by_labels(self.errors_total, "error_type")
                }
            }
            
            return summary
            
        except Exception as e:
            self.logger.error(f"Failed to get metrics summary: {e}")
            return {}
    
    def _get_counter_value(self, counter) -> int:
        """Get the total value of a counter."""
        try:
            return int(counter._value.sum())
        except:
            return 0
    
    def _get_gauge_value(self, gauge) -> float:
        """Get the current value of a gauge."""
        try:
            return float(gauge._value.sum())
        except:
            return 0.0
    
    def _get_histogram_quantile(self, histogram, quantile: float) -> float:
        """Get a quantile value from a histogram."""
        try:
            # This is a simplified implementation
            # In production, you'd want to use proper quantile calculation
            return 0.0
        except:
            return 0.0
    
    def _get_counter_by_labels(self, counter, label_name: str) -> Dict[str, int]:
        """Get counter values grouped by a specific label."""
        try:
            # This is a simplified implementation
            # In production, you'd want to parse the actual metric samples
            return {}
        except:
            return {}
    
    def generate_metrics(self) -> str:
        """Generate Prometheus metrics output."""
        try:
            return generate_latest(self.registry)
        except Exception as e:
            self.logger.error(f"Failed to generate metrics: {e}")
            return ""


# Global metrics instance
metrics = CrokBotMetrics()


def get_metrics() -> CrokBotMetrics:
    """Get the global metrics instance."""
    return metrics


async def start_metrics_collection(interval_seconds: int = 60):
    """Start periodic metrics collection."""
    logger = get_logger("metrics_collection")
    logger.info(f"Starting metrics collection with {interval_seconds}s interval")
    
    while True:
        try:
            # Update system metrics
            metrics.update_system_metrics()
            
            # Log metrics summary
            summary = metrics.get_metrics_summary()
            logger.debug("Metrics collection completed", summary=summary)
            
            await asyncio.sleep(interval_seconds)
            
        except Exception as e:
            logger.error(f"Metrics collection failed: {e}")
            await asyncio.sleep(interval_seconds)
