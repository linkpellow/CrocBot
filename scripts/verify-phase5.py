#!/usr/bin/env python3
"""
Verification script for Phase 5 - Validation & Cleaning.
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
    print("🔍 Verifying Phase 5 - Validation & Cleaning")
    print("=" * 50)
    
    checks_passed = 0
    total_checks = 0
    
    # Check validation package structure
    print("\n📦 Validation Package Structure:")
    print("-" * 35)
    
    total_checks += 1
    if check_file_exists("packages/validation/__init__.py", "Validation package init"):
        checks_passed += 1
    
    total_checks += 1
    if check_file_exists("packages/validation/email_validator.py", "Email validator module"):
        checks_passed += 1
    
    total_checks += 1
    if check_file_exists("packages/validation/phone_validator.py", "Phone validator module"):
        checks_passed += 1
    
    # Check demo script
    print("\n🎯 Demo Script:")
    print("-" * 20)
    
    total_checks += 1
    if check_file_exists("scripts/demo_validation.py", "Validation demo script"):
        checks_passed += 1
    
    # Check email validation classes
    print("\n📧 Email Validation Classes:")
    print("-" * 35)
    
    try:
        with open("packages/validation/email_validator.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "class EmailValidator" in content:
            print("✅ EmailValidator class found")
            checks_passed += 1
        else:
            print("❌ EmailValidator class missing")
        
        total_checks += 1
        if "class EmailValidationResult" in content:
            print("✅ EmailValidationResult class found")
            checks_passed += 1
        else:
            print("❌ EmailValidationResult class missing")
        
        total_checks += 1
        if "class DisposableDomainChecker" in content:
            print("✅ DisposableDomainChecker class found")
            checks_passed += 1
        else:
            print("❌ DisposableDomainChecker class missing")
        
        total_checks += 1
        if "class MXRecordValidator" in content:
            print("✅ MXRecordValidator class found")
            checks_passed += 1
        else:
            print("❌ MXRecordValidator class missing")
        
        total_checks += 1
        if "class SMTPValidator" in content:
            print("✅ SMTPValidator class found")
            checks_passed += 1
        else:
            print("❌ SMTPValidator class missing")
            
    except FileNotFoundError:
        print("❌ Could not read email_validator.py for class check")
    
    # Check phone validation classes
    print("\n📱 Phone Validation Classes:")
    print("-" * 35)
    
    try:
        with open("packages/validation/phone_validator.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "class PhoneValidator" in content:
            print("✅ PhoneValidator class found")
            checks_passed += 1
        else:
            print("❌ PhoneValidator class missing")
        
        total_checks += 1
        if "class PhoneValidationResult" in content:
            print("✅ PhoneValidationResult class found")
            checks_passed += 1
        else:
            print("❌ PhoneValidationResult class missing")
        
        total_checks += 1
        if "class PhoneNumberNormalizer" in content:
            print("✅ PhoneNumberNormalizer class found")
            checks_passed += 1
        else:
            print("❌ PhoneNumberNormalizer class missing")
        
        total_checks += 1
        if "class CarrierLookup" in content:
            print("✅ CarrierLookup class found")
            checks_passed += 1
        else:
            print("❌ CarrierLookup class missing")
        
        total_checks += 1
        if "class DNCRegistryChecker" in content:
            print("✅ DNCRegistryChecker class found")
            checks_passed += 1
        else:
            print("❌ DNCRegistryChecker class missing")
            
    except FileNotFoundError:
        print("❌ Could not read phone_validator.py for class check")
    
    # Check email validation features
    print("\n🔍 Email Validation Features:")
    print("-" * 35)
    
    try:
        with open("packages/validation/email_validator.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "validate_email" in content:
            print("✅ Email validation method found")
            checks_passed += 1
        else:
            print("❌ Email validation method missing")
        
        total_checks += 1
        if "validate_batch" in content:
            print("✅ Batch validation method found")
            checks_passed += 1
        else:
            print("❌ Batch validation method missing")
        
        total_checks += 1
        if "is_disposable" in content:
            print("✅ Disposable domain checking found")
            checks_passed += 1
        else:
            print("❌ Disposable domain checking missing")
        
        total_checks += 1
        if "validate_mx_records" in content:
            print("✅ MX record validation found")
            checks_passed += 1
        else:
            print("❌ MX record validation missing")
        
        total_checks += 1
        if "validate_smtp" in content:
            print("✅ SMTP validation found")
            checks_passed += 1
        else:
            print("❌ SMTP validation missing")
            
    except FileNotFoundError:
        print("❌ Could not read email_validator.py for features check")
    
    # Check phone validation features
    print("\n📞 Phone Validation Features:")
    print("-" * 35)
    
    try:
        with open("packages/validation/phone_validator.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "normalize_phone" in content:
            print("✅ Phone normalization method found")
            checks_passed += 1
        else:
            print("❌ Phone normalization method missing")
        
        total_checks += 1
        if "E.164" in content:
            print("✅ E.164 format support found")
            checks_passed += 1
        else:
            print("❌ E.164 format support missing")
        
        total_checks += 1
        if "lookup_carrier" in content:
            print("✅ Carrier lookup found")
            checks_passed += 1
        else:
            print("❌ Carrier lookup missing")
        
        total_checks += 1
        if "check_dnc_status" in content:
            print("✅ DNC registry checking found")
            checks_passed += 1
        else:
            print("❌ DNC registry checking missing")
        
        total_checks += 1
        if "line_type" in content:
            print("✅ Line type detection found")
            checks_passed += 1
        else:
            print("❌ Line type detection missing")
            
    except FileNotFoundError:
        print("❌ Could not read phone_validator.py for features check")
    
    # Check async implementation
    print("\n⚡ Async Implementation Check:")
    print("-" * 35)
    
    try:
        with open("packages/validation/email_validator.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "async def" in content:
            print("✅ Async functions found in email validator")
            checks_passed += 1
        else:
            print("❌ Async functions missing in email validator")
            
    except FileNotFoundError:
        print("❌ Could not read email_validator.py for async check")
    
    try:
        with open("packages/validation/phone_validator.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "async def" in content:
            print("✅ Async functions found in phone validator")
            checks_passed += 1
        else:
            print("❌ Async functions missing in phone validator")
            
    except FileNotFoundError:
        print("❌ Could not read phone_validator.py for async check")
    
    # Check validation result structures
    print("\n📊 Validation Result Structures:")
    print("-" * 35)
    
    try:
        with open("packages/validation/email_validator.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "confidence_score" in content:
            print("✅ Confidence scoring found in email validator")
            checks_passed += 1
        else:
            print("❌ Confidence scoring missing in email validator")
            
    except FileNotFoundError:
        print("❌ Could not read email_validator.py for result structure check")
    
    try:
        with open("packages/validation/phone_validator.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "confidence_score" in content:
            print("✅ Confidence scoring found in phone validator")
            checks_passed += 1
        else:
            print("❌ Confidence scoring missing in phone validator")
            
    except FileNotFoundError:
        print("❌ Could not read phone_validator.py for result structure check")
    
    # Summary
    print("\n" + "=" * 50)
    print(f"📊 Verification Summary: {checks_passed}/{total_checks} checks passed")
    
    if checks_passed == total_checks:
        print("🎉 Phase 5 is COMPLETE and ready for Phase 6!")
        print("\n🎯 Next steps (Phase 6):")
        print("1. Entity resolution & confidence scoring")
        print("2. ML model integration")
        print("3. Sentence-transformers for candidate blocking")
        print("4. LightGBM scoring and calibration")
        return True
    else:
        print("⚠️  Phase 5 is INCOMPLETE. Please fix the missing components.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
