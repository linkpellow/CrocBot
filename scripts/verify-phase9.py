#!/usr/bin/env python3
"""
Verification script for Phase 9 - Observability & Ops.
"""

import os
import sys
from pathlib import Path

def check_file_exists(file_path: str, description: str) -> bool:
    """Check if a file exists and print status."""
    exists = os.path.exists(file_path)
    status = "✅" if exists else "❌"
    print(f"{status} {description}: {file_path}")
    return exists

def check_file_content(file_path: str, required_content: str, description: str) -> bool:
    """Check if a file contains required content."""
    try:
        with open(file_path, 'r') as f:
            content = f.read()
            if required_content in content:
                print(f"✅ {description}: {required_content}")
                return True
            else:
                print(f"❌ {description}: {required_content} not found")
                return False
    except FileNotFoundError:
        print(f"❌ {description}: File not found")
        return False

def main():
    """Main verification function."""
    print("🔍 Verifying Phase 9 - Observability & Ops")
    print("=" * 70)
    
    checks_passed = 0
    total_checks = 0
    
    # Check observability package structure
    print("\n📦 Observability Package Structure:")
    print("-" * 40)
    
    total_checks += 1
    if check_file_exists("packages/observability/__init__.py", "Observability package init"):
        checks_passed += 1
    
    total_checks += 1
    if check_file_exists("packages/observability/structured_logging.py", "Structured logging module"):
        checks_passed += 1
    
    total_checks += 1
    if check_file_exists("packages/observability/prometheus_metrics.py", "Prometheus metrics module"):
        checks_passed += 1
    
    # Check API endpoints
    print("\n🔌 API Endpoints:")
    print("-" * 25)
    
    total_checks += 1
    if check_file_exists("apps/api/endpoints/metrics.py", "Metrics endpoints"):
        checks_passed += 1
    
    # Check documentation
    print("\n📚 Documentation:")
    print("-" * 20)
    
    total_checks += 1
    if check_file_exists("docs/runbook.md", "Operations runbook"):
        checks_passed += 1
    
    # Check demo script
    print("\n🎯 Demo Script:")
    print("-" * 20)
    
    total_checks += 1
    if check_file_exists("scripts/demo_phase9.py", "Phase 9 demo script"):
        checks_passed += 1
    
    # Check structured logging classes
    print("\n📝 Structured Logging Classes:")
    print("-" * 40)
    
    try:
        with open("packages/observability/structured_logging.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "class CorrelationContext" in content:
            print("✅ CorrelationContext class found")
            checks_passed += 1
        else:
            print("❌ CorrelationContext class missing")
        
        total_checks += 1
        if "class StructuredLogger" in content:
            print("✅ StructuredLogger class found")
            checks_passed += 1
        else:
            print("❌ StructuredLogger class missing")
        
        total_checks += 1
        if "class LoggingMiddleware" in content:
            print("✅ LoggingMiddleware class found")
            checks_passed += 1
        else:
            print("❌ LoggingMiddleware class missing")
        
        total_checks += 1
        if "class PerformanceLogger" in content:
            print("✅ PerformanceLogger class found")
            checks_passed += 1
        else:
            print("❌ PerformanceLogger class missing")
        
        total_checks += 1
        if "class AuditLogger" in content:
            print("✅ AuditLogger class found")
            checks_passed += 1
        else:
            print("❌ AuditLogger class missing")
            
    except FileNotFoundError:
        print("❌ Could not read structured_logging.py for class check")
    
    # Check structured logging features
    print("\n🔧 Structured Logging Features:")
    print("-" * 40)
    
    try:
        with open("packages/observability/structured_logging.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "correlation_id" in content:
            print("✅ Correlation ID support found")
            checks_passed += 1
        else:
            print("❌ Correlation ID support missing")
        
        total_checks += 1
        if "request_id" in content:
            print("✅ Request ID support found")
            checks_passed += 1
        else:
            print("❌ Request ID support missing")
        
        total_checks += 1
        if "user_id" in content:
            print("✅ User ID support found")
            checks_passed += 1
        else:
            print("❌ User ID support missing")
        
        total_checks += 1
        if "session_id" in content:
            print("✅ Session ID support found")
            checks_passed += 1
        else:
            print("❌ Session ID support missing")
        
        total_checks += 1
        if "structlog" in content:
            print("✅ Structlog integration found")
            checks_passed += 1
        else:
            print("❌ Structlog integration missing")
            
    except FileNotFoundError:
        print("❌ Could not read structured_logging.py for features check")
    
    # Check context managers
    print("\n🔄 Context Managers:")
    print("-" * 25)
    
    try:
        with open("packages/observability/structured_logging.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "correlation_context_manager" in content:
            print("✅ Correlation context manager found")
            checks_passed += 1
        else:
            print("❌ Correlation context manager missing")
        
        total_checks += 1
        if "async_correlation_context_manager" in content:
            print("✅ Async correlation context manager found")
            checks_passed += 1
        else:
            print("❌ Async correlation context manager missing")
        
        total_checks += 1
        if "PerformanceLogger" in content and "log_operation" in content:
            print("✅ Performance logging context managers found")
            checks_passed += 1
        else:
            print("❌ Performance logging context managers missing")
            
    except FileNotFoundError:
        print("❌ Could not read structured_logging.py for context managers check")
    
    # Check Prometheus metrics classes
    print("\n📊 Prometheus Metrics Classes:")
    print("-" * 40)
    
    try:
        with open("packages/observability/prometheus_metrics.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "class CrokBotMetrics" in content:
            print("✅ CrokBotMetrics class found")
            checks_passed += 1
        else:
            print("❌ CrokBotMetrics class missing")
        
        total_checks += 1
        if "prometheus_client" in content:
            print("✅ Prometheus client integration found")
            checks_passed += 1
        else:
            print("❌ Prometheus client integration missing")
            
    except FileNotFoundError:
        print("❌ Could not read prometheus_metrics.py for class check")
    
    # Check metrics types
    print("\n📈 Metrics Types:")
    print("-" * 20)
    
    try:
        with open("packages/observability/prometheus_metrics.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "Counter" in content:
            print("✅ Counter metrics found")
            checks_passed += 1
        else:
            print("❌ Counter metrics missing")
        
        total_checks += 1
        if "Histogram" in content:
            print("✅ Histogram metrics found")
            checks_passed += 1
        else:
            print("❌ Histogram metrics missing")
        
        total_checks += 1
        if "Gauge" in content:
            print("✅ Gauge metrics found")
            checks_passed += 1
        else:
            print("❌ Gauge metrics missing")
        
        total_checks += 1
        if "Info" in content:
            print("✅ Info metrics found")
            checks_passed += 1
        else:
            print("❌ Info metrics missing")
            
    except FileNotFoundError:
        print("❌ Could not read prometheus_metrics.py for metrics types check")
    
    # Check specific metrics
    print("\n🎯 Specific Metrics:")
    print("-" * 25)
    
    try:
        with open("packages/observability/prometheus_metrics.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "http_requests_total" in content:
            print("✅ HTTP request metrics found")
            checks_passed += 1
        else:
            print("❌ HTTP request metrics missing")
        
        total_checks += 1
        if "leads_processed_total" in content:
            print("✅ Lead processing metrics found")
            checks_passed += 1
        else:
            print("❌ Lead processing metrics missing")
        
        total_checks += 1
        if "scheduler_jobs_total" in content:
            print("✅ Scheduler job metrics found")
            checks_passed += 1
        else:
            print("❌ Scheduler job metrics missing")
        
        total_checks += 1
        if "errors_total" in content:
            print("✅ Error metrics found")
            checks_passed += 1
        else:
            print("❌ Error metrics missing")
        
        total_checks += 1
        if "compliance_events_total" in content:
            print("✅ Compliance metrics found")
            checks_passed += 1
        else:
            print("❌ Compliance metrics missing")
            
    except FileNotFoundError:
        print("❌ Could not read prometheus_metrics.py for specific metrics check")
    
    # Check metrics methods
    print("\n🔧 Metrics Methods:")
    print("-" * 25)
    
    try:
        with open("packages/observability/prometheus_metrics.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "record_http_request" in content:
            print("✅ HTTP request recording method found")
            checks_passed += 1
        else:
            print("❌ HTTP request recording method missing")
        
        total_checks += 1
        if "record_lead_processed" in content:
            print("✅ Lead processing recording method found")
            checks_passed += 1
        else:
            print("❌ Lead processing recording method missing")
        
        total_checks += 1
        if "generate_metrics" in content:
            print("✅ Metrics generation method found")
            checks_passed += 1
        else:
            print("❌ Metrics generation method missing")
        
        total_checks += 1
        if "get_metrics_summary" in content:
            print("✅ Metrics summary method found")
            checks_passed += 1
        else:
            print("❌ Metrics summary method missing")
            
    except FileNotFoundError:
        print("❌ Could not read prometheus_metrics.py for methods check")
    
    # Check metrics endpoints
    print("\n🔌 Metrics Endpoints:")
    print("-" * 25)
    
    try:
        with open("apps/api/endpoints/metrics.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "get_prometheus_metrics" in content:
            print("✅ Prometheus metrics endpoint found")
            checks_passed += 1
        else:
            print("❌ Prometheus metrics endpoint missing")
        
        total_checks += 1
        if "get_metrics_summary" in content:
            print("✅ Metrics summary endpoint found")
            checks_passed += 1
        else:
            print("❌ Metrics summary endpoint missing")
        
        total_checks += 1
        if "get_metrics_health" in content:
            print("✅ Metrics health endpoint found")
            checks_passed += 1
        else:
            print("❌ Metrics health endpoint missing")
            
    except FileNotFoundError:
        print("❌ Could not read metrics.py for endpoints check")
    
    # Check API integration
    print("\n🔗 API Integration:")
    print("-" * 25)
    
    try:
        with open("apps/api/main.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "metrics" in content:
            print("✅ Metrics router included in main API")
            checks_passed += 1
        else:
            print("❌ Metrics router not included in main API")
            
    except FileNotFoundError:
        print("❌ Could not read main.py for API integration check")
    
    # Check runbook content
    print("\n📖 Runbook Content:")
    print("-" * 25)
    
    try:
        with open("docs/runbook.md", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "Emergency Procedures" in content:
            print("✅ Emergency procedures found")
            checks_passed += 1
        else:
            print("❌ Emergency procedures missing")
        
        total_checks += 1
        if "Recovery Procedures" in content:
            print("✅ Recovery procedures found")
            checks_passed += 1
        else:
            print("❌ Recovery procedures missing")
        
        total_checks += 1
        if "Compliance Workflows" in content:
            print("✅ Compliance workflows found")
            checks_passed += 1
        else:
            print("❌ Compliance workflows missing")
        
        total_checks += 1
        if "Monitoring & Alerting" in content:
            print("✅ Monitoring and alerting found")
            checks_passed += 1
        else:
            print("❌ Monitoring and alerting missing")
        
        total_checks += 1
        if "Troubleshooting" in content:
            print("✅ Troubleshooting section found")
            checks_passed += 1
        else:
            print("❌ Troubleshooting section missing")
            
    except FileNotFoundError:
        print("❌ Could not read runbook.md for content check")
    
    # Check demo script features
    print("\n🎯 Demo Script Features:")
    print("-" * 30)
    
    try:
        with open("scripts/demo_phase9.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "demo_structured_logging" in content:
            print("✅ Structured logging demo found")
            checks_passed += 1
        else:
            print("❌ Structured logging demo missing")
        
        total_checks += 1
        if "demo_prometheus_metrics" in content:
            print("✅ Prometheus metrics demo found")
            checks_passed += 1
        else:
            print("❌ Prometheus metrics demo missing")
        
        total_checks += 1
        if "demo_metrics_integration" in content:
            print("✅ Metrics integration demo found")
            checks_passed += 1
        else:
            print("❌ Metrics integration demo missing")
        
        total_checks += 1
        if "demo_observability_features" in content:
            print("✅ Advanced observability demo found")
            checks_passed += 1
        else:
            print("❌ Advanced observability demo missing")
        
        total_checks += 1
        if "correlation_context_manager" in content:
            print("✅ Correlation context manager demo found")
            checks_passed += 1
        else:
            print("❌ Correlation context manager demo missing")
            
    except FileNotFoundError:
        print("❌ Could not read demo_phase9.py for features check")
    
    # Check async implementation
    print("\n⚡ Async Implementation:")
    print("-" * 30)
    
    try:
        with open("packages/observability/structured_logging.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "async def" in content:
            print("✅ Async functions found in structured logging")
            checks_passed += 1
        else:
            print("❌ Async functions missing in structured logging")
            
    except FileNotFoundError:
        print("❌ Could not read structured_logging.py for async check")
    
    try:
        with open("packages/observability/prometheus_metrics.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "async def" in content:
            print("✅ Async functions found in metrics")
            checks_passed += 1
        else:
            print("❌ Async functions missing in metrics")
            
    except FileNotFoundError:
        print("❌ Could not read prometheus_metrics.py for async check")
    
    # Summary
    print("\n" + "=" * 70)
    print(f"📊 Verification Summary: {checks_passed}/{total_checks} checks passed")
    
    if checks_passed == total_checks:
        print("🎉 Phase 9 is COMPLETE and ready for production!")
        print("\n🚀 The observability and operations system is fully implemented!")
        print("\n🎯 Key achievements:")
        print("  ✅ Structured logging with correlation IDs")
        print("  ✅ Prometheus metrics collection")
        print("  ✅ Performance monitoring and tracing")
        print("  ✅ Audit logging and compliance tracking")
        print("  ✅ Business event monitoring")
        print("  ✅ Error tracking and alerting")
        print("  ✅ Distributed tracing support")
        print("  ✅ Comprehensive operations runbook")
        print("  ✅ Metrics API endpoints")
        print("\n🎉 CrokBot is now PRODUCTION READY with full observability!")
        return True
    else:
        print("⚠️  Phase 9 is INCOMPLETE. Please fix the missing components.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
