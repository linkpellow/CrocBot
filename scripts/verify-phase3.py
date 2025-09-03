#!/usr/bin/env python3
"""
Verification script for Phase 3 - Orchestration & API.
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

def check_directory_exists(dir_path: str, description: str) -> bool:
    """Check if a directory exists and print status."""
    exists = os.path.exists(dir_path)
    status = "✅" if exists else "❌"
    print(f"{status} {description}: {dir_path}")
    return exists

def main():
    """Main verification function."""
    print("🔍 Verifying Phase 3 - Orchestration & API")
    print("=" * 50)
    
    checks_passed = 0
    total_checks = 0
    
    # Check FastAPI application structure
    print("\n📱 FastAPI Application Structure:")
    print("-" * 30)
    
    total_checks += 1
    if check_file_exists("apps/api/main.py", "Main FastAPI application"):
        checks_passed += 1
    
    total_checks += 1
    if check_file_exists("apps/api/__init__.py", "API package init"):
        checks_passed += 1
    
    total_checks += 1
    if check_directory_exists("apps/api/endpoints", "Endpoints directory"):
        checks_passed += 1
    
    # Check API endpoints
    print("\n🔗 API Endpoints:")
    print("-" * 20)
    
    total_checks += 1
    if check_file_exists("apps/api/endpoints/__init__.py", "Endpoints package init"):
        checks_passed += 1
    
    total_checks += 1
    if check_file_exists("apps/api/endpoints/batch.py", "Batch endpoint"):
        checks_passed += 1
    
    total_checks += 1
    if check_file_exists("apps/api/endpoints/status.py", "Status endpoint"):
        checks_passed += 1
    
    total_checks += 1
    if check_file_exists("apps/api/endpoints/enrich.py", "Enrich endpoint"):
        checks_passed += 1
    
    # Check Celery worker structure
    print("\n⚡ Celery Worker Structure:")
    print("-" * 30)
    
    total_checks += 1
    if check_file_exists("apps/worker/celery_app.py", "Celery application config"):
        checks_passed += 1
    
    total_checks += 1
    if check_file_exists("apps/worker/__init__.py", "Worker package init"):
        checks_passed += 1
    
    total_checks += 1
    if check_directory_exists("apps/worker/tasks", "Tasks directory"):
        checks_passed += 1
    
    # Check Celery tasks
    print("\n🔄 Celery Tasks:")
    print("-" * 20)
    
    total_checks += 1
    if check_file_exists("apps/worker/tasks/__init__.py", "Tasks package init"):
        checks_passed += 1
    
    total_checks += 1
    if check_file_exists("apps/worker/tasks/enrichment.py", "Enrichment tasks"):
        checks_passed += 1
    
    total_checks += 1
    if check_file_exists("apps/worker/tasks/scraping.py", "Scraping tasks"):
        checks_passed += 1
    
    total_checks += 1
    if check_file_exists("apps/worker/tasks/validation.py", "Validation tasks"):
        checks_passed += 1
    
    total_checks += 1
    if check_file_exists("apps/worker/tasks/export.py", "Export tasks"):
        checks_passed += 1
    
    # Check for required endpoints in batch.py
    print("\n📋 Endpoint Functionality Check:")
    print("-" * 35)
    
    try:
        with open("apps/api/endpoints/batch.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "create_batch_enrichment" in content:
            print("✅ Batch creation endpoint found")
            checks_passed += 1
        else:
            print("❌ Batch creation endpoint missing")
        
        total_checks += 1
        if "get_batch_status" in content:
            print("✅ Batch status endpoint found")
            checks_passed += 1
        else:
            print("❌ Batch status endpoint missing")
            
    except FileNotFoundError:
        print("❌ Could not read batch.py for endpoint check")
    
    # Check for required endpoints in status.py
    try:
        with open("apps/api/endpoints/status.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "get_system_status" in content:
            print("✅ System status endpoint found")
            checks_passed += 1
        else:
            print("❌ System status endpoint missing")
            
    except FileNotFoundError:
        print("❌ Could not read status.py for endpoint check")
    
    # Check for required endpoints in enrich.py
    try:
        with open("apps/api/endpoints/enrich.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "enrich_lead" in content:
            print("✅ Lead enrichment endpoint found")
            checks_passed += 1
        else:
            print("❌ Lead enrichment endpoint missing")
            
    except FileNotFoundError:
        print("❌ Could not read enrich.py for endpoint check")
    
    # Check Celery task configuration
    print("\n⚙️ Celery Configuration Check:")
    print("-" * 35)
    
    try:
        with open("apps/worker/celery_app.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "task_routes" in content:
            print("✅ Task routing configuration found")
            checks_passed += 1
        else:
            print("❌ Task routing configuration missing")
        
        total_checks += 1
        if "beat_schedule" in content:
            print("✅ Beat scheduler configuration found")
            checks_passed += 1
        else:
            print("❌ Beat scheduler configuration missing")
            
    except FileNotFoundError:
        print("❌ Could not read celery_app.py for configuration check")
    
    # Summary
    print("\n" + "=" * 50)
    print(f"📊 Verification Summary: {checks_passed}/{total_checks} checks passed")
    
    if checks_passed == total_checks:
        print("🎉 Phase 3 is COMPLETE and ready for Phase 4!")
        print("\n🎯 Next steps (Phase 4):")
        print("1. Scraper engine implementation")
        print("2. Playwright integration")
        print("3. Web scraping modules")
        print("4. Stealth and proxy management")
        return True
    else:
        print("⚠️  Phase 3 is INCOMPLETE. Please fix the missing components.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
