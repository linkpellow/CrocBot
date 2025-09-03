#!/usr/bin/env python3
"""
Phase 1 Verification Script for CrokBot
This script verifies that all Phase 1 components are properly set up.
"""

import os
import sys
from pathlib import Path

def check_file_exists(file_path, description):
    """Check if a file exists and report status."""
    if os.path.exists(file_path):
        print(f"✅ {description}: {file_path}")
        return True
    else:
        print(f"❌ {description}: {file_path} - MISSING")
        return False

def check_directory_exists(dir_path, description):
    """Check if a directory exists and report status."""
    if os.path.exists(dir_path) and os.path.isdir(dir_path):
        print(f"✅ {description}: {dir_path}")
        return True
    else:
        print(f"❌ {description}: {dir_path} - MISSING")
        return False

def main():
    """Main verification function."""
    print("🔍 CrokBot Phase 1 Verification")
    print("=" * 50)
    
    # Get the project root directory
    project_root = Path(__file__).parent.parent
    os.chdir(project_root)
    
    checks_passed = 0
    total_checks = 0
    
    # Check essential files
    essential_files = [
        ("docker-compose.dev.yml", "Docker Compose Development Configuration"),
        ("Taskfile.yml", "Task Development Runner"),
        ("README.md", "Project Documentation"),
        ("requirements.txt", "Python Dependencies"),
        ("Dockerfile.api", "API Service Dockerfile"),
        ("Dockerfile.worker", "Worker Service Dockerfile"),
        (".gitignore", "Git Ignore Configuration"),
        ("scripts/init-db.sql", "Database Initialization Script"),
    ]
    
    print("\n📁 Essential Files:")
    for file_path, description in essential_files:
        if check_file_exists(file_path, description):
            checks_passed += 1
        total_checks += 1
    
    # Check directory structure
    essential_dirs = [
        ("apps/", "Application Services Directory"),
        ("apps/api/", "FastAPI Application Directory"),
        ("apps/worker/", "Celery Worker Directory"),
        ("apps/scraper/", "Scraper Services Directory"),
        ("packages/", "Shared Packages Directory"),
        ("packages/common/", "Common Package Directory"),
        ("packages/ml/", "Machine Learning Package Directory"),
        ("packages/validation/", "Validation Package Directory"),
        ("tests/", "Test Suites Directory"),
        ("tests/unit/", "Unit Tests Directory"),
        ("tests/integration/", "Integration Tests Directory"),
        ("tests/e2e/", "End-to-End Tests Directory"),
        ("docs/", "Documentation Directory"),
        ("scripts/", "Utility Scripts Directory"),
    ]
    
    print("\n📂 Directory Structure:")
    for dir_path, description in essential_dirs:
        if check_directory_exists(dir_path, description):
            checks_passed += 1
        total_checks += 1
    
    # Check package initialization files
    package_files = [
        ("packages/common/__init__.py", "Common Package Init"),
        ("packages/common/schemas/__init__.py", "Schemas Package Init"),
        ("packages/common/models/__init__.py", "Models Package Init"),
        ("packages/common/utils/__init__.py", "Utils Package Init"),
    ]
    
    print("\n📦 Package Initialization:")
    for file_path, description in package_files:
        if check_file_exists(file_path, description):
            checks_passed += 1
        total_checks += 1
    
    # Check Docker Compose configuration
    print("\n🐳 Docker Configuration:")
    try:
        import yaml
        with open("docker-compose.dev.yml", "r") as f:
            config = yaml.safe_load(f)
        
        # Check required services
        required_services = ["postgres", "redis", "opensearch", "api", "worker"]
        for service in required_services:
            if service in config.get("services", {}):
                print(f"✅ Service: {service}")
                checks_passed += 1
            else:
                print(f"❌ Service: {service} - MISSING")
            total_checks += 1
            
        # Check volumes
        required_volumes = ["postgres_data", "redis_data", "opensearch_data"]
        for volume in required_volumes:
            if volume in config.get("volumes", {}):
                print(f"✅ Volume: {volume}")
                checks_passed += 1
            else:
                print(f"❌ Volume: {volume} - MISSING")
            total_checks += 1
    except ImportError:
        print("⚠️  PyYAML not available, skipping Docker Compose validation")
    except Exception as e:
        print(f"❌ Docker Compose validation failed: {e}")
    
    # Check Taskfile
    print("\n⚡ Task Runner:")
    try:
        with open("Taskfile.yml", "r") as f:
            content = f.read()
        
        required_tasks = ["up", "down", "logs", "test", "build", "help"]
        for task in required_tasks:
            if f"  {task}:" in content:
                print(f"✅ Task: {task}")
                checks_passed += 1
            else:
                print(f"❌ Task: {task} - MISSING")
            total_checks += 1
    except Exception as e:
        print(f"❌ Taskfile validation failed: {e}")
    
    # Summary
    print("\n" + "=" * 50)
    print(f"📊 Verification Summary: {checks_passed}/{total_checks} checks passed")
    
    if checks_passed == total_checks:
        print("🎉 Phase 1 is COMPLETE and ready for Phase 2!")
        print("\n🚀 Next steps:")
        print("  1. Start services: task up")
        print("  2. Check status: task status")
        print("  3. View logs: task logs")
        print("  4. Begin Phase 2: Data Models & Schemas")
        return 0
    else:
        print("⚠️  Some components are missing. Please review the above output.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
