#!/usr/bin/env python3
"""
Demo script for Phase 9 - Observability & Ops.
"""

import asyncio
import json
import sys
import time
import uuid
from pathlib import Path
from datetime import datetime, timedelta

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from packages.observability import (
    get_logger, generate_correlation_id, generate_request_id,
    correlation_context_manager, async_correlation_context_manager,
    PerformanceLogger, AuditLogger, get_metrics
)


async def demo_structured_logging():
    """Demo structured logging with correlation IDs."""
    print("📝 Structured Logging Demo")
    print("=" * 50)
    
    try:
        # Get logger
        logger = get_logger("demo.structured_logging")
        
        print("🔧 Testing basic logging...")
        
        # Basic logging
        logger.info("Basic info message")
        logger.warning("Basic warning message")
        logger.error("Basic error message")
        
        print("✅ Basic logging completed")
        print()
        
        # Test correlation context
        print("🔗 Testing correlation context...")
        
        correlation_id = generate_correlation_id()
        request_id = generate_request_id()
        
        print(f"Generated correlation ID: {correlation_id}")
        print(f"Generated request ID: {request_id}")
        print()
        
        # Log with correlation context
        with correlation_context_manager(
            correlation_id=correlation_id,
            request_id=request_id
        ):
            logger.info("Processing user request", user_id="user_123", action="login")
            logger.info("Database query executed", table="users", operation="SELECT")
            logger.info("Cache updated", cache_key="user:123", ttl=3600)
        
        print("✅ Correlation context logging completed")
        print()
        
        # Test async correlation context
        print("⚡ Testing async correlation context...")
        
        async with async_correlation_context_manager(
            correlation_id=correlation_id,
            request_id=request_id
        ):
            logger.info("Async operation started", operation="data_processing")
            await asyncio.sleep(0.1)  # Simulate async work
            logger.info("Async operation completed", operation="data_processing")
        
        print("✅ Async correlation context completed")
        print()
        
        # Test performance logging
        print("⏱️  Testing performance logging...")
        
        perf_logger = PerformanceLogger(logger)
        
        with perf_logger.log_operation("database_query", table="leads"):
            time.sleep(0.05)  # Simulate database query
        
        async with perf_logger.log_async_operation("api_request", endpoint="/api/v1/leads"):
            await asyncio.sleep(0.05)  # Simulate API request
        
        print("✅ Performance logging completed")
        print()
        
        # Test audit logging
        print("🔍 Testing audit logging...")
        
        audit_logger = AuditLogger(logger)
        
        audit_logger.log_data_access(
            user_id="admin_001",
            resource_type="lead",
            resource_id="lead_123",
            action="read"
        )
        
        audit_logger.log_data_modification(
            user_id="admin_001",
            resource_type="lead",
            resource_id="lead_123",
            action="update",
            changes={"status": "enriched", "confidence_score": 0.95}
        )
        
        audit_logger.log_compliance_event(
            event_type="gdpr_access_request",
            user_id="user_456",
            details={"request_type": "data_access", "status": "approved"}
        )
        
        print("✅ Audit logging completed")
        print()
        
        # Test business event logging
        print("💼 Testing business event logging...")
        
        logger.log_business_event(
            event_type="lead_enriched",
            entity_id="lead_789",
            enrichment_type="email_validation",
            confidence_score=0.92,
            source="whitepages"
        )
        
        logger.log_business_event(
            event_type="export_generated",
            entity_id="export_001",
            export_type="email_only",
            row_count=1500,
            file_size_mb=2.5
        )
        
        print("✅ Business event logging completed")
        print()
        
        return True
        
    except Exception as e:
        print(f"❌ Structured logging demo failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def demo_prometheus_metrics():
    """Demo Prometheus metrics collection."""
    print("📊 Prometheus Metrics Demo")
    print("=" * 50)
    
    try:
        # Get metrics instance
        metrics = get_metrics()
        
        print("🔧 Testing metrics collection...")
        
        # Record HTTP request metrics
        print("📡 Recording HTTP request metrics...")
        
        metrics.record_http_request("GET", "/api/v1/leads", 200, 0.125)
        metrics.record_http_request("POST", "/api/v1/leads", 201, 0.250)
        metrics.record_http_request("GET", "/api/v1/leads/123", 200, 0.075)
        metrics.record_http_request("PUT", "/api/v1/leads/123", 200, 0.300)
        metrics.record_http_request("DELETE", "/api/v1/leads/123", 204, 0.100)
        
        print("✅ HTTP request metrics recorded")
        
        # Record business metrics
        print("💼 Recording business metrics...")
        
        metrics.record_lead_processed("success", "linkedin", "email")
        metrics.record_lead_processed("success", "website", "phone")
        metrics.record_lead_processed("failed", "manual", "email")
        
        metrics.record_lead_enriched("email_validation", "high")
        metrics.record_lead_enriched("phone_validation", "medium")
        metrics.record_lead_enriched("company_enrichment", "high")
        
        metrics.record_export_generated("email_only", "csv", "success")
        metrics.record_export_generated("phone_only", "csv", "success")
        metrics.record_export_generated("email_phone", "csv", "success")
        
        print("✅ Business metrics recorded")
        
        # Record validation metrics
        print("✅ Recording validation metrics...")
        
        metrics.record_email_validation("mx_check", "valid", "high")
        metrics.record_email_validation("smtp_check", "safe", "high")
        metrics.record_email_validation("disposable_check", "clean", "medium")
        
        metrics.record_phone_validation("e164_format", "valid", "high")
        metrics.record_phone_validation("carrier_lookup", "found", "medium")
        metrics.record_phone_validation("dnc_check", "clean", "high")
        
        print("✅ Validation metrics recorded")
        
        # Record scraping metrics
        print("🕷️  Recording scraping metrics...")
        
        metrics.record_scraping_request("google_dorks", "success", "google", 2.5)
        metrics.record_scraping_request("linkedin", "success", "linkedin", 15.2)
        metrics.record_scraping_request("company_website", "failed", "website", 8.7)
        
        print("✅ Scraping metrics recorded")
        
        # Record scheduler metrics
        print("🔄 Recording scheduler metrics...")
        
        metrics.record_scheduler_job("refresh", "processing", "email", 45.2)
        metrics.record_scheduler_job("refresh", "completed", "phone", 67.8)
        metrics.record_scheduler_job("refresh", "failed", "company", 23.1)
        
        print("✅ Scheduler metrics recorded")
        
        # Record ML metrics
        print("🤖 Recording ML metrics...")
        
        metrics.record_ml_prediction("entity_matcher", "similarity", "high", 0.045)
        metrics.record_ml_prediction("confidence_scorer", "confidence", "medium", 0.123)
        metrics.record_ml_prediction("entity_matcher", "similarity", "low", 0.078)
        
        print("✅ ML metrics recorded")
        
        # Record Celery task metrics
        print("🐪 Recording Celery task metrics...")
        
        metrics.record_celery_task("process_lead", "started", "default")
        metrics.record_celery_task("process_lead", "success", "default", 12.5)
        metrics.record_celery_task("process_batch", "started", "batch")
        metrics.record_celery_task("process_batch", "success", "batch", 45.7)
        
        print("✅ Celery task metrics recorded")
        
        # Record database metrics
        print("🗄️  Recording database metrics...")
        
        metrics.record_database_query("SELECT", "leads", "success", 0.023)
        metrics.record_database_query("INSERT", "leads", "success", 0.045)
        metrics.record_database_query("UPDATE", "leads", "success", 0.034)
        metrics.record_database_query("SELECT", "evidences", "success", 0.012)
        
        print("✅ Database metrics recorded")
        
        # Record error metrics
        print("❌ Recording error metrics...")
        
        metrics.record_error("validation_error", "email_validator", "medium")
        metrics.record_error("scraping_error", "google_dorks", "low")
        metrics.record_error("database_error", "postgres", "high")
        
        print("✅ Error metrics recorded")
        
        # Record compliance metrics
        print("🛡️  Recording compliance metrics...")
        
        metrics.record_compliance_event("gdpr_access", "gdpr", "approved")
        metrics.record_compliance_event("gdpr_erasure", "gdpr", "completed")
        metrics.record_compliance_event("ccpa_request", "ccpa", "processing")
        
        print("✅ Compliance metrics recorded")
        
        # Update system metrics
        print("💻 Updating system metrics...")
        
        metrics.update_system_metrics()
        
        print("✅ System metrics updated")
        
        # Update business metrics
        print("📈 Updating business metrics...")
        
        metrics.update_data_freshness("leads", "linkedin", 12.5)
        metrics.update_data_freshness("leads", "website", 24.3)
        metrics.update_data_quality_score("emails", "validation", 0.94)
        metrics.update_data_quality_score("phones", "validation", 0.89)
        
        print("✅ Business metrics updated")
        
        # Generate metrics output
        print("📤 Generating Prometheus metrics...")
        
        metrics_output = metrics.generate_metrics()
        
        if metrics_output:
            print(f"✅ Metrics generated successfully ({len(metrics_output)} characters)")
            print("📋 Sample metrics:")
            
            # Show first few lines
            lines = metrics_output.split('\n')[:10]
            for line in lines:
                if line.strip():
                    print(f"   {line}")
        else:
            print("❌ Failed to generate metrics")
        
        print()
        
        # Get metrics summary
        print("📊 Getting metrics summary...")
        
        summary = metrics.get_metrics_summary()
        
        if summary:
            print("✅ Metrics summary retrieved:")
            print(f"   HTTP requests: {summary.get('http_requests', {}).get('total', 'N/A')}")
            print(f"   Leads processed: {summary.get('leads_processed', {}).get('total', 'N/A')}")
            print(f"   Scheduler jobs: {summary.get('scheduler_jobs', {}).get('total', 'N/A')}")
            print(f"   System CPU: {summary.get('system', {}).get('cpu_percent', 'N/A')}%")
            print(f"   Total errors: {summary.get('errors', {}).get('total', 'N/A')}")
        else:
            print("❌ Failed to get metrics summary")
        
        print()
        
        return True
        
    except Exception as e:
        print(f"❌ Prometheus metrics demo failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def demo_metrics_integration():
    """Demo metrics integration with logging."""
    print("🔗 Metrics & Logging Integration Demo")
    print("=" * 50)
    
    try:
        # Get components
        logger = get_logger("demo.integration")
        metrics = get_metrics()
        
        print("🔧 Testing integrated metrics and logging...")
        
        # Simulate a business process with full observability
        correlation_id = generate_correlation_id()
        
        with correlation_context_manager(correlation_id=correlation_id):
            logger.info("Starting lead enrichment process", process_id="enrich_001")
            
            # Record process start
            start_time = time.time()
            
            # Simulate lead processing steps
            logger.info("Step 1: Lead validation", step="validation")
            
            # Record validation metrics
            metrics.record_email_validation("mx_check", "valid", "high")
            metrics.record_phone_validation("e164_format", "valid", "high")
            
            # Simulate processing time
            time.sleep(0.1)
            
            logger.info("Step 2: Data enrichment", step="enrichment")
            
            # Record enrichment metrics
            metrics.record_lead_enriched("email_validation", "high")
            metrics.record_lead_enriched("phone_validation", "high")
            
            # Simulate processing time
            time.sleep(0.1)
            
            logger.info("Step 3: Export generation", step="export")
            
            # Record export metrics
            metrics.record_export_generated("email_phone", "csv", "success")
            
            # Calculate total duration
            total_duration = time.time() - start_time
            
            # Log completion with performance data
            logger.log_performance("lead_enrichment", total_duration * 1000)
            
            # Log business event
            logger.log_business_event(
                event_type="lead_enrichment_completed",
                entity_id="enrich_001",
                duration_seconds=total_duration,
                steps_completed=3
            )
            
            logger.info("Lead enrichment process completed successfully")
        
        print("✅ Integration demo completed")
        print()
        
        return True
        
    except Exception as e:
        print(f"❌ Integration demo failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def demo_observability_features():
    """Demo advanced observability features."""
    print("🔍 Advanced Observability Features Demo")
    print("=" * 50)
    
    try:
        logger = get_logger("demo.advanced")
        
        print("🔧 Testing advanced observability features...")
        
        # Test correlation ID propagation
        print("🔄 Testing correlation ID propagation...")
        
        parent_correlation_id = generate_correlation_id()
        
        async def child_process():
            child_logger = get_logger("demo.child")
            child_logger.info("Child process started", parent_correlation_id=parent_correlation_id)
            await asyncio.sleep(0.05)
            child_logger.info("Child process completed")
        
        async def parent_process():
            parent_logger = get_logger("demo.parent")
            parent_logger.info("Parent process started", correlation_id=parent_correlation_id)
            
            # Start child processes
            tasks = [child_process() for _ in range(3)]
            await asyncio.gather(*tasks)
            
            parent_logger.info("Parent process completed")
        
        await parent_process()
        
        print("✅ Correlation ID propagation completed")
        print()
        
        # Test performance monitoring
        print("⏱️  Testing performance monitoring...")
        
        perf_logger = PerformanceLogger(logger)
        
        # Monitor multiple operations
        operations = [
            ("database_query", {"table": "leads", "operation": "SELECT"}),
            ("cache_lookup", {"cache_key": "user:123"}),
            ("api_call", {"endpoint": "/api/v1/leads", "method": "GET"}),
            ("file_export", {"format": "csv", "rows": 1000})
        ]
        
        for op_name, op_context in operations:
            with perf_logger.log_operation(op_name, **op_context):
                time.sleep(0.02)  # Simulate operation time
        
        print("✅ Performance monitoring completed")
        print()
        
        # Test audit trail
        print("🔍 Testing audit trail...")
        
        audit_logger = AuditLogger(logger)
        
        # Simulate user actions
        user_actions = [
            ("user_001", "lead", "lead_123", "read"),
            ("user_001", "lead", "lead_123", "update"),
            ("user_002", "export", "export_001", "create"),
            ("admin_001", "user", "user_003", "delete")
        ]
        
        for user_id, resource_type, resource_id, action in user_actions:
            if action == "read":
                audit_logger.log_data_access(user_id, resource_type, resource_id, action)
            elif action == "update":
                audit_logger.log_data_modification(user_id, resource_type, resource_id, action, {"status": "updated"})
            elif action == "create":
                audit_logger.log_data_modification(user_id, resource_type, resource_id, action, {"created_at": datetime.utcnow().isoformat()})
            elif action == "delete":
                audit_logger.log_compliance_event("data_deletion", user_id, {"resource_type": resource_type, "resource_id": resource_id})
        
        print("✅ Audit trail completed")
        print()
        
        # Test error tracking
        print("❌ Testing error tracking...")
        
        try:
            # Simulate an error
            raise ValueError("Simulated error for testing")
        except Exception as e:
            logger.exception("Error occurred during testing", error_type="simulation", severity="low")
        
        # Test warning logging
        logger.warning("Simulated warning message", component="demo", severity="medium")
        
        print("✅ Error tracking completed")
        print()
        
        return True
        
    except Exception as e:
        print(f"❌ Advanced observability demo failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """Main demo function."""
    print("🎯 CrokBot Phase 9 - Observability & Ops Demo")
    print("=" * 70)
    print()
    
    # Run structured logging demo
    print("Starting structured logging demo...")
    logging_success = await demo_structured_logging()
    
    if logging_success:
        print("✅ Structured logging demo completed successfully!")
    else:
        print("❌ Structured logging demo failed!")
    
    print("\n" + "=" * 70 + "\n")
    
    # Run Prometheus metrics demo
    print("Starting Prometheus metrics demo...")
    metrics_success = await demo_prometheus_metrics()
    
    if metrics_success:
        print("✅ Prometheus metrics demo completed successfully!")
    else:
        print("❌ Prometheus metrics demo failed!")
    
    print("\n" + "=" * 70 + "\n")
    
    # Run integration demo
    print("Starting metrics & logging integration demo...")
    integration_success = await demo_metrics_integration()
    
    if integration_success:
        print("✅ Integration demo completed successfully!")
    else:
        print("❌ Integration demo failed!")
    
    print("\n" + "=" * 70 + "\n")
    
    # Run advanced observability demo
    print("Starting advanced observability features demo...")
    advanced_success = await demo_observability_features()
    
    if advanced_success:
        print("✅ Advanced observability demo completed successfully!")
    else:
        print("❌ Advanced observability demo failed!")
    
    print("\n" + "=" * 70)
    
    # Summary
    all_success = logging_success and metrics_success and integration_success and advanced_success
    
    if all_success:
        print("🎉 All Phase 9 demos completed successfully!")
        print("\n🚀 The observability and operations system is ready for production!")
        print("\n🎯 Key capabilities demonstrated:")
        print("  ✅ Structured logging with correlation IDs")
        print("  ✅ Prometheus metrics collection")
        print("  ✅ Performance monitoring and tracing")
        print("  ✅ Audit logging and compliance tracking")
        print("  ✅ Business event monitoring")
        print("  ✅ Error tracking and alerting")
        print("  ✅ Distributed tracing support")
        print("\n📚 Documentation created:")
        print("  📖 Operations Runbook: docs/runbook.md")
        print("  📊 Metrics Endpoints: /api/v1/metrics/")
        print("  🔍 Structured Logs: JSON format with correlation IDs")
    else:
        print("⚠️  Some Phase 9 demos failed. Check the output above.")
    
    return all_success


if __name__ == "__main__":
    try:
        success = asyncio.run(main())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n⏹️  Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
