#!/usr/bin/env python3
"""
Demo script for Phase 7 - Export & Routing.
"""

import asyncio
import json
import sys
from pathlib import Path
from datetime import datetime

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from packages.export import create_export_manager, CSVFormat
from packages.validation import create_email_validator, create_phone_validator


async def demo_export_manager():
    """Demo the export manager system."""
    print("📊 Export Manager Demo")
    print("=" * 40)
    
    try:
        # Create export manager
        print("🔧 Creating export manager...")
        export_manager = await create_export_manager(
            export_directory="demo_exports",
            max_file_size_mb=50,
            enable_compression=False
        )
        
        print("✅ Export manager created successfully")
        print(f"📁 Export directory: {export_manager.export_directory}")
        print()
        
        # Create sample lead data with validation results
        print("📝 Creating sample lead data...")
        sample_leads = [
            {
                "lead_id": "lead_001",
                "first_name": "John",
                "last_name": "Doe",
                "email": "john.doe@gmail.com",
                "phone": "+1-555-123-4567",
                "company": "TechCorp Inc",
                "title": "Software Engineer",
                "source": "linkedin",
                "created_at": datetime.utcnow(),
                "email_validation": {
                    "mx_status": "valid",
                    "smtp_status": "safe",
                    "is_disposable": False,
                    "confidence_score": 0.95
                },
                "phone_validation": {
                    "e164": "+15551234567",
                    "line_type": "mobile",
                    "carrier": "AT&T",
                    "dnc_flag": False,
                    "confidence_score": 0.88
                }
            },
            {
                "lead_id": "lead_002",
                "first_name": "Jane",
                "last_name": "Smith",
                "email": "jane.smith@yahoo.com",
                "phone": None,  # No phone
                "company": "Innovation Labs",
                "title": "Product Manager",
                "source": "website",
                "created_at": datetime.utcnow(),
                "email_validation": {
                    "mx_status": "valid",
                    "smtp_status": "safe",
                    "is_disposable": False,
                    "confidence_score": 0.92
                },
                "phone_validation": None
            },
            {
                "lead_id": "lead_003",
                "first_name": "Bob",
                "last_name": "Johnson",
                "email": None,  # No email
                "phone": "+1-555-987-6543",
                "company": "StartupXYZ",
                "title": "CEO",
                "source": "email",
                "created_at": datetime.utcnow(),
                "email_validation": None,
                "phone_validation": {
                    "e164": "+15559876543",
                    "line_type": "landline",
                    "carrier": "Verizon",
                    "dnc_flag": False,
                    "confidence_score": 0.85
                }
            },
            {
                "lead_id": "lead_004",
                "first_name": "Alice",
                "last_name": "Brown",
                "email": "alice@10minutemail.com",  # Disposable
                "phone": "+1-555-111-2222",
                "company": "Test Company",
                "title": "Intern",
                "source": "manual_entry",
                "created_at": datetime.utcnow(),
                "email_validation": {
                    "mx_status": "valid",
                    "smtp_status": "risky",
                    "is_disposable": True,
                    "confidence_score": 0.45
                },
                "phone_validation": {
                    "e164": "+15551112222",
                    "line_type": "mobile",
                    "carrier": "T-Mobile",
                    "dnc_flag": True,  # DNC flagged
                    "confidence_score": 0.35
                }
            },
            {
                "lead_id": "lead_005",
                "first_name": "Charlie",
                "last_name": "Wilson",
                "email": "charlie.wilson@microsoft.com",
                "phone": "+1-555-333-4444",
                "company": "Microsoft Corporation",
                "title": "Senior Developer",
                "source": "crm",
                "created_at": datetime.utcnow(),
                "email_validation": {
                    "mx_status": "valid",
                    "smtp_status": "safe",
                    "is_disposable": False,
                    "confidence_score": 0.98
                },
                "phone_validation": {
                    "e164": "+15553334444",
                    "line_type": "mobile",
                    "carrier": "Sprint",
                    "dnc_flag": False,
                    "confidence_score": 0.92
                }
            }
        ]
        
        print(f"✅ Created {len(sample_leads)} sample leads")
        print()
        
        # Test individual export types
        print("🔍 Testing Individual Export Types")
        print("-" * 40)
        
        # Email-only export
        print("📧 Email-Only Export:")
        email_job_id = "demo_email_only"
        email_job = await export_manager.create_export_job(
            email_job_id,
            "email_only",
            filters={"email_validation.confidence_score": {"min": 0.7}},
            format_options={"include_header": True}
        )
        
        email_result = await export_manager.generate_csv_export(email_job_id, sample_leads)
        
        if email_result.success:
            print(f"  ✅ Export successful: {email_result.file_path}")
            print(f"  📊 Rows exported: {email_result.row_count}")
            print(f"  📁 File size: {email_result.file_size / 1024:.2f} KB")
            print(f"  ⏱️  Processing time: {email_result.processing_time:.2f}s")
        else:
            print(f"  ❌ Export failed: {email_result.error_message}")
        
        print()
        
        # Phone-only export
        print("📱 Phone-Only Export:")
        phone_job_id = "demo_phone_only"
        phone_job = await export_manager.create_export_job(
            phone_job_id,
            "phone_only",
            filters={"phone_validation.confidence_score": {"min": 0.8}},
            format_options={"include_header": True}
        )
        
        phone_result = await export_manager.generate_csv_export(phone_job_id, sample_leads)
        
        if phone_result.success:
            print(f"  ✅ Export successful: {phone_result.file_path}")
            print(f"  📊 Rows exported: {phone_result.row_count}")
            print(f"  📁 File size: {phone_result.file_size / 1024:.2f} KB")
            print(f"  ⏱️  Processing time: {phone_result.processing_time:.2f}s")
        else:
            print(f"  ❌ Export failed: {phone_result.error_message}")
        
        print()
        
        # Email+Phone export
        print("📧📱 Email+Phone Export:")
        combined_job_id = "demo_email_phone"
        combined_job = await export_manager.create_export_job(
            combined_job_id,
            "email_phone",
            filters={},  # No filters
            format_options={"include_header": True}
        )
        
        combined_result = await export_manager.generate_csv_export(combined_job_id, sample_leads)
        
        if combined_result.success:
            print(f"  ✅ Export successful: {combined_result.file_path}")
            print(f"  📊 Rows exported: {combined_result.row_count}")
            print(f"  📁 File size: {combined_result.file_size / 1024:.2f} KB")
            print(f"  ⏱️  Processing time: {combined_result.processing_time:.2f}s")
        else:
            print(f"  ❌ Export failed: {combined_result.error_message}")
        
        print()
        
        # Test batch export of all formats
        print("📦 Batch Export All Formats:")
        print("-" * 30)
        
        batch_job_id = "demo_batch_all"
        batch_results = await export_manager.generate_all_formats(batch_job_id, sample_leads)
        
        for export_type, result in batch_results.items():
            if result.success:
                print(f"  ✅ {export_type}: {result.row_count} rows, {result.file_size / 1024:.2f} KB")
            else:
                print(f"  ❌ {export_type}: {result.error_message}")
        
        print()
        
        # Test custom CSV format
        print("🎨 Custom CSV Format Demo:")
        print("-" * 30)
        
        custom_format = CSVFormat(
            delimiter=";",
            quotechar="'",
            quoting=1,  # QUOTE_ALL
            encoding="utf-8",
            include_header=True,
            date_format="%Y-%m-%d",
            null_value="N/A",
            boolean_true="YES",
            boolean_false="NO"
        )
        
        custom_job_id = "demo_custom_format"
        custom_job = await export_manager.create_export_job(
            custom_job_id,
            "email_only",
            filters={"email_validation.confidence_score": {"min": 0.5}}
        )
        
        custom_result = await export_manager.generate_csv_export(
            custom_job_id, sample_leads, custom_format
        )
        
        if custom_result.success:
            print(f"  ✅ Custom format export: {custom_result.file_path}")
            print(f"  📊 Rows exported: {custom_result.row_count}")
            print(f"  🎨 Format: semicolon delimiter, quoted fields")
        else:
            print(f"  ❌ Custom format export failed: {custom_result.error_message}")
        
        print()
        
        # Test filtering capabilities
        print("🔍 Advanced Filtering Demo:")
        print("-" * 30)
        
        # High confidence leads only
        high_conf_job_id = "demo_high_confidence"
        high_conf_job = await export_manager.create_export_job(
            high_conf_job_id,
            "email_phone",
            filters={
                "email_validation.confidence_score": {"min": 0.9},
                "phone_validation.confidence_score": {"min": 0.9},
                "source": {"in": ["linkedin", "crm"]}
            }
        )
        
        high_conf_result = await export_manager.generate_csv_export(high_conf_job_id, sample_leads)
        
        if high_conf_result.success:
            print(f"  ✅ High confidence export: {high_conf_result.row_count} rows")
            print(f"  🎯 Filters: email≥0.9, phone≥0.9, source in [linkedin, crm]")
        else:
            print(f"  ❌ High confidence export failed: {high_conf_result.error_message}")
        
        print()
        
        # Get export statistics
        print("📊 Export Statistics:")
        print("-" * 20)
        
        stats = export_manager.get_export_statistics()
        print(f"  Total exports: {stats['total_exports']}")
        print(f"  Successful: {stats['successful_exports']}")
        print(f"  Failed: {stats['failed_exports']}")
        print(f"  Total rows: {stats['total_rows_exported']}")
        print(f"  Total size: {stats['total_file_size_mb']:.2f} MB")
        print(f"  Active jobs: {stats['active_jobs']}")
        print(f"  Completed jobs: {stats['completed_jobs']}")
        
        print()
        
        # List all export jobs
        print("📋 All Export Jobs:")
        print("-" * 20)
        
        all_jobs = export_manager.list_export_jobs()
        for job in all_jobs:
            status_icon = "✅" if job.status == "completed" else "⏳" if job.status == "pending" else "❌"
            print(f"  {status_icon} {job.job_id} ({job.export_type}) - {job.status}")
            if job.row_count is not None:
                print(f"     📊 {job.row_count} rows, {job.file_size / 1024:.2f} KB")
        
        print()
        
        return True
        
    except Exception as e:
        print(f"❌ Export manager demo failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def demo_file_validation():
    """Demo file validation capabilities."""
    print("🔍 File Validation Demo")
    print("=" * 40)
    
    try:
        # Create export manager
        export_manager = await create_export_manager(export_directory="demo_exports")
        
        # Create a test export
        test_data = [
            {"name": "Test User", "email": "test@example.com", "phone": "123-456-7890"}
        ]
        
        test_job_id = "validation_test"
        await export_manager.create_export_job(test_job_id, "email_phone")
        result = await export_manager.generate_csv_export(test_job_id, test_data)
        
        if not result.success:
            print("❌ Failed to create test export for validation")
            return False
        
        print(f"✅ Created test export: {result.file_path}")
        print()
        
        # Validate the export file
        print("🔍 Validating export file...")
        validation_result = export_manager.validate_export_file(result.file_path)
        
        if validation_result["valid"]:
            print("✅ File validation passed")
            print(f"  📁 File path: {validation_result['file_path']}")
            print(f"  📊 File size: {validation_result['file_size_mb']} MB")
            print(f"  📋 Row count: {validation_result['row_count']}")
            print(f"  🏷️  Headers: {validation_result['header_count']}")
            print(f"  📝 Sample headers: {', '.join(validation_result['headers'])}")
            
            if validation_result['sample_data']:
                print(f"  📄 Sample data: {validation_result['sample_data'][0]}")
        else:
            print("❌ File validation failed")
            print(f"  Error: {validation_result['error']}")
            if 'validation_errors' in validation_result:
                for error in validation_result['validation_errors']:
                    print(f"  ⚠️  {error}")
        
        print()
        
        return True
        
    except Exception as e:
        print(f"❌ File validation demo failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def demo_integration():
    """Demo integration with validation systems."""
    print("🔗 Integration Demo")
    print("=" * 40)
    
    try:
        # Create all components
        print("🔧 Creating integrated components...")
        
        export_manager = await create_export_manager(export_directory="demo_integrations")
        email_validator = await create_email_validator()
        phone_validator = await create_phone_validator()
        
        print("✅ All components created successfully")
        print()
        
        # Sample raw lead data
        print("📋 Processing raw lead data...")
        raw_leads = [
            {
                "first_name": "Integration",
                "last_name": "Test",
                "email": "integration.test@gmail.com",
                "phone": "+1-555-999-8888",
                "company": "Integration Corp",
                "title": "Test Engineer"
            }
        ]
        
        # Step 1: Validate leads
        print("🔍 Step 1: Lead Validation")
        print("-" * 30)
        
        validated_leads = []
        for lead in raw_leads:
            # Validate email
            email_result = await email_validator.validate_email(lead['email'])
            
            # Validate phone
            phone_result = await phone_validator.validate_phone(lead['phone'])
            
            # Create validated lead
            validated_lead = {
                **lead,
                "email_validation": {
                    "mx_status": email_result.mx_status,
                    "smtp_status": email_result.smtp_status,
                    "is_disposable": email_result.is_disposable,
                    "confidence_score": email_result.confidence_score
                },
                "phone_validation": {
                    "e164": phone_result.e164,
                    "line_type": phone_result.line_type,
                    "carrier": phone_result.carrier,
                    "dnc_flag": phone_result.dnc_flag,
                    "confidence_score": phone_result.confidence_score
                },
                "validation_timestamp": datetime.utcnow().isoformat()
            }
            
            validated_leads.append(validated_lead)
            
            print(f"Lead: {lead['first_name']} {lead['last_name']}")
            print(f"  📧 Email: {email_result.mx_status} / {email_result.smtp_status} (conf: {email_result.confidence_score:.2f})")
            print(f"  📱 Phone: {phone_result.line_type} / {phone_result.carrier} (conf: {phone_result.confidence_score:.2f})")
        
        print()
        
        # Step 2: Generate exports
        print("📊 Step 2: Generate Exports")
        print("-" * 30)
        
        # Generate all three formats
        export_results = await export_manager.generate_all_formats("integration_demo", validated_leads)
        
        for export_type, result in export_results.items():
            if result.success:
                print(f"✅ {export_type}: {result.row_count} rows exported")
                print(f"   📁 File: {result.file_path}")
                print(f"   📊 Size: {result.file_size / 1024:.2f} KB")
            else:
                print(f"❌ {export_type}: {result.error_message}")
        
        print()
        
        # Step 3: Validate exports
        print("🔍 Step 3: Export Validation")
        print("-" * 30)
        
        for export_type, result in export_results.items():
            if result.success:
                print(f"Validating {export_type}...")
                validation = export_manager.validate_export_file(result.file_path)
                
                if validation["valid"]:
                    print(f"  ✅ Valid: {validation['row_count']} rows, {validation['file_size_mb']:.2f} MB")
                else:
                    print(f"  ❌ Invalid: {validation['error']}")
        
        print()
        
        # Summary
        print("🎯 Integration Summary:")
        print("-" * 20)
        
        total_leads = len(raw_leads)
        total_exports = len(export_results)
        successful_exports = sum(1 for r in export_results.values() if r.success)
        
        print(f"  📋 Raw leads processed: {total_leads}")
        print(f"  ✅ Validated leads: {len(validated_leads)}")
        print(f"  📊 Export jobs created: {total_exports}")
        print(f"  ✅ Successful exports: {successful_exports}")
        print(f"  📁 Export directory: {export_manager.export_directory}")
        
        return True
        
    except Exception as e:
        print(f"❌ Integration demo failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """Main demo function."""
    print("🎯 CrokBot Phase 7 - Export & Routing Demo")
    print("=" * 70)
    print()
    
    # Run export manager demo
    print("Starting export manager demo...")
    export_success = await demo_export_manager()
    
    if export_success:
        print("✅ Export manager demo completed successfully!")
    else:
        print("❌ Export manager demo failed!")
    
    print("\n" + "=" * 70 + "\n")
    
    # Run file validation demo
    print("Starting file validation demo...")
    validation_success = await demo_file_validation()
    
    if validation_success:
        print("✅ File validation demo completed successfully!")
    else:
        print("❌ File validation demo failed!")
    
    print("\n" + "=" * 70 + "\n")
    
    # Run integration demo
    print("Starting integration demo...")
    integration_success = await demo_integration()
    
    if integration_success:
        print("✅ Integration demo completed successfully!")
    else:
        print("❌ Integration demo failed!")
    
    print("\n" + "=" * 70)
    
    # Summary
    all_success = export_success and validation_success and integration_success
    
    if all_success:
        print("🎉 All Phase 7 demos completed successfully!")
        print("\n🚀 The export and routing system is ready for production!")
        print("\n🎯 Key capabilities demonstrated:")
        print("  ✅ Three CSV formats (email_only, phone_only, email_phone)")
        print("  ✅ Job-based export management")
        print("  ✅ Advanced filtering and data processing")
        print("  ✅ File validation and quality assurance")
        print("  ✅ Integration with validation systems")
        print("  ✅ Comprehensive export statistics")
    else:
        print("⚠️  Some Phase 7 demos failed. Check the output above.")
    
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
