#!/usr/bin/env python3
"""
Demo script for CrokBot local storage functionality.
Shows how to store and manage leads locally without a database.
"""

import sys
import os
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from packages.local_storage import create_local_storage_manager, StorageFormat
from packages.common.schemas.leads import LeadIn, EnrichmentResult, ContactInfo, EmailContact, PhoneContact, Evidence, Demographics
from decimal import Decimal
from datetime import datetime
import json


def demo_basic_operations():
    """Demonstrate basic local storage operations."""
    print("=== Basic Local Storage Operations ===\n")
    
    # Create storage manager with JSON format
    storage = create_local_storage_manager(
        base_directory="demo_storage",
        default_format=StorageFormat.JSON,
        backup_enabled=True
    )
    
    # Create sample leads
    sample_leads = [
        LeadIn(
            first_name="John",
            last_name="Doe",
            email="john.doe@example.com",
            zip_code="12345",
            company="Tech Corp",
            job_title="Software Engineer"
        ),
        LeadIn(
            first_name="Jane",
            last_name="Smith",
            email="jane.smith@example.com",
            zip_code="67890",
            company="Data Inc",
            job_title="Data Scientist"
        ),
        LeadIn(
            first_name="Bob",
            last_name="Johnson",
            email="bob.johnson@example.com",
            zip_code="11111",
            company="Startup LLC",
            job_title="Product Manager"
        )
    ]
    
    # Add leads to storage
    print("Adding sample leads...")
    for lead in sample_leads:
        lead_id = storage.add_lead(lead)
        print(f"  Added lead: {lead.first_name} {lead.last_name} -> ID: {lead_id}")
    
    print()
    
    # Get all leads
    all_leads = storage.get_all_leads()
    print(f"Total leads in storage: {len(all_leads)}")
    
    # Search leads
    print("\nSearching for leads by company 'Tech Corp'...")
    tech_corp_leads = storage.get_leads_by_company("Tech Corp")
    for lead in tech_corp_leads:
        print(f"  Found: {lead['first_name']} {lead['last_name']} - {lead['company']}")
    
    # Get statistics
    stats = storage.get_statistics()
    print(f"\nStorage statistics:")
    print(f"  Total leads: {stats['total_leads']}")
    print(f"  Storage size: {stats['storage_size_mb']:.2f} MB")
    print(f"  Last updated: {stats['last_updated']}")
    
    return storage


def demo_enrichment_results():
    """Demonstrate storing enrichment results."""
    print("\n=== Enrichment Results Storage ===\n")
    
    storage = create_local_storage_manager("demo_storage")
    
    # Create a sample enrichment result
    enrichment_result = EnrichmentResult(
        lead_id="john_doe_enriched",
        normalized=LeadIn(
            first_name="John",
            last_name="Doe",
            email="john.doe@example.com",
            zip_code="12345",
            company="Tech Corp",
            job_title="Software Engineer"
        ),
        contacts={
            "email": [
                EmailContact(
                    value="john.doe@example.com",
                    normalized_value="john.doe@example.com",
                    validation_status="valid",
                    confidence_score=Decimal("0.95"),
                    mx_status="valid",
                    smtp_status="valid",
                    disposable_flag=False
                )
            ],
            "phone": [
                PhoneContact(
                    value="+1-555-123-4567",
                    normalized_value="+15551234567",
                    validation_status="valid",
                    confidence_score=Decimal("0.88"),
                    e164="+15551234567",
                    line_type="mobile",
                    carrier="Verizon",
                    dnc_flag=False
                )
            ]
        },
        demographics=Demographics(
            company={
                "name": "Tech Corp",
                "industry": "Technology",
                "size": "100-500 employees",
                "confidence": 0.92
            },
            job_title={
                "title": "Software Engineer",
                "level": "Mid-level",
                "confidence": 0.89
            }
        ),
        evidence=[
            Evidence(
                source="linkedin_scraper",
                url="https://linkedin.com/in/johndoe",
                captured_at=datetime.utcnow(),
                parsed_fields={
                    "company": "Tech Corp",
                    "job_title": "Software Engineer",
                    "location": "San Francisco, CA"
                },
                raw_snippet_hash="abc123",
                confidence_score=Decimal("0.92")
            )
        ],
        enrichment_status="completed",
        confidence_score=Decimal("0.90")
    )
    
    # Store the enrichment result
    success = storage.add_enrichment_result(enrichment_result)
    print(f"Stored enrichment result: {'Success' if success else 'Failed'}")
    
    # Retrieve and display the enriched lead
    enriched_lead = storage.get_lead("john_doe_enriched")
    if enriched_lead:
        print(f"\nRetrieved enriched lead:")
        print(f"  Name: {enriched_lead['first_name']} {enriched_lead['last_name']}")
        print(f"  Status: {enriched_lead['enrichment_status']}")
        print(f"  Confidence: {enriched_lead['confidence_score']}")
        print(f"  Contacts: {len(enriched_lead.get('contacts', {}))} types")
        print(f"  Evidence: {len(enriched_lead.get('evidence', []))} sources")


def demo_file_formats():
    """Demonstrate different file formats."""
    print("\n=== File Format Comparison ===\n")
    
    # Test different storage formats
    formats = [StorageFormat.JSON, StorageFormat.CSV, StorageFormat.PARQUET]
    
    for format_type in formats:
        print(f"Testing {format_type.value.upper()} format...")
        
        # Create storage with specific format
        storage = create_local_storage_manager(
            base_directory=f"demo_storage_{format_type.value}",
            default_format=format_type
        )
        
        # Add a test lead
        test_lead = LeadIn(
            first_name="Test",
            last_name="User",
            email="test@example.com",
            company="Test Company"
        )
        
        lead_id = storage.add_lead(test_lead)
        print(f"  Added lead with ID: {lead_id}")
        
        # Get statistics
        stats = storage.get_statistics()
        print(f"  Storage size: {stats['storage_size_mb']:.4f} MB")
        
        # Export to CSV for comparison
        if format_type != StorageFormat.CSV:
            csv_path = f"demo_storage_{format_type.value}/export.csv"
            storage.export_to_csv(csv_path)
            print(f"  Exported to CSV: {csv_path}")
        
        print()


def demo_backup_and_restore():
    """Demonstrate backup and restore functionality."""
    print("\n=== Backup and Restore ===\n")
    
    storage = create_local_storage_manager("demo_storage_backup")
    
    # Add some test data
    test_leads = [
        LeadIn(first_name="Backup", last_name="Test1", email="backup1@test.com"),
        LeadIn(first_name="Backup", last_name="Test2", email="backup2@test.com"),
    ]
    
    for lead in test_leads:
        storage.add_lead(lead)
    
    print(f"Added {len(test_leads)} test leads")
    
    # Create backup
    backup_success = storage.backup_data()
    print(f"Backup created: {'Success' if backup_success else 'Failed'}")
    
    # Check backup directory
    backup_dir = Path("demo_storage_backup/backups")
    if backup_dir.exists():
        backup_files = list(backup_dir.iterdir())
        print(f"Backup files: {len(backup_files)}")
        for backup in backup_files:
            print(f"  {backup.name}")


def demo_csv_import_export():
    """Demonstrate CSV import/export functionality."""
    print("\n=== CSV Import/Export ===\n")
    
    storage = create_local_storage_manager("demo_storage_csv")
    
    # Export current leads to CSV
    csv_path = "demo_storage_csv/leads_export.csv"
    export_success = storage.export_to_csv(csv_path)
    print(f"Export to CSV: {'Success' if export_success else 'Failed'}")
    
    # Import from CSV
    if Path(csv_path).exists():
        added, updated = storage.import_from_csv(csv_path, update_existing=True)
        print(f"Import from CSV: {added} added, {updated} updated")
    
    # Show final statistics
    stats = storage.get_statistics()
    print(f"Final lead count: {stats['total_leads']}")


def main():
    """Run all demos."""
    print("CrokBot Local Storage Demo")
    print("=" * 50)
    
    try:
        # Run all demo functions
        demo_basic_operations()
        demo_enrichment_results()
        demo_file_formats()
        demo_backup_and_restore()
        demo_csv_import_export()
        
        print("\n=== Demo Completed Successfully ===")
        print("\nLocal storage directories created:")
        
        # List created directories
        for item in Path(".").glob("demo_storage*"):
            if item.is_dir():
                print(f"  {item}")
        
        print("\nYou can now:")
        print("  1. View the stored leads in the demo_storage directories")
        print("  2. Check the backup files")
        print("  3. Examine the different file formats")
        print("  4. Use the storage manager in your own code")
        
    except Exception as e:
        print(f"\nDemo failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
