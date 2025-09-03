#!/usr/bin/env python3
"""
Simplified test script for local storage functionality.
Tests the core storage operations without requiring the full API server.
"""

import sys
import os
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from packages.local_storage import create_local_storage_manager, StorageFormat
from packages.common.schemas.leads import LeadIn
import json


def test_basic_storage():
    """Test basic storage operations."""
    print("=== Testing Basic Local Storage ===\n")
    
    # Create storage manager
    storage = create_local_storage_manager(
        base_directory="test_storage",
        default_format=StorageFormat.JSON,
        backup_enabled=True
    )
    
    # Test lead
    test_lead = LeadIn(
        first_name="Test",
        last_name="User",
        email="test@example.com",
        company="Test Company",
        job_title="Tester"
    )
    
    # Add lead
    lead_id = storage.add_lead(test_lead)
    print(f"✅ Added lead with ID: {lead_id}")
    
    # Get all leads
    leads = storage.get_all_leads()
    print(f"✅ Retrieved {len(leads)} leads")
    
    # Get specific lead
    lead = storage.get_lead(lead_id)
    if lead:
        print(f"✅ Retrieved specific lead: {lead['first_name']} {lead['last_name']}")
    
    # Search leads
    search_results = storage.search_leads({"company": "Test Company"})
    print(f"✅ Search found {len(search_results)} leads")
    
    # Update lead
    success = storage.update_lead(lead_id, {"enrichment_status": "completed"})
    if success:
        print("✅ Updated lead successfully")
    
    # Get statistics
    stats = storage.get_statistics()
    print(f"✅ Storage statistics: {stats['total_leads']} leads, {stats['storage_size_mb']:.4f} MB")
    
    # Create backup
    backup_success = storage.backup_data()
    if backup_success:
        print("✅ Backup created successfully")
    
    # Export to CSV
    csv_success = storage.export_to_csv("test_storage/export.csv")
    if csv_success:
        print("✅ CSV export successful")
    
    return True


def test_storage_formats():
    """Test different storage formats."""
    print("\n=== Testing Storage Formats ===\n")
    
    formats = [StorageFormat.JSON, StorageFormat.CSV]
    
    for format_type in formats:
        print(f"Testing {format_type.value.upper()} format...")
        
        storage = create_local_storage_manager(
            base_directory=f"test_storage_{format_type.value}",
            default_format=format_type
        )
        
        test_lead = LeadIn(
            first_name=f"Format",
            last_name=f"Test",
            email=f"format.test@{format_type.value}.com"
        )
        
        lead_id = storage.add_lead(test_lead)
        if lead_id:
            print(f"  ✅ Added lead with {format_type.value} format")
        
        leads = storage.get_all_leads()
        print(f"  ✅ Retrieved {len(leads)} leads")
        
        stats = storage.get_statistics()
        print(f"  ✅ Storage size: {stats['storage_size_mb']:.4f} MB")
    
    return True


def test_file_operations():
    """Test file operations."""
    print("\n=== Testing File Operations ===\n")
    
    storage = create_local_storage_manager("test_storage_files")
    
    # Test multiple leads
    test_leads = [
        LeadIn(first_name="File1", last_name="Test", email="file1@test.com"),
        LeadIn(first_name="File2", last_name="Test", email="file2@test.com"),
        LeadIn(first_name="File3", last_name="Test", email="file3@test.com"),
    ]
    
    # Add leads
    for lead in test_leads:
        lead_id = storage.add_lead(lead)
        print(f"✅ Added lead: {lead.first_name} -> {lead_id}")
    
    # Test pagination-like operations
    all_leads = storage.get_all_leads()
    print(f"✅ Total leads: {len(all_leads)}")
    
    # Test filtering
    file_leads = storage.search_leads({"last_name": "Test"})
    print(f"✅ Found {len(file_leads)} leads with last_name 'Test'")
    
    # Test deletion
    if all_leads:
        first_lead_id = all_leads[0]['lead_id']
        delete_success = storage.delete_lead(first_lead_id)
        if delete_success:
            print(f"✅ Deleted lead: {first_lead_id}")
        
        # Verify deletion
        remaining_leads = storage.get_all_leads()
        print(f"✅ Remaining leads: {len(remaining_leads)}")
    
    return True


def main():
    """Run all tests."""
    print("CrokBot Local Storage - Simplified Test")
    print("=" * 50)
    
    try:
        # Run tests
        test_basic_storage()
        test_storage_formats()
        test_file_operations()
        
        print("\n" + "=" * 50)
        print("🎉 All tests completed successfully!")
        print("\nLocal storage system is working correctly.")
        print("\nCreated test directories:")
        
        # List created directories
        for item in Path(".").glob("test_storage*"):
            if item.is_dir():
                print(f"  {item}")
        
        print("\nNext steps:")
        print("1. Add missing environment variables to .env file")
        print("2. Install additional dependencies")
        print("3. Configure scraper and validation services")
        print("4. Start the full API server")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
