# CrokBot Local Storage

A file-based storage system for CrokBot that allows you to store leads locally without requiring a database.

## Features

- **Multiple File Formats**: Support for JSON, CSV, and Parquet storage
- **Automatic Backups**: Configurable backup system with rotation
- **Search & Filtering**: Find leads by various criteria
- **Import/Export**: CSV import/export functionality
- **API Endpoints**: RESTful API for all storage operations
- **No Database Required**: Pure file-based storage

## Quick Start

### Basic Usage

```python
from packages.local_storage import create_local_storage_manager, StorageFormat

# Create storage manager
storage = create_local_storage_manager(
    base_directory="my_leads",
    default_format=StorageFormat.JSON,
    backup_enabled=True
)

# Add a lead
from packages.common.schemas.leads import LeadIn

lead = LeadIn(
    first_name="John",
    last_name="Doe",
    email="john.doe@example.com",
    company="Tech Corp"
)

lead_id = storage.add_lead(lead)
print(f"Added lead with ID: {lead_id}")

# Get all leads
all_leads = storage.get_all_leads()
print(f"Total leads: {len(all_leads)}")

# Search leads
tech_leads = storage.get_leads_by_company("Tech Corp")
print(f"Found {len(tech_leads)} leads from Tech Corp")
```

### API Usage

The local storage system provides REST API endpoints:

```bash
# Health check
curl http://localhost:8000/api/v1/local-storage/health

# Add a lead
curl -X POST http://localhost:8000/api/v1/local-storage/leads \
  -H "Content-Type: application/json" \
  -d '{"first_name":"Jane","last_name":"Smith","email":"jane@example.com"}'

# Get all leads
curl http://localhost:8000/api/v1/local-storage/leads

# Search leads
curl "http://localhost:8000/api/v1/local-storage/search?company=Tech%20Corp"

# Export to CSV
curl -X POST http://localhost:8000/api/v1/local-storage/export/csv \
  -F "file_name=leads_export.csv"

# Create backup
curl -X POST http://localhost:8000/api/v1/local-storage/backup
```

## Storage Formats

### JSON Format
- **Pros**: Human-readable, preserves data types, supports nested structures
- **Cons**: Larger file size, slower for large datasets
- **Best for**: Development, debugging, small to medium datasets

### CSV Format
- **Pros**: Universal compatibility, compact, fast processing
- **Cons**: Limited data types, no nested structures
- **Best for**: Data exchange, spreadsheet applications, large datasets

### Parquet Format
- **Pros**: Columnar storage, compression, fast queries
- **Cons**: Binary format, requires pandas, larger memory usage
- **Best for**: Analytics, large datasets, frequent queries

## Configuration

### Environment Variables

```bash
# Storage directory
LOCAL_STORAGE_DIR=./my_leads

# Storage format
LOCAL_STORAGE_FORMAT=json

# Backup settings
LOCAL_STORAGE_BACKUP=true
LOCAL_STORAGE_MAX_BACKUPS=5

# File size limits
LOCAL_STORAGE_MAX_FILE_SIZE_MB=100

# CSV settings
LOCAL_STORAGE_CSV_ENCODING=utf-8
LOCAL_STORAGE_CSV_DELIMITER=,

# Performance
LOCAL_STORAGE_BATCH_SIZE=1000
```

### Configuration Object

```python
from packages.local_storage.config import LocalStorageConfig

config = LocalStorageConfig(
    base_directory="custom_storage",
    default_format=StorageFormat.CSV,
    backup_enabled=False,
    max_backups=3,
    batch_size=500
)

# Validate configuration
warnings = config.validate()
if warnings:
    print(f"Configuration warnings: {warnings}")
```

## Data Structure

### Lead Record

Each lead is stored with the following structure:

```python
@dataclass
class LeadRecord:
    lead_id: str                    # Unique identifier (auto-generated)
    first_name: str                 # Lead's first name
    last_name: str                  # Lead's last name
    email: Optional[str]            # Email address
    zip_code: Optional[str]         # ZIP/postal code
    company: Optional[str]          # Company name
    job_title: Optional[str]        # Job title
    enrichment_status: str          # Current enrichment status
    confidence_score: float         # Overall confidence (0-1)
    contacts: Dict[str, List]      # Contact information by type
    evidence: List[Dict]            # Source evidence
    metadata: Dict[str, Any]       # Additional data
    created_at: str                 # Creation timestamp
    updated_at: str                 # Last update timestamp
```

### Storage Organization

```
local_storage/
├── leads.json              # Main leads file
├── contacts.json           # Contact information
├── evidence.json           # Evidence sources
├── jobs.json              # Job tracking
├── backups/               # Backup directory
│   ├── 20241201_143022/  # Timestamped backups
│   └── 20241201_150045/
├── exports/               # Export directory
│   └── leads_export.csv
└── temp/                  # Temporary files
```

## Operations

### Adding Leads

```python
# Single lead
lead_id = storage.add_lead(lead_in)

# Multiple leads
for lead in leads:
    storage.add_lead(lead)

# From enrichment result
storage.add_enrichment_result(enrichment_result)
```

### Retrieving Leads

```python
# Get specific lead
lead = storage.get_lead("lead_id_123")

# Get all leads
all_leads = storage.get_all_leads()

# Search by criteria
results = storage.search_leads({
    "company": "Tech Corp",
    "enrichment_status": "completed"
})

# Filter by status
pending_leads = storage.get_leads_by_status("pending")
```

### Updating Leads

```python
# Update specific fields
success = storage.update_lead("lead_id_123", {
    "enrichment_status": "completed",
    "confidence_score": 0.95
})
```

### Deleting Leads

```python
# Delete by ID
success = storage.delete_lead("lead_id_123")
```

## Backup and Recovery

### Automatic Backups

```python
# Enable backups (default: true)
storage = create_local_storage_manager(backup_enabled=True, max_backups=5)

# Manual backup
success = storage.backup_data()
```

### Backup Structure

```
backups/
├── 20241201_143022/
│   ├── leads.json
│   ├── contacts.json
│   └── evidence.json
└── 20241201_150045/
    ├── leads.json
    ├── contacts.json
    └── evidence.json
```

## Import/Export

### CSV Export

```python
# Export all leads
success = storage.export_to_csv("leads_export.csv")

# Export with filters
success = storage.export_to_csv("tech_leads.csv", {
    "company": "Tech Corp"
})
```

### CSV Import

```python
# Import leads
added, updated = storage.import_from_csv("new_leads.csv")

# Import with updates
added, updated = storage.import_from_csv("updated_leads.csv", update_existing=True)
```

## Performance Considerations

### Large Datasets

- Use CSV or Parquet format for datasets > 10,000 leads
- Enable batch processing with appropriate batch sizes
- Consider splitting data into multiple files by date or company

### Memory Usage

- JSON format loads entire file into memory
- CSV format processes row by row
- Parquet format uses columnar storage for efficient queries

### File Size Limits

- Default limit: 100 MB per file
- Configure with `LOCAL_STORAGE_MAX_FILE_SIZE_MB`
- Consider compression for large files

## Error Handling

```python
try:
    lead_id = storage.add_lead(lead)
    if lead_id:
        print(f"Lead added: {lead_id}")
    else:
        print("Failed to add lead")
except Exception as e:
    print(f"Error: {e}")
    # Check logs for detailed error information
```

## Monitoring and Statistics

```python
# Get storage statistics
stats = storage.get_statistics()
print(f"Total leads: {stats['total_leads']}")
print(f"Storage size: {stats['storage_size_mb']:.2f} MB")
print(f"By status: {stats['by_status']}")
print(f"By company: {stats['by_company']}")
```

## Best Practices

1. **Regular Backups**: Enable automatic backups and monitor backup directory
2. **File Format Selection**: Choose format based on use case and dataset size
3. **Data Validation**: Validate data before storage operations
4. **Error Handling**: Implement proper error handling for storage operations
5. **Monitoring**: Monitor storage size and performance metrics
6. **Cleanup**: Regularly clean up temporary files and old backups

## Troubleshooting

### Common Issues

1. **Permission Errors**: Ensure write permissions to storage directory
2. **File Corruption**: Use backups to restore data
3. **Memory Issues**: Use CSV format for large datasets
4. **Performance Issues**: Adjust batch sizes and enable indexing

### Debug Mode

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Storage operations will show detailed logs
storage = create_local_storage_manager()
```

## Migration from Database

If you're migrating from a database system:

1. Export data to CSV format
2. Use the import functionality to load into local storage
3. Verify data integrity
4. Update application code to use local storage API
5. Test thoroughly before switching

## Security Considerations

- Store sensitive data in secure directories
- Implement access controls for storage directories
- Encrypt sensitive files if needed
- Regular security audits of stored data
- Implement data retention policies

## Support

For issues and questions:
- Check the logs for detailed error messages
- Review configuration settings
- Test with small datasets first
- Use the health check endpoint for diagnostics
