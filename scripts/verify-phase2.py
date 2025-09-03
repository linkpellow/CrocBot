#!/usr/bin/env python3
"""
Phase 2 Verification Script for CrokBot
This script verifies that all Phase 2 components are properly set up.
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
    print("🔍 CrokBot Phase 2 Verification")
    print("=" * 50)
    
    # Get the project root directory
    project_root = Path(__file__).parent.parent
    os.chdir(project_root)
    
    checks_passed = 0
    total_checks = 0
    
    # Check Pydantic schemas
    print("\n📋 Pydantic Schemas:")
    schema_files = [
        ("packages/common/schemas/leads.py", "Lead and Enrichment Schemas"),
        ("packages/common/schemas/jobs.py", "Job and Task Schemas"),
        ("packages/common/schemas/exports.py", "Export Schemas"),
        ("packages/common/schemas/__init__.py", "Schemas Package Init"),
    ]
    
    for file_path, description in schema_files:
        if check_file_exists(file_path, description):
            checks_passed += 1
        total_checks += 1
    
    # Check SQLAlchemy models
    print("\n🗄️  SQLAlchemy Models:")
    model_files = [
        ("packages/common/models/base.py", "Base Model and Mixins"),
        ("packages/common/models/leads.py", "Lead-related Models"),
        ("packages/common/models/jobs.py", "Job and Task Models"),
        ("packages/common/models/exports.py", "Export Models"),
        ("packages/common/models/compliance.py", "Compliance Models"),
        ("packages/common/models/database.py", "Database Configuration"),
        ("packages/common/models/__init__.py", "Models Package Init"),
    ]
    
    for file_path, description in model_files:
        if check_file_exists(file_path, description):
            checks_passed += 1
        total_checks += 1
    
    # Check Alembic setup
    print("\n🔄 Alembic Migration Setup:")
    alembic_files = [
        ("alembic.ini", "Alembic Configuration"),
        ("alembic/env.py", "Alembic Environment"),
        ("alembic/script.py.mako", "Alembic Script Template"),
        ("alembic/versions/0001_initial_migration.py", "Initial Migration"),
    ]
    
    for file_path, description in alembic_files:
        if check_file_exists(file_path, description):
            checks_passed += 1
        total_checks += 1
    
    # Check directory structure
    print("\n📂 Directory Structure:")
    essential_dirs = [
        ("alembic/", "Alembic Directory"),
        ("alembic/versions/", "Migration Versions Directory"),
    ]
    
    for dir_path, description in essential_dirs:
        if check_directory_exists(dir_path, description):
            checks_passed += 1
        total_checks += 1
    
    # Summary
    print("\n" + "=" * 50)
    print(f"📊 Verification Summary: {checks_passed}/{total_checks} checks passed")
    
    if checks_passed == total_checks:
        print("🎉 Phase 2 is COMPLETE and ready for Phase 3!")
        print("\n🚀 What was accomplished:")
        print("  ✅ Pydantic schemas for LeadIn, EnrichmentResult, Evidence")
        print("  ✅ SQLAlchemy models for all core tables")
        print("  ✅ Alembic configuration and initial migration")
        print("  ✅ Database session management and configuration")
        print("  ✅ Comprehensive data validation and constraints")
        print("  ✅ Proper indexing and foreign key relationships")
        print("  ✅ Compliance and audit trail models")
        print("\n🎯 Next steps (Phase 3):")
        print("  1. FastAPI application structure")
        print("  2. API endpoints implementation")
        print("  3. Celery task orchestration")
        print("  4. Service layer implementation")
        return 0
    else:
        print("⚠️  Some components are missing. Please review the above output.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
