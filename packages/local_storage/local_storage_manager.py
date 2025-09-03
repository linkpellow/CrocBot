"""
Local storage manager for CrokBot.
Manages lead storage locally without requiring a database.
"""

import hashlib
import json
from pathlib import Path
from typing import Dict, List, Any, Optional, Union, Tuple
from datetime import datetime
import structlog
from dataclasses import dataclass, asdict

from .file_formats import StorageFormat, get_storage_class, CSVStorage
from packages.common.schemas.leads import LeadIn, EnrichmentResult, ContactInfo, Evidence

logger = structlog.get_logger()


@dataclass
class LeadRecord:
    """Local lead record with all enrichment data."""
    lead_id: str
    first_name: str
    last_name: str
    email: Optional[str] = None
    zip_code: Optional[str] = None
    company: Optional[str] = None
    job_title: Optional[str] = None
    enrichment_status: str = "pending"
    confidence_score: float = 0.0
    contacts: Dict[str, List[Dict[str, Any]]] = None
    evidence: List[Dict[str, Any]] = None
    metadata: Dict[str, Any] = None
    created_at: str = None
    updated_at: str = None
    
    def __post_init__(self):
        if self.contacts is None:
            self.contacts = {}
        if self.evidence is None:
            self.evidence = []
        if self.metadata is None:
            self.metadata = {}
        if self.created_at is None:
            self.created_at = datetime.utcnow().isoformat()
        if self.updated_at is None:
            self.updated_at = datetime.utcnow().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)
    
    @classmethod
    def from_lead_in(cls, lead_in: LeadIn) -> 'LeadRecord':
        """Create LeadRecord from LeadIn."""
        # Generate deterministic ID
        id_string = f"{lead_in.first_name}_{lead_in.last_name}_{lead_in.email or 'no_email'}_{lead_in.zip_code or 'no_zip'}"
        lead_id = hashlib.sha256(id_string.encode()).hexdigest()[:16]
        
        return cls(
            lead_id=lead_id,
            first_name=lead_in.first_name,
            last_name=lead_in.last_name,
            email=lead_in.email,
            zip_code=lead_in.zip_code,
            company=lead_in.company,
            job_title=lead_in.job_title,
            metadata=lead_in.metadata
        )
    
    @classmethod
    def from_enrichment_result(cls, result: EnrichmentResult) -> 'LeadRecord':
        """Create LeadRecord from EnrichmentResult."""
        return cls(
            lead_id=result.lead_id,
            first_name=result.normalized.first_name,
            last_name=result.normalized.last_name,
            email=result.normalized.email,
            zip_code=result.normalized.zip_code,
            company=result.normalized.company,
            job_title=result.normalized.job_title,
            enrichment_status=result.enrichment_status.value,
            confidence_score=float(result.confidence_score),
            contacts={
                contact_type: [contact.dict() for contact in contacts]
                for contact_type, contacts in result.contacts.items()
            },
            evidence=[evidence.dict() for evidence in result.evidence],
            metadata=result.metadata,
            created_at=result.created_at.isoformat(),
            updated_at=result.updated_at.isoformat()
        )


class LocalStorageManager:
    """Main local storage manager for leads."""
    
    def __init__(
        self,
        base_directory: str = "local_storage",
        default_format: StorageFormat = StorageFormat.JSON,
        backup_enabled: bool = True,
        max_backups: int = 5
    ):
        self.base_directory = Path(base_directory)
        self.default_format = default_format
        self.backup_enabled = backup_enabled
        self.max_backups = max_backups
        
        # Create directory structure
        self._create_directory_structure()
        
        # Initialize storage
        self.storage = get_storage_class(default_format)(base_directory)
        
        # File paths
        self.leads_file = self.base_directory / f"leads.{default_format.value}"
        self.contacts_file = self.base_directory / f"contacts.{default_format.value}"
        self.evidence_file = self.base_directory / f"evidence.{default_format.value}"
        self.jobs_file = self.base_directory / f"jobs.{default_format.value}"
        
        logger.info(f"Local storage manager initialized at {self.base_directory}")
    
    def _create_directory_structure(self):
        """Create the directory structure for local storage."""
        directories = [
            self.base_directory,
            self.base_directory / "backups",
            self.base_directory / "exports",
            self.base_directory / "temp"
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    def add_lead(self, lead: Union[LeadIn, LeadRecord]) -> str:
        """Add a new lead to local storage."""
        try:
            if isinstance(lead, LeadIn):
                lead_record = LeadRecord.from_lead_in(lead)
            else:
                lead_record = lead
            
            # Load existing leads
            existing_leads = self.get_all_leads()
            
            # Check for duplicates
            for existing_lead in existing_leads:
                if existing_lead['lead_id'] == lead_record.lead_id:
                    logger.warning(f"Lead already exists: {lead_record.lead_id}")
                    return lead_record.lead_id
            
            # Add new lead
            existing_leads.append(lead_record.to_dict())
            
            # Save updated leads
            success = self.storage.save_leads(existing_leads, str(self.leads_file))
            
            if success:
                logger.info(f"Added lead: {lead_record.lead_id}")
                return lead_record.lead_id
            else:
                logger.error(f"Failed to save lead: {lead_record.lead_id}")
                return None
                
        except Exception as e:
            logger.error(f"Error adding lead: {e}")
            return None
    
    def update_lead(self, lead_id: str, updates: Dict[str, Any]) -> bool:
        """Update an existing lead."""
        try:
            leads = self.get_all_leads()
            
            for i, lead in enumerate(leads):
                if lead['lead_id'] == lead_id:
                    # Update fields
                    for key, value in updates.items():
                        if key in lead:
                            lead[key] = value
                    
                    # Update timestamp
                    lead['updated_at'] = datetime.utcnow().isoformat()
                    
                    # Save updated leads
                    success = self.storage.save_leads(leads, str(self.leads_file))
                    
                    if success:
                        logger.info(f"Updated lead: {lead_id}")
                        return True
                    else:
                        logger.error(f"Failed to save updated lead: {lead_id}")
                        return False
            
            logger.warning(f"Lead not found: {lead_id}")
            return False
            
        except Exception as e:
            logger.error(f"Error updating lead {lead_id}: {e}")
            return False
    
    def get_lead(self, lead_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific lead by ID."""
        try:
            leads = self.get_all_leads()
            
            for lead in leads:
                if lead['lead_id'] == lead_id:
                    return lead
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting lead {lead_id}: {e}")
            return None
    
    def get_all_leads(self) -> List[Dict[str, Any]]:
        """Get all leads from local storage."""
        try:
            return self.storage.load_leads(str(self.leads_file))
        except Exception as e:
            logger.error(f"Error loading leads: {e}")
            return []
    
    def search_leads(self, query: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Search leads by criteria."""
        try:
            leads = self.get_all_leads()
            results = []
            
            for lead in leads:
                match = True
                for field, value in query.items():
                    if field not in lead or lead[field] != value:
                        match = False
                        break
                
                if match:
                    results.append(lead)
            
            logger.info(f"Found {len(results)} leads matching query: {query}")
            return results
            
        except Exception as e:
            logger.error(f"Error searching leads: {e}")
            return []
    
    def delete_lead(self, lead_id: str) -> bool:
        """Delete a lead from local storage."""
        try:
            leads = self.get_all_leads()
            original_count = len(leads)
            
            # Filter out the lead to delete
            leads = [lead for lead in leads if lead['lead_id'] != lead_id]
            
            if len(leads) == original_count:
                logger.warning(f"Lead not found for deletion: {lead_id}")
                return False
            
            # Save updated leads
            success = self.storage.save_leads(leads, str(self.leads_file))
            
            if success:
                logger.info(f"Deleted lead: {lead_id}")
                return True
            else:
                logger.error(f"Failed to save after deletion: {lead_id}")
                return False
                
        except Exception as e:
            logger.error(f"Error deleting lead {lead_id}: {e}")
            return False
    
    def add_enrichment_result(self, result: EnrichmentResult) -> bool:
        """Add or update lead with enrichment result."""
        try:
            lead_record = LeadRecord.from_enrichment_result(result)
            
            # Check if lead exists
            existing_lead = self.get_lead(result.lead_id)
            
            if existing_lead:
                # Update existing lead
                updates = {
                    'enrichment_status': result.enrichment_status.value,
                    'confidence_score': float(result.confidence_score),
                    'contacts': lead_record.contacts,
                    'evidence': lead_record.evidence,
                    'metadata': lead_record.metadata
                }
                return self.update_lead(result.lead_id, updates)
            else:
                # Add new lead
                return self.add_lead(lead_record) is not None
                
        except Exception as e:
            logger.error(f"Error adding enrichment result: {e}")
            return False
    
    def get_leads_by_status(self, status: str) -> List[Dict[str, Any]]:
        """Get leads by enrichment status."""
        return self.search_leads({'enrichment_status': status})
    
    def get_leads_by_company(self, company: str) -> List[Dict[str, Any]]:
        """Get leads by company."""
        return self.search_leads({'company': company})
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get storage statistics."""
        try:
            leads = self.get_all_leads()
            
            stats = {
                'total_leads': len(leads),
                'by_status': {},
                'by_company': {},
                'storage_size_mb': 0,
                'last_updated': None
            }
            
            # Count by status
            for lead in leads:
                status = lead.get('enrichment_status', 'unknown')
                stats['by_status'][status] = stats['by_status'].get(status, 0) + 1
                
                # Count by company
                company = lead.get('company', 'unknown')
                stats['by_company'][company] = stats['by_company'].get(company, 0) + 1
                
                # Track last update
                updated_at = lead.get('updated_at')
                if updated_at:
                    if not stats['last_updated'] or updated_at > stats['last_updated']:
                        stats['last_updated'] = updated_at
            
            # Calculate storage size
            if self.leads_file.exists():
                stats['storage_size_mb'] = self.leads_file.stat().st_size / (1024 * 1024)
            
            return stats
            
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            return {}
    
    def backup_data(self) -> bool:
        """Create a backup of all data."""
        if not self.backup_enabled:
            return False
        
        try:
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            backup_dir = self.base_directory / "backups" / timestamp
            backup_dir.mkdir(parents=True, exist_ok=True)
            
            # Backup leads file
            if self.leads_file.exists():
                backup_file = backup_dir / f"leads.{self.default_format.value}"
                self.storage.save_leads(
                    self.get_all_leads(), 
                    str(backup_file)
                )
            
            # Clean up old backups
            self._cleanup_old_backups()
            
            logger.info(f"Backup created: {backup_dir}")
            return True
            
        except Exception as e:
            logger.error(f"Error creating backup: {e}")
            return False
    
    def _cleanup_old_backups(self):
        """Remove old backup files."""
        try:
            backup_dir = self.base_directory / "backups"
            if not backup_dir.exists():
                return
            
            # Get all backup directories sorted by creation time
            backup_dirs = sorted(
                [d for d in backup_dir.iterdir() if d.is_dir()],
                key=lambda x: x.stat().st_ctime,
                reverse=True
            )
            
            # Remove old backups
            for old_backup in backup_dirs[self.max_backups:]:
                import shutil
                shutil.rmtree(old_backup)
                logger.info(f"Removed old backup: {old_backup}")
                
        except Exception as e:
            logger.error(f"Error cleaning up old backups: {e}")
    
    def export_to_csv(self, file_path: str, filters: Optional[Dict[str, Any]] = None) -> bool:
        """Export leads to CSV file."""
        try:
            leads = self.get_all_leads()
            
            # Apply filters if provided
            if filters:
                filtered_leads = []
                for lead in leads:
                    match = True
                    for field, value in filters.items():
                        if field not in lead or lead[field] != value:
                            match = False
                            break
                    if match:
                        filtered_leads.append(lead)
                leads = filtered_leads
            
            # Use CSV storage to save
            csv_storage = CSVStorage(str(self.base_directory))
            success = csv_storage.save_leads(leads, file_path)
            
            if success:
                logger.info(f"Exported {len(leads)} leads to CSV: {file_path}")
                return True
            else:
                logger.error(f"Failed to export leads to CSV: {file_path}")
                return False
                
        except Exception as e:
            logger.error(f"Error exporting to CSV: {e}")
            return False
    
    def import_from_csv(self, file_path: str, update_existing: bool = False) -> Tuple[int, int]:
        """Import leads from CSV file."""
        try:
            csv_storage = CSVStorage(str(self.base_directory))
            imported_leads = csv_storage.load_leads(file_path)
            
            added_count = 0
            updated_count = 0
            
            for lead_data in imported_leads:
                # Generate lead ID if not present
                if 'lead_id' not in lead_data:
                    id_string = f"{lead_data.get('first_name', '')}_{lead_data.get('last_name', '')}_{lead_data.get('email', 'no_email')}_{lead_data.get('zip_code', 'no_zip')}"
                    lead_data['lead_id'] = hashlib.sha256(id_string.encode()).hexdigest()[:16]
                
                # Check if lead exists
                existing_lead = self.get_lead(lead_data['lead_id'])
                
                if existing_lead and update_existing:
                    # Update existing lead
                    updates = {k: v for k, v in lead_data.items() if k != 'lead_id'}
                    if self.update_lead(lead_data['lead_id'], updates):
                        updated_count += 1
                elif not existing_lead:
                    # Add new lead
                    if self.add_lead(LeadRecord(**lead_data)):
                        added_count += 1
            
            logger.info(f"Import completed: {added_count} added, {updated_count} updated")
            return added_count, updated_count
            
        except Exception as e:
            logger.error(f"Error importing from CSV: {e}")
            return 0, 0


# Factory function for easy creation
def create_local_storage_manager(
    base_directory: str = "local_storage",
    default_format: StorageFormat = StorageFormat.JSON,
    backup_enabled: bool = True,
    max_backups: int = 5
) -> LocalStorageManager:
    """Create a local storage manager instance."""
    return LocalStorageManager(
        base_directory=base_directory,
        default_format=default_format,
        backup_enabled=backup_enabled,
        max_backups=max_backups
    )
