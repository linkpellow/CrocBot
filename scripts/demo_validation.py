#!/usr/bin/env python3
"""
Demo script for testing the validation systems.
"""

import asyncio
import json
import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from packages.validation import create_email_validator, create_phone_validator


async def demo_email_validation():
    """Demo the email validation system."""
    print("📧 Email Validation Demo")
    print("=" * 40)
    
    # Sample email addresses to test
    test_emails = [
        "john.doe@gmail.com",
        "jane.smith@yahoo.com",
        "invalid-email",
        "test@10minutemail.com",  # Disposable
        "contact@microsoft.com",
        "info@nonexistentdomain12345.com",
        "user@company.org"
    ]
    
    try:
        # Create email validator
        print("🔧 Creating email validator...")
        email_validator = await create_email_validator(
            check_mx=True,
            check_smtp=True,
            check_disposable=True,
            timeout=10
        )
        
        print("✅ Email validator created successfully")
        print()
        
        # Validate emails
        print("🔍 Validating email addresses...")
        print("-" * 40)
        
        for email in test_emails:
            print(f"Validating: {email}")
            
            try:
                result = await email_validator.validate_email(email)
                
                print(f"  ✅ Valid: {result.is_valid_format}")
                print(f"  📧 Disposable: {result.is_disposable}")
                print(f"  🌐 MX Status: {result.mx_status}")
                print(f"  📨 SMTP Status: {result.smtp_status}")
                print(f"  🎯 Confidence: {result.confidence_score}")
                
                if result.mx_records:
                    print(f"  📋 MX Records: {', '.join(result.mx_records[:3])}")
                
                if result.error_message:
                    print(f"  ❌ Error: {result.error_message}")
                
                print()
                
            except Exception as e:
                print(f"  ❌ Validation failed: {e}")
                print()
        
        # Batch validation demo
        print("📦 Batch Validation Demo")
        print("-" * 30)
        
        batch_results = await email_validator.validate_batch(test_emails, max_concurrent=5)
        
        print(f"Batch processed {len(batch_results)} emails")
        valid_count = sum(1 for r in batch_results if r.is_valid_format)
        disposable_count = sum(1 for r in batch_results if r.is_disposable)
        
        print(f"  ✅ Valid emails: {valid_count}")
        print(f"  📧 Disposable emails: {disposable_count}")
        print(f"  🎯 Average confidence: {sum(r.confidence_score for r in batch_results) / len(batch_results):.2f}")
        
        # Cache statistics
        cache_stats = email_validator.get_cache_stats()
        print(f"  💾 Cache size: {cache_stats['cache_size']}")
        print(f"  ⏰ Cache TTL: {cache_stats['cache_ttl_hours']} hours")
        
        print()
        
    except Exception as e:
        print(f"❌ Email validation demo failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True


async def demo_phone_validation():
    """Demo the phone validation system."""
    print("📱 Phone Validation Demo")
    print("=" * 40)
    
    # Sample phone numbers to test
    test_phones = [
        "+1-555-123-4567",
        "(555) 987-6543",
        "555.111.2222",
        "555-333-4444",
        "+1-800-555-0123",  # Toll-free
        "911",  # Emergency
        "invalid-phone",
        "+44 20 7946 0958",  # UK number
        "555-555-5555"  # Directory
    ]
    
    try:
        # Create phone validator
        print("🔧 Creating phone validator...")
        phone_validator = await create_phone_validator(
            check_dnc=True,
            lookup_carrier=True,
            timeout=10
        )
        
        print("✅ Phone validator created successfully")
        print()
        
        # Validate phones
        print("🔍 Validating phone numbers...")
        print("-" * 40)
        
        for phone in test_phones:
            print(f"Validating: {phone}")
            
            try:
                result = await phone_validator.validate_phone(phone)
                
                print(f"  ✅ Valid: {result.is_valid}")
                print(f"  📱 E.164: {result.e164}")
                print(f"  🌍 Country Code: {result.country_code}")
                print(f"  📞 Line Type: {result.line_type}")
                print(f"  🏢 Carrier: {result.carrier or 'Unknown'}")
                print(f"  🚫 DNC Flag: {result.dnc_flag}")
                print(f"  🎯 Confidence: {result.confidence_score}")
                
                if result.error_message:
                    print(f"  ❌ Error: {result.error_message}")
                
                print()
                
            except Exception as e:
                print(f"  ❌ Validation failed: {e}")
                print()
        
        # Batch validation demo
        print("📦 Batch Validation Demo")
        print("-" * 30)
        
        batch_results = await phone_validator.validate_batch(test_phones, max_concurrent=5)
        
        print(f"Batch processed {len(batch_results)} phone numbers")
        valid_count = sum(1 for r in batch_results if r.is_valid)
        dnc_count = sum(1 for r in batch_results if r.dnc_flag)
        mobile_count = sum(1 for r in batch_results if r.line_type == "mobile")
        
        print(f"  ✅ Valid phones: {valid_count}")
        print(f"  🚫 DNC flagged: {dnc_count}")
        print(f"  📱 Mobile numbers: {mobile_count}")
        print(f"  🎯 Average confidence: {sum(r.confidence_score for r in batch_results) / len(batch_results):.2f}")
        
        # Cache statistics
        cache_stats = phone_validator.get_cache_stats()
        print(f"  💾 Cache size: {cache_stats['cache_size']}")
        print(f"  ⏰ Cache TTL: {cache_stats['cache_ttl_hours']} hours")
        
        # DNC registry statistics
        dnc_stats = phone_validator.dnc_checker.get_dnc_stats()
        print(f"  📋 DNC Registry size: {dnc_stats['total_numbers']}")
        
        print()
        
    except Exception as e:
        print(f"❌ Phone validation demo failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True


async def demo_validation_integration():
    """Demo validation integration with sample lead data."""
    print("🔗 Validation Integration Demo")
    print("=" * 40)
    
    # Sample lead data
    sample_leads = [
        {
            "first_name": "John",
            "last_name": "Doe",
            "email": "john.doe@gmail.com",
            "phone": "+1-555-123-4567",
            "company": "TechCorp Inc"
        },
        {
            "first_name": "Jane",
            "last_name": "Smith",
            "email": "jane.smith@yahoo.com",
            "phone": "(555) 987-6543",
            "company": "Innovation Labs"
        },
        {
            "first_name": "Bob",
            "last_name": "Johnson",
            "email": "bob@10minutemail.com",  # Disposable
            "phone": "555-111-2222",
            "company": "StartupXYZ"
        }
    ]
    
    try:
        # Create validators
        print("🔧 Creating validators...")
        email_validator = await create_email_validator()
        phone_validator = await create_phone_validator()
        
        print("✅ Validators created successfully")
        print()
        
        # Process each lead
        for i, lead in enumerate(sample_leads, 1):
            print(f"📋 Lead {i}: {lead['first_name']} {lead['last_name']}")
            print("-" * 50)
            
            # Validate email
            print(f"📧 Email: {lead['email']}")
            email_result = await email_validator.validate_email(lead['email'])
            print(f"  Status: {'✅ Valid' if email_result.is_valid_format else '❌ Invalid'}")
            print(f"  Disposable: {'🚫 Yes' if email_result.is_disposable else '✅ No'}")
            print(f"  MX: {email_result.mx_status}")
            print(f"  SMTP: {email_result.smtp_status}")
            print(f"  Confidence: {email_result.confidence_score:.2f}")
            
            # Validate phone
            print(f"📱 Phone: {lead['phone']}")
            phone_result = await phone_validator.validate_phone(lead['phone'])
            print(f"  Status: {'✅ Valid' if phone_result.is_valid else '❌ Invalid'}")
            print(f"  E.164: {phone_result.e164}")
            print(f"  Carrier: {phone_result.carrier or 'Unknown'}")
            print(f"  Line Type: {phone_result.line_type}")
            print(f"  DNC: {'🚫 Yes' if phone_result.dnc_flag else '✅ No'}")
            print(f"  Confidence: {phone_result.confidence_score:.2f}")
            
            # Overall lead quality score
            overall_confidence = (email_result.confidence_score + phone_result.confidence_score) / 2
            print(f"🎯 Overall Lead Quality: {overall_confidence:.2f}")
            
            if overall_confidence >= 0.8:
                quality = "🟢 High Quality"
            elif overall_confidence >= 0.6:
                quality = "🟡 Medium Quality"
            else:
                quality = "🔴 Low Quality"
            
            print(f"  Quality Rating: {quality}")
            print()
        
        print("✅ Validation integration demo completed!")
        
    except Exception as e:
        print(f"❌ Validation integration demo failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True


async def main():
    """Main demo function."""
    print("🎯 CrokBot Validation & Cleaning Demo")
    print("=" * 50)
    print()
    
    # Run email validation demo
    print("Starting email validation demo...")
    email_success = await demo_email_validation()
    
    if email_success:
        print("✅ Email validation demo completed successfully!")
    else:
        print("❌ Email validation demo failed!")
    
    print("\n" + "=" * 50 + "\n")
    
    # Run phone validation demo
    print("Starting phone validation demo...")
    phone_success = await demo_phone_validation()
    
    if phone_success:
        print("✅ Phone validation demo completed successfully!")
    else:
        print("❌ Phone validation demo failed!")
    
    print("\n" + "=" * 50 + "\n")
    
    # Run integration demo
    print("Starting validation integration demo...")
    integration_success = await demo_validation_integration()
    
    if integration_success:
        print("✅ Validation integration demo completed successfully!")
    else:
        print("❌ Validation integration demo failed!")
    
    print("\n" + "=" * 50)
    
    # Summary
    all_success = email_success and phone_success and integration_success
    
    if all_success:
        print("🎉 All validation demos completed successfully!")
        print("\n🚀 The validation system is ready for production use!")
    else:
        print("⚠️  Some validation demos failed. Check the output above.")
    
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
