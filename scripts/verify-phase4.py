#!/usr/bin/env python3
"""
Verification script for Phase 4 - Scraper Engine.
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
    print("🔍 Verifying Phase 4 - Scraper Engine")
    print("=" * 50)
    
    checks_passed = 0
    total_checks = 0
    
    # Check Playwright runner structure
    print("\n⚡ Playwright Runner Structure:")
    print("-" * 35)
    
    total_checks += 1
    if check_file_exists("apps/scraper/runner.py", "Main Playwright runner"):
        checks_passed += 1
    
    total_checks += 1
    if check_file_exists("apps/scraper/__init__.py", "Scraper package init"):
        checks_passed += 1
    
    total_checks += 1
    if check_directory_exists("apps/scraper/modules", "Scraper modules directory"):
        checks_passed += 1
    
    # Check Google dorks scraper
    print("\n🔍 Google Dorks Scraper:")
    print("-" * 30)
    
    total_checks += 1
    if check_file_exists("apps/scraper/modules/google_dorks.py", "Google dorks scraper module"):
        checks_passed += 1
    
    total_checks += 1
    if check_file_exists("apps/scraper/modules/__init__.py", "Modules package init"):
        checks_passed += 1
    
    # Check demo script
    print("\n🎯 Demo Script:")
    print("-" * 20)
    
    total_checks += 1
    if check_file_exists("scripts/demo_scraper.py", "Scraper demo script"):
        checks_passed += 1
    
    # Check for required classes in runner.py
    print("\n🏗️  Runner Classes Check:")
    print("-" * 30)
    
    try:
        with open("apps/scraper/runner.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "class PlaywrightRunner" in content:
            print("✅ PlaywrightRunner class found")
            checks_passed += 1
        else:
            print("❌ PlaywrightRunner class missing")
        
        total_checks += 1
        if "class ProxyManager" in content:
            print("✅ ProxyManager class found")
            checks_passed += 1
        else:
            print("❌ ProxyManager class missing")
        
        total_checks += 1
        if "class StealthManager" in content:
            print("✅ StealthManager class found")
            checks_passed += 1
        else:
            print("❌ StealthManager class missing")
            
    except FileNotFoundError:
        print("❌ Could not read runner.py for class check")
    
    # Check for required classes in google_dorks.py
    print("\n🔍 Google Dorks Classes Check:")
    print("-" * 35)
    
    try:
        with open("apps/scraper/modules/google_dorks.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "class GoogleDorksScraper" in content:
            print("✅ GoogleDorksScraper class found")
            checks_passed += 1
        else:
            print("❌ GoogleDorksScraper class missing")
            
    except FileNotFoundError:
        print("❌ Could not read google_dorks.py for class check")
    
    # Check for stealth features
    print("\n🕵️  Stealth Features Check:")
    print("-" * 30)
    
    try:
        with open("apps/scraper/runner.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "webdriver" in content and "undefined" in content:
            print("✅ WebDriver detection disabled")
            checks_passed += 1
        else:
            print("❌ WebDriver detection not disabled")
        
        total_checks += 1
        if "plugins" in content and "get: () => [1, 2, 3, 4, 5]" in content:
            print("✅ Plugin count spoofed")
            checks_passed += 1
        else:
            print("❌ Plugin count not spoofed")
        
        total_checks += 1
        if "geolocation" in content:
            print("✅ Geolocation spoofing found")
            checks_passed += 1
        else:
            print("❌ Geolocation spoofing missing")
            
    except FileNotFoundError:
        print("❌ Could not read runner.py for stealth features check")
    
    # Check for proxy management
    print("\n🌐 Proxy Management Check:")
    print("-" * 30)
    
    try:
        with open("apps/scraper/runner.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "class ProxyConfig" in content:
            print("✅ ProxyConfig class found")
            checks_passed += 1
        else:
            print("❌ ProxyConfig class missing")
        
        total_checks += 1
        if "get_next_proxy" in content:
            print("✅ Proxy rotation found")
            checks_passed += 1
        else:
            print("❌ Proxy rotation missing")
        
        total_checks += 1
        if "mark_proxy_failed" in content:
            print("✅ Proxy health monitoring found")
            checks_passed += 1
        else:
            print("❌ Proxy health monitoring missing")
            
    except FileNotFoundError:
        print("❌ Could not read runner.py for proxy management check")
    
    # Check for Evidence output
    print("\n📊 Evidence Output Check:")
    print("-" * 30)
    
    try:
        with open("apps/scraper/modules/google_dorks.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "EvidenceSchema" in content:
            print("✅ Evidence schema import found")
            checks_passed += 1
        else:
            print("❌ Evidence schema import missing")
        
        total_checks += 1
        if "EvidenceSchema(" in content:
            print("✅ Evidence object creation found")
            checks_passed += 1
        else:
            print("❌ Evidence object creation missing")
        
        total_checks += 1
        if "parsed_fields" in content:
            print("✅ Parsed fields extraction found")
            checks_passed += 1
        else:
            print("❌ Parsed fields extraction missing")
            
    except FileNotFoundError:
        print("❌ Could not read google_dorks.py for evidence check")
    
    # Check for async/await patterns
    print("\n⚡ Async Implementation Check:")
    print("-" * 35)
    
    try:
        with open("apps/scraper/runner.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "async def" in content:
            print("✅ Async functions found")
            checks_passed += 1
        else:
            print("❌ Async functions missing")
        
        total_checks += 1
        if "await" in content:
            print("✅ Await statements found")
            checks_passed += 1
        else:
            print("❌ Await statements missing")
            
    except FileNotFoundError:
        print("❌ Could not read runner.py for async check")
    
    # Summary
    print("\n" + "=" * 50)
    print(f"📊 Verification Summary: {checks_passed}/{total_checks} checks passed")
    
    if checks_passed == total_checks:
        print("🎉 Phase 4 is COMPLETE and ready for Phase 5!")
        print("\n🎯 Next steps (Phase 5):")
        print("1. Validation & cleaning implementation")
        print("2. Email DNS/MX/SMTP validation")
        print("3. Phone E.164 normalization")
        print("4. DNC suppression checking")
        return True
    else:
        print("⚠️  Phase 4 is INCOMPLETE. Please fix the missing components.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
