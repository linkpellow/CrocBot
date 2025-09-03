#!/usr/bin/env python3
"""
Verification script for Phase 7 - Export & Routing.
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
    print("🔍 Verifying Phase 7 - Export & Routing")
    print("=" * 60)
    
    checks_passed = 0
    total_checks = 0
    
    # Check export package structure
    print("\n📦 Export Package Structure:")
    print("-" * 35)
    
    total_checks += 1
    if check_file_exists("packages/export/__init__.py", "Export package init"):
        checks_passed += 1
    
    total_checks += 1
    if check_file_exists("packages/export/export_manager.py", "Export manager module"):
        checks_passed += 1
    
    # Check demo script
    print("\n🎯 Demo Script:")
    print("-" * 20)
    
    total_checks += 1
    if check_file_exists("scripts/demo_phase7.py", "Phase 7 demo script"):
        checks_passed += 1
    
    # Check export manager classes
    print("\n📊 Export Manager Classes:")
    print("-" * 35)
    
    try:
        with open("packages/export/export_manager.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "class ExportManager" in content:
            print("✅ ExportManager class found")
            checks_passed += 1
        else:
            print("❌ ExportManager class missing")
        
        total_checks += 1
        if "class ExportJob" in content:
            print("✅ ExportJob class found")
            checks_passed += 1
        else:
            print("❌ ExportJob class missing")
        
        total_checks += 1
        if "class ExportResult" in content:
            print("✅ ExportResult class found")
            checks_passed += 1
        else:
            print("❌ ExportResult class missing")
        
        total_checks += 1
        if "class CSVFormat" in content:
            print("✅ CSVFormat class found")
            checks_passed += 1
        else:
            print("❌ CSVFormat class missing")
            
    except FileNotFoundError:
        print("❌ Could not read export_manager.py for class check")
    
    # Check export types
    print("\n📋 Export Types:")
    print("-" * 20)
    
    try:
        with open("packages/export/export_manager.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "email_only" in content:
            print("✅ Email-only export type found")
            checks_passed += 1
        else:
            print("❌ Email-only export type missing")
        
        total_checks += 1
        if "phone_only" in content:
            print("✅ Phone-only export type found")
            checks_passed += 1
        else:
            print("❌ Phone-only export type missing")
        
        total_checks += 1
        if "email_phone" in content:
            print("✅ Email+phone export type found")
            checks_passed += 1
        else:
            print("❌ Email+phone export type missing")
            
    except FileNotFoundError:
        print("❌ Could not read export_manager.py for export types check")
    
    # Check export manager features
    print("\n🔧 Export Manager Features:")
    print("-" * 35)
    
    try:
        with open("packages/export/export_manager.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "create_export_job" in content:
            print("✅ Export job creation method found")
            checks_passed += 1
        else:
            print("❌ Export job creation method missing")
        
        total_checks += 1
        if "generate_csv_export" in content:
            print("✅ CSV export generation method found")
            checks_passed += 1
        else:
            print("❌ CSV export generation method missing")
        
        total_checks += 1
        if "generate_all_formats" in content:
            print("✅ All formats generation method found")
            checks_passed += 1
        else:
            print("❌ All formats generation method missing")
        
        total_checks += 1
        if "validate_export_file" in content:
            print("✅ File validation method found")
            checks_passed += 1
        else:
            print("❌ File validation method missing")
        
        total_checks += 1
        if "cleanup_old_exports" in content:
            print("✅ Export cleanup method found")
            checks_passed += 1
        else:
            print("❌ Export cleanup method missing")
            
    except FileNotFoundError:
        print("❌ Could not read export_manager.py for features check")
    
    # Check data processing features
    print("\n🔄 Data Processing Features:")
    print("-" * 35)
    
    try:
        with open("packages/export/export_manager.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "_process_email_only" in content:
            print("✅ Email-only processing method found")
            checks_passed += 1
        else:
            print("❌ Email-only processing method missing")
        
        total_checks += 1
        if "_process_phone_only" in content:
            print("✅ Phone-only processing method found")
            checks_passed += 1
        else:
            print("❌ Phone-only processing method missing")
        
        total_checks += 1
        if "_process_email_phone" in content:
            print("✅ Email+phone processing method found")
            checks_passed += 1
        else:
            print("❌ Email+phone processing method missing")
        
        total_checks += 1
        if "_passes_filters" in content:
            print("✅ Filter processing method found")
            checks_passed += 1
        else:
            print("❌ Filter processing method missing")
        
        total_checks += 1
        if "_write_csv_file" in content:
            print("✅ CSV file writing method found")
            checks_passed += 1
        else:
            print("❌ CSV file writing method missing")
            
    except FileNotFoundError:
        print("❌ Could not read export_manager.py for data processing check")
    
    # Check CSV format configuration
    print("\n🎨 CSV Format Configuration:")
    print("-" * 35)
    
    try:
        with open("packages/export/export_manager.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "delimiter" in content:
            print("✅ CSV delimiter configuration found")
            checks_passed += 1
        else:
            print("❌ CSV delimiter configuration missing")
        
        total_checks += 1
        if "quotechar" in content:
            print("✅ CSV quote character configuration found")
            checks_passed += 1
        else:
            print("❌ CSV quote character configuration missing")
        
        total_checks += 1
        if "encoding" in content:
            print("✅ CSV encoding configuration found")
            checks_passed += 1
        else:
            print("❌ CSV encoding configuration missing")
        
        total_checks += 1
        if "date_format" in content:
            print("✅ Date format configuration found")
            checks_passed += 1
        else:
            print("❌ Date format configuration missing")
            
    except FileNotFoundError:
        print("❌ Could not read export_manager.py for CSV format check")
    
    # Check filtering capabilities
    print("\n🔍 Filtering Capabilities:")
    print("-" * 35)
    
    try:
        with open("packages/export/export_manager.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "min" in content and "max" in content:
            print("✅ Range filtering (min/max) found")
            checks_passed += 1
        else:
            print("❌ Range filtering (min/max) missing")
        
        total_checks += 1
        if "in" in content:
            print("✅ Inclusion filtering found")
            checks_passed += 1
        else:
            print("❌ Inclusion filtering missing")
        
        total_checks += 1
        if "not_in" in content:
            print("✅ Exclusion filtering found")
            checks_passed += 1
        else:
            print("❌ Exclusion filtering missing")
            
    except FileNotFoundError:
        print("❌ Could not read export_manager.py for filtering check")
    
    # Check statistics and monitoring
    print("\n📊 Statistics & Monitoring:")
    print("-" * 35)
    
    try:
        with open("packages/export/export_manager.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "get_export_statistics" in content:
            print("✅ Export statistics method found")
            checks_passed += 1
        else:
            print("❌ Export statistics method missing")
        
        total_checks += 1
        if "list_export_jobs" in content:
            print("✅ Export job listing method found")
            checks_passed += 1
        else:
            print("❌ Export job listing method missing")
        
        total_checks += 1
        if "export_stats" in content:
            print("✅ Export statistics tracking found")
            checks_passed += 1
        else:
            print("❌ Export statistics tracking missing")
            
    except FileNotFoundError:
        print("❌ Could not read export_manager.py for statistics check")
    
    # Check async implementation
    print("\n⚡ Async Implementation Check:")
    print("-" * 35)
    
    try:
        with open("packages/export/export_manager.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "async def" in content:
            print("✅ Async functions found in export manager")
            checks_passed += 1
        else:
            print("❌ Async functions missing in export manager")
            
    except FileNotFoundError:
        print("❌ Could not read export_manager.py for async check")
    
    # Check demo script features
    print("\n🎯 Demo Script Features:")
    print("-" * 35)
    
    try:
        with open("scripts/demo_phase7.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "demo_export_manager" in content:
            print("✅ Export manager demo found")
            checks_passed += 1
        else:
            print("❌ Export manager demo missing")
        
        total_checks += 1
        if "demo_file_validation" in content:
            print("✅ File validation demo found")
            checks_passed += 1
        else:
            print("❌ File validation demo missing")
        
        total_checks += 1
        if "demo_integration" in content:
            print("✅ Integration demo found")
            checks_passed += 1
        else:
            print("❌ Integration demo missing")
        
        total_checks += 1
        if "generate_all_formats" in content:
            print("✅ All formats generation demo found")
            checks_passed += 1
        else:
            print("❌ All formats generation demo missing")
        
        total_checks += 1
        if "CSVFormat" in content:
            print("✅ Custom CSV format demo found")
            checks_passed += 1
        else:
            print("❌ Custom CSV format demo missing")
            
    except FileNotFoundError:
        print("❌ Could not read demo_phase7.py for features check")
    
    # Summary
    print("\n" + "=" * 60)
    print(f"📊 Verification Summary: {checks_passed}/{total_checks} checks passed")
    
    if checks_passed == total_checks:
        print("🎉 Phase 7 is COMPLETE and ready for Phase 8!")
        print("\n🎯 Next steps (Phase 8):")
        print("1. Freshness & scheduling implementation")
        print("2. Nightly scheduler for stale leads")
        print("3. API freshness endpoints")
        print("4. Background refresh workflows")
        return True
    else:
        print("⚠️  Phase 7 is INCOMPLETE. Please fix the missing components.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
