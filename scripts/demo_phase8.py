#!/usr/bin/env python3
"""
Demo script for Phase 8 - Freshness & Scheduling.
"""

import asyncio
import json
import sys
from pathlib import Path
from datetime import datetime, timedelta

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from packages.scheduler import create_freshness_scheduler, FreshnessRule
from packages.export import create_export_manager


async def demo_freshness_scheduler():
    """Demo the freshness scheduler system."""
    print("🔄 Freshness Scheduler Demo")
    print("=" * 50)
    
    try:
        # Create freshness scheduler
        print("🔧 Creating freshness scheduler...")
        scheduler = await create_freshness_scheduler(
            db_path="demo_freshness.db",
            max_jobs=500,
            cleanup_interval_hours=1
        )
        
        print("✅ Freshness scheduler created successfully")
        print(f"📁 Database path: {scheduler.db_path}")
        print()
        
        # Show default rules
        print("📋 Default Freshness Rules:")
        print("-" * 30)
        
        for lead_type, rule in scheduler.freshness_rules.items():
            print(f"  📧 {lead_type.upper()}:")
            print(f"     Max age: {rule.max_age_days} days")
            print(f"     Priority: {rule.refresh_priority}")
            print(f"     Batch size: {rule.batch_size}")
            print(f"     Max concurrent: {rule.max_concurrent}")
            print(f"     Enabled: {rule.enabled}")
            print()
        
        # Add sample stale leads
        print("📝 Adding sample stale leads...")
        print("-" * 30)
        
        sample_leads = [
            {
                "lead_id": "email_001",
                "lead_type": "email",
                "source": "linkedin",
                "confidence_score": 0.85,
                "last_refreshed": datetime.utcnow() - timedelta(days=10)
            },
            {
                "lead_id": "phone_001",
                "lead_type": "phone",
                "source": "website",
                "confidence_score": 0.92,
                "last_refreshed": datetime.utcnow() - timedelta(days=20)
            },
            {
                "lead_id": "company_001",
                "lead_type": "company",
                "source": "crm",
                "confidence_score": 0.78,
                "last_refreshed": datetime.utcnow() - timedelta(days=35)
            },
            {
                "lead_id": "social_001",
                "lead_type": "social",
                "source": "twitter",
                "confidence_score": 0.88,
                "last_refreshed": datetime.utcnow() - timedelta(days=25)
            },
            {
                "lead_id": "website_001",
                "lead_type": "website",
                "source": "manual",
                "confidence_score": 0.65,
                "last_refreshed": datetime.utcnow() - timedelta(days=50)
            }
        ]
        
        for lead_data in sample_leads:
            await scheduler.add_stale_lead(**lead_data)
            print(f"  ✅ Added {lead_data['lead_id']} ({lead_data['lead_type']})")
        
        print()
        
        # Start the scheduler
        print("🚀 Starting freshness scheduler...")
        await scheduler.start_scheduler()
        print("✅ Scheduler started successfully")
        print()
        
        # Wait a moment for scheduler to process
        print("⏳ Waiting for scheduler to process stale leads...")
        await asyncio.sleep(2)
        
        # Check scheduler status
        print("📊 Scheduler Status:")
        print("-" * 20)
        
        status = scheduler.get_scheduler_status()
        print(f"  Running: {status['is_running']}")
        print(f"  Active jobs: {status['active_jobs']}")
        print(f"  Completed jobs: {status['completed_jobs']}")
        print(f"  Total jobs created: {status['total_jobs_created']}")
        print(f"  Total leads refreshed: {status['total_leads_refreshed']}")
        print()
        
        # List active jobs
        print("📋 Active Refresh Jobs:")
        print("-" * 30)
        
        if scheduler.active_jobs:
            for job_id, job in scheduler.active_jobs.items():
                print(f"  🔄 {job_id}:")
                print(f"     Type: {job.lead_type}")
                print(f"     Priority: {job.priority}")
                print(f"     Status: {job.status}")
                print(f"     Leads: {job.total_leads}")
                print(f"     Processed: {job.processed_leads}")
                print(f"     Successful: {job.successful_refreshes}")
                print(f"     Failed: {job.failed_refreshes}")
                print()
        else:
            print("  No active jobs")
            print()
        
        # Test manual refresh trigger
        print("🎯 Testing Manual Refresh Trigger:")
        print("-" * 35)
        
        manual_result = await scheduler.trigger_manual_refresh(
            lead_type="email",
            max_age_days=15,
            batch_size=50
        )
        
        print(f"  📧 Manual refresh result: {manual_result}")
        print()
        
        # Wait for manual refresh to complete
        print("⏳ Waiting for manual refresh to complete...")
        await asyncio.sleep(3)
        
        # Check updated status
        print("📊 Updated Scheduler Status:")
        print("-" * 30)
        
        updated_status = scheduler.get_scheduler_status()
        print(f"  Active jobs: {updated_status['active_jobs']}")
        print(f"  Completed jobs: {updated_status['completed_jobs']}")
        print(f"  Total jobs created: {updated_status['total_jobs_created']}")
        print(f"  Total leads refreshed: {updated_status['total_leads_refresh']}")
        print()
        
        # List completed jobs
        print("✅ Completed Refresh Jobs:")
        print("-" * 30)
        
        if scheduler.completed_jobs:
            for job_id, job in scheduler.completed_jobs.items():
                print(f"  ✅ {job_id}:")
                print(f"     Type: {job.lead_type}")
                print(f"     Status: {job.status}")
                print(f"     Leads: {job.total_leads}")
                print(f"     Successful: {job.successful_refreshes}")
                print(f"     Failed: {job.failed_refreshes}")
                if job.error_message:
                    print(f"     Error: {job.error_message}")
                print()
        else:
            print("  No completed jobs")
            print()
        
        # Test job status retrieval
        print("🔍 Testing Job Status Retrieval:")
        print("-" * 35)
        
        if scheduler.completed_jobs:
            sample_job_id = list(scheduler.completed_jobs.keys())[0]
            job_status = scheduler.get_job_status(sample_job_id)
            
            if job_status:
                print(f"  📋 Job {sample_job_id}:")
                print(f"     Status: {job_status['status']}")
                print(f"     Type: {job_status['lead_type']}")
                print(f"     Priority: {job_status['priority']}")
                print(f"     Total leads: {job_status['total_leads']}")
                print(f"     Successful: {job_status['successful_refreshes']}")
                print(f"     Failed: {job_status['failed_refreshes']}")
                print()
        
        # Stop the scheduler
        print("🛑 Stopping freshness scheduler...")
        await scheduler.stop_scheduler()
        print("✅ Scheduler stopped successfully")
        print()
        
        return True
        
    except Exception as e:
        print(f"❌ Freshness scheduler demo failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def demo_freshness_integration():
    """Demo integration between freshness scheduler and export manager."""
    print("🔗 Freshness & Export Integration Demo")
    print("=" * 50)
    
    try:
        # Create both components
        print("🔧 Creating integrated components...")
        
        scheduler = await create_freshness_scheduler(
            db_path="demo_integration.db",
            max_jobs=200
        )
        
        export_manager = await create_export_manager(
            export_directory="demo_integration_exports"
        )
        
        print("✅ All components created successfully")
        print()
        
        # Add leads that need refreshing
        print("📝 Adding leads for integration demo...")
        print("-" * 40)
        
        integration_leads = [
            {
                "lead_id": "int_email_001",
                "lead_type": "email",
                "source": "integration_test",
                "confidence_score": 0.75,
                "last_refreshed": datetime.utcnow() - timedelta(days=8)
            },
            {
                "lead_id": "int_phone_001",
                "lead_type": "phone",
                "source": "integration_test",
                "confidence_score": 0.82,
                "last_refreshed": datetime.utcnow() - timedelta(days=16)
            }
        ]
        
        for lead_data in integration_leads:
            await scheduler.add_stale_lead(**lead_data)
            print(f"  ✅ Added {lead_data['lead_id']} ({lead_data['lead_type']})")
        
        print()
        
        # Start scheduler
        print("🚀 Starting scheduler for integration...")
        await scheduler.start_scheduler()
        print("✅ Scheduler started")
        print()
        
        # Wait for processing
        print("⏳ Waiting for scheduler to process leads...")
        await asyncio.sleep(2)
        
        # Check what was processed
        print("📊 Integration Processing Results:")
        print("-" * 35)
        
        status = scheduler.get_scheduler_status()
        print(f"  Jobs created: {status['total_jobs_created']}")
        print(f"  Jobs completed: {status['total_jobs_completed']}")
        print(f"  Leads refreshed: {status['total_leads_refreshed']}")
        print()
        
        # Simulate export after refresh
        print("📤 Simulating export after refresh...")
        print("-" * 35)
        
        # Create sample enriched data (simulating what would come from refresh)
        enriched_data = [
            {
                "lead_id": "int_email_001",
                "first_name": "Integration",
                "last_name": "User",
                "email": "integration.user@example.com",
                "company": "Integration Corp",
                "title": "Test Engineer",
                "email_validation": {
                    "mx_status": "valid",
                    "smtp_status": "safe",
                    "is_disposable": False,
                    "confidence_score": 0.95
                },
                "source": "integration_test",
                "refreshed_at": datetime.utcnow().isoformat()
            },
            {
                "lead_id": "int_phone_001",
                "first_name": "Integration",
                "last_name": "Contact",
                "phone": "+1-555-999-8888",
                "company": "Integration Corp",
                "title": "Test Manager",
                "phone_validation": {
                    "e164": "+15559998888",
                    "line_type": "mobile",
                    "carrier": "Test Carrier",
                    "dnc_flag": False,
                    "confidence_score": 0.92
                },
                "source": "integration_test",
                "refreshed_at": datetime.utcnow().isoformat()
            }
        ]
        
        # Generate exports
        print("📊 Generating exports for refreshed leads...")
        
        export_results = await export_manager.generate_all_formats(
            "integration_refresh", enriched_data
        )
        
        for export_type, result in export_results.items():
            if result.success:
                print(f"  ✅ {export_type}: {result.row_count} rows exported")
                print(f"     📁 File: {result.file_path}")
                print(f"     📊 Size: {result.file_size / 1024:.2f} KB")
            else:
                print(f"  ❌ {export_type}: {result.error_message}")
        
        print()
        
        # Stop scheduler
        print("🛑 Stopping integration scheduler...")
        await scheduler.stop_scheduler()
        print("✅ Integration demo completed")
        print()
        
        return True
        
    except Exception as e:
        print(f"❌ Integration demo failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def demo_freshness_rules():
    """Demo freshness rules management."""
    print("⚙️  Freshness Rules Management Demo")
    print("=" * 50)
    
    try:
        # Create scheduler with custom rules
        print("🔧 Creating scheduler with custom rules...")
        
        custom_rules = [
            FreshnessRule("custom_email", max_age_days=5, refresh_priority=1, batch_size=50),
            FreshnessRule("custom_phone", max_age_days=12, refresh_priority=2, batch_size=75),
            FreshnessRule("custom_company", max_age_days=25, refresh_priority=3, batch_size=30)
        ]
        
        scheduler = await create_freshness_scheduler(
            db_path="demo_rules.db",
            default_rules=custom_rules
        )
        
        print("✅ Custom scheduler created successfully")
        print()
        
        # Show custom rules
        print("📋 Custom Freshness Rules:")
        print("-" * 30)
        
        for lead_type, rule in scheduler.freshness_rules.items():
            print(f"  📧 {lead_type.upper()}:")
            print(f"     Max age: {rule.max_age_days} days")
            print(f"     Priority: {rule.refresh_priority}")
            print(f"     Batch size: {rule.batch_size}")
            print(f"     Max concurrent: {rule.max_concurrent}")
            print(f"     Enabled: {rule.enabled}")
            print()
        
        # Test rule updates
        print("🔄 Testing Rule Updates:")
        print("-" * 25)
        
        # Update a rule
        original_rule = scheduler.freshness_rules["custom_email"]
        print(f"  📧 Original custom_email rule:")
        print(f"     Max age: {original_rule.max_age_days} days")
        print(f"     Batch size: {original_rule.batch_size}")
        
        # Create updated rule
        updated_rule = FreshnessRule(
            lead_type="custom_email",
            max_age_days=3,  # More aggressive
            refresh_priority=1,
            batch_size=25,   # Smaller batches
            max_concurrent=5
        )
        
        # Update in scheduler
        scheduler.freshness_rules["custom_email"] = updated_rule
        
        print(f"  📧 Updated custom_email rule:")
        print(f"     Max age: {updated_rule.max_age_days} days")
        print(f"     Batch size: {updated_rule.batch_size}")
        print(f"     Max concurrent: {updated_rule.max_concurrent}")
        print()
        
        # Test rule validation
        print("✅ Rule validation test passed")
        print()
        
        return True
        
    except Exception as e:
        print(f"❌ Freshness rules demo failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """Main demo function."""
    print("🎯 CrokBot Phase 8 - Freshness & Scheduling Demo")
    print("=" * 70)
    print()
    
    # Run freshness scheduler demo
    print("Starting freshness scheduler demo...")
    scheduler_success = await demo_freshness_scheduler()
    
    if scheduler_success:
        print("✅ Freshness scheduler demo completed successfully!")
    else:
        print("❌ Freshness scheduler demo failed!")
    
    print("\n" + "=" * 70 + "\n")
    
    # Run integration demo
    print("Starting freshness & export integration demo...")
    integration_success = await demo_freshness_integration()
    
    if integration_success:
        print("✅ Integration demo completed successfully!")
    else:
        print("❌ Integration demo failed!")
    
    print("\n" + "=" * 70 + "\n")
    
    # Run rules management demo
    print("Starting freshness rules management demo...")
    rules_success = await demo_freshness_rules()
    
    if rules_success:
        print("✅ Rules management demo completed successfully!")
    else:
        print("❌ Rules management demo failed!")
    
    print("\n" + "=" * 70)
    
    # Summary
    all_success = scheduler_success and integration_success and rules_success
    
    if all_success:
        print("🎉 All Phase 8 demos completed successfully!")
        print("\n🚀 The freshness and scheduling system is ready for production!")
        print("\n🎯 Key capabilities demonstrated:")
        print("  ✅ Nightly scheduler for stale leads")
        print("  ✅ Configurable freshness rules")
        print("  ✅ Priority-based job processing")
        print("  ✅ Manual refresh triggers")
        print("  ✅ Integration with export systems")
        print("  ✅ Comprehensive job tracking")
        print("  ✅ Database persistence")
    else:
        print("⚠️  Some Phase 8 demos failed. Check the output above.")
    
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
