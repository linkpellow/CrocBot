#!/usr/bin/env python3
"""
Verification script for Phase 8 - Freshness & Scheduling.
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
    print("🔍 Verifying Phase 8 - Freshness & Scheduling")
    print("=" * 70)
    
    checks_passed = 0
    total_checks = 0
    
    # Check scheduler package structure
    print("\n📦 Scheduler Package Structure:")
    print("-" * 40)
    
    total_checks += 1
    if check_file_exists("packages/scheduler/__init__.py", "Scheduler package init"):
        checks_passed += 1
    
    total_checks += 1
    if check_file_exists("packages/scheduler/freshness_scheduler.py", "Freshness scheduler module"):
        checks_passed += 1
    
    # Check freshness schemas
    print("\n📋 Freshness Schemas:")
    print("-" * 25)
    
    total_checks += 1
    if check_file_exists("packages/schemas/freshness.py", "Freshness schemas"):
        checks_passed += 1
    
    # Check freshness endpoints
    print("\n🔌 Freshness Endpoints:")
    print("-" * 30)
    
    total_checks += 1
    if check_file_exists("apps/api/endpoints/freshness.py", "Freshness endpoints"):
        checks_passed += 1
    
    # Check demo script
    print("\n🎯 Demo Script:")
    print("-" * 20)
    
    total_checks += 1
    if check_file_exists("scripts/demo_phase8.py", "Phase 8 demo script"):
        checks_passed += 1
    
    # Check freshness scheduler classes
    print("\n🔄 Freshness Scheduler Classes:")
    print("-" * 40)
    
    try:
        with open("packages/scheduler/freshness_scheduler.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "class FreshnessScheduler" in content:
            print("✅ FreshnessScheduler class found")
            checks_passed += 1
        else:
            print("❌ FreshnessScheduler class missing")
        
        total_checks += 1
        if "class FreshnessRule" in content:
            print("✅ FreshnessRule class found")
            checks_passed += 1
        else:
            print("❌ FreshnessRule class missing")
        
        total_checks += 1
        if "class RefreshJob" in content:
            print("✅ RefreshJob class found")
            checks_passed += 1
        else:
            print("❌ RefreshJob class missing")
        
        total_checks += 1
        if "class StaleLead" in content:
            print("✅ StaleLead class found")
            checks_passed += 1
        else:
            print("❌ StaleLead class missing")
            
    except FileNotFoundError:
        print("❌ Could not read freshness_scheduler.py for class check")
    
    # Check scheduler features
    print("\n🔧 Scheduler Features:")
    print("-" * 25)
    
    try:
        with open("packages/scheduler/freshness_scheduler.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "start_scheduler" in content:
            print("✅ Start scheduler method found")
            checks_passed += 1
        else:
            print("❌ Start scheduler method missing")
        
        total_checks += 1
        if "stop_scheduler" in content:
            print("✅ Stop scheduler method found")
            checks_passed += 1
        else:
            print("❌ Stop scheduler method missing")
        
        total_checks += 1
        if "trigger_manual_refresh" in content:
            print("✅ Manual refresh trigger method found")
            checks_passed += 1
        else:
            print("❌ Manual refresh trigger method missing")
        
        total_checks += 1
        if "add_stale_lead" in content:
            print("✅ Add stale lead method found")
            checks_passed += 1
        else:
            print("❌ Add stale lead method missing")
        
        total_checks += 1
        if "get_scheduler_status" in content:
            print("✅ Get scheduler status method found")
            checks_passed += 1
        else:
            print("❌ Get scheduler status method missing")
            
    except FileNotFoundError:
        print("❌ Could not read freshness_scheduler.py for features check")
    
    # Check scheduler loop and processing
    print("\n⚙️  Scheduler Processing:")
    print("-" * 30)
    
    try:
        with open("packages/scheduler/freshness_scheduler.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "_scheduler_loop" in content:
            print("✅ Scheduler loop method found")
            checks_passed += 1
        else:
            print("❌ Scheduler loop method missing")
        
        total_checks += 1
        if "_find_stale_leads" in content:
            print("✅ Find stale leads method found")
            checks_passed += 1
        else:
            print("❌ Find stale leads method missing")
        
        total_checks += 1
        if "_create_refresh_jobs" in content:
            print("✅ Create refresh jobs method found")
            checks_passed += 1
        else:
            print("❌ Create refresh jobs method missing")
        
        total_checks += 1
        if "_process_pending_jobs" in content:
            print("✅ Process pending jobs method found")
            checks_passed += 1
        else:
            print("❌ Process pending jobs method missing")
        
        total_checks += 1
        if "_refresh_leads" in content:
            print("✅ Refresh leads method found")
            checks_passed += 1
        else:
            print("❌ Refresh leads method missing")
            
    except FileNotFoundError:
        print("❌ Could not read freshness_scheduler.py for processing check")
    
    # Check database functionality
    print("\n🗄️  Database Functionality:")
    print("-" * 30)
    
    try:
        with open("packages/scheduler/freshness_scheduler.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "_init_database" in content:
            print("✅ Database initialization method found")
            checks_passed += 1
        else:
            print("❌ Database initialization method missing")
        
        total_checks += 1
        if "sqlite3" in content:
            print("✅ SQLite3 integration found")
            checks_passed += 1
        else:
            print("❌ SQLite3 integration missing")
        
        total_checks += 1
        if "freshness_rules" in content and "refresh_jobs" in content and "stale_leads" in content:
            print("✅ Database tables defined")
            checks_passed += 1
        else:
            print("❌ Database tables missing")
            
    except FileNotFoundError:
        print("❌ Could not read freshness_scheduler.py for database check")
    
    # Check freshness rules
    print("\n📋 Freshness Rules:")
    print("-" * 25)
    
    try:
        with open("packages/scheduler/freshness_scheduler.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "max_age_days" in content:
            print("✅ Max age days configuration found")
            checks_passed += 1
        else:
            print("❌ Max age days configuration missing")
        
        total_checks += 1
        if "refresh_priority" in content:
            print("✅ Refresh priority configuration found")
            checks_passed += 1
        else:
            print("❌ Refresh priority configuration missing")
        
        total_checks += 1
        if "batch_size" in content:
            print("✅ Batch size configuration found")
            checks_passed += 1
        else:
            print("❌ Batch size configuration missing")
        
        total_checks += 1
        if "max_concurrent" in content:
            print("✅ Max concurrent configuration found")
            checks_passed += 1
        else:
            print("❌ Max concurrent configuration missing")
            
    except FileNotFoundError:
        print("❌ Could not read freshness_scheduler.py for rules check")
    
    # Check API endpoints
    print("\n🔌 API Endpoints:")
    print("-" * 25)
    
    try:
        with open("apps/api/endpoints/freshness.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "get_freshness_status" in content:
            print("✅ Get freshness status endpoint found")
            checks_passed += 1
        else:
            print("❌ Get freshness status endpoint missing")
        
        total_checks += 1
        if "trigger_refresh" in content:
            print("✅ Trigger refresh endpoint found")
            checks_passed += 1
        else:
            print("❌ Trigger refresh endpoint missing")
        
        total_checks += 1
        if "list_refresh_jobs" in content:
            print("✅ List refresh jobs endpoint found")
            checks_passed += 1
        else:
            print("❌ List refresh jobs endpoint missing")
        
        total_checks += 1
        if "get_refresh_job_status" in content:
            print("✅ Get refresh job status endpoint found")
            checks_passed += 1
        else:
            print("❌ Get refresh job status endpoint missing")
        
        total_checks += 1
        if "add_stale_lead" in content:
            print("✅ Add stale lead endpoint found")
            checks_passed += 1
        else:
            print("❌ Add stale lead endpoint missing")
            
    except FileNotFoundError:
        print("❌ Could not read freshness.py for endpoints check")
    
    # Check API integration
    print("\n🔗 API Integration:")
    print("-" * 25)
    
    try:
        with open("apps/api/main.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "freshness" in content:
            print("✅ Freshness router included in main API")
            checks_passed += 1
        else:
            print("❌ Freshness router not included in main API")
            
    except FileNotFoundError:
        print("❌ Could not read main.py for API integration check")
    
    # Check schemas
    print("\n📋 Pydantic Schemas:")
    print("-" * 25)
    
    try:
        with open("packages/schemas/freshness.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "class FreshnessRuleSchema" in content:
            print("✅ FreshnessRuleSchema found")
            checks_passed += 1
        else:
            print("❌ FreshnessRuleSchema missing")
        
        total_checks += 1
        if "class RefreshJobSchema" in content:
            print("✅ RefreshJobSchema found")
            checks_passed += 1
        else:
            print("❌ RefreshJobSchema missing")
        
        total_checks += 1
        if "class RefreshTriggerRequest" in content:
            print("✅ RefreshTriggerRequest found")
            checks_passed += 1
        else:
            print("❌ RefreshTriggerRequest missing")
        
        total_checks += 1
        if "class SchedulerStatusResponse" in content:
            print("✅ SchedulerStatusResponse found")
            checks_passed += 1
        else:
            print("❌ SchedulerStatusResponse missing")
            
    except FileNotFoundError:
        print("❌ Could not read freshness.py for schemas check")
    
    # Check async implementation
    print("\n⚡ Async Implementation:")
    print("-" * 30)
    
    try:
        with open("packages/scheduler/freshness_scheduler.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "async def" in content:
            print("✅ Async functions found in scheduler")
            checks_passed += 1
        else:
            print("❌ Async functions missing in scheduler")
            
    except FileNotFoundError:
        print("❌ Could not read freshness_scheduler.py for async check")
    
    # Check demo script features
    print("\n🎯 Demo Script Features:")
    print("-" * 30)
    
    try:
        with open("scripts/demo_phase8.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "demo_freshness_scheduler" in content:
            print("✅ Freshness scheduler demo found")
            checks_passed += 1
        else:
            print("❌ Freshness scheduler demo missing")
        
        total_checks += 1
        if "demo_freshness_integration" in content:
            print("✅ Freshness integration demo found")
            checks_passed += 1
        else:
            print("❌ Freshness integration demo missing")
        
        total_checks += 1
        if "demo_freshness_rules" in content:
            print("✅ Freshness rules demo found")
            checks_passed += 1
        else:
            print("❌ Freshness rules demo missing")
        
        total_checks += 1
        if "start_scheduler" in content:
            print("✅ Scheduler start demo found")
            checks_passed += 1
        else:
            print("❌ Scheduler start demo missing")
        
        total_checks += 1
        if "trigger_manual_refresh" in content:
            print("✅ Manual refresh trigger demo found")
            checks_passed += 1
        else:
            print("❌ Manual refresh trigger demo missing")
            
    except FileNotFoundError:
        print("❌ Could not read demo_phase8.py for features check")
    
    # Summary
    print("\n" + "=" * 70)
    print(f"📊 Verification Summary: {checks_passed}/{total_checks} checks passed")
    
    if checks_passed == total_checks:
        print("🎉 Phase 8 is COMPLETE and ready for Phase 9!")
        print("\n🎯 Next steps (Phase 9):")
        print("1. Observability & Ops implementation")
        print("2. Structured logging with correlation IDs")
        print("3. Prometheus metrics endpoint")
        print("4. Runbook with recovery procedures")
        return True
    else:
        print("⚠️  Phase 8 is INCOMPLETE. Please fix the missing components.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
