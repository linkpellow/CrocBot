"""
Local storage API endpoints for CrokBot.
Provides API access to local file-based lead storage.
"""

from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse
from typing import List, Dict, Any, Optional
import structlog
from pathlib import Path
import tempfile
import os

from packages.local_storage import create_local_storage_manager, StorageFormat
from packages.common.schemas.leads import LeadIn, EnrichmentResult

logger = structlog.get_logger()
router = APIRouter(prefix="/local-storage", tags=["local-storage"])

# Global storage manager instance
storage_manager = None


def get_storage_manager():
    """Get or create storage manager instance."""
    global storage_manager
    if storage_manager is None:
        storage_manager = create_local_storage_manager(
            base_directory="local_storage",
            default_format=StorageFormat.JSON,
            backup_enabled=True
        )
    return storage_manager


@router.get("/health")
async def health_check():
    """Health check for local storage."""
    try:
        storage = get_storage_manager()
        stats = storage.get_statistics()
        return {
            "status": "healthy",
            "storage_directory": str(storage.base_directory),
            "total_leads": stats.get("total_leads", 0),
            "storage_size_mb": stats.get("storage_size_mb", 0)
        }
    except Exception as e:
        logger.error(f"Local storage health check failed: {e}")
        raise HTTPException(status_code=500, detail=f"Storage error: {str(e)}")


@router.post("/leads")
async def add_lead(lead: LeadIn):
    """Add a new lead to local storage."""
    try:
        storage = get_storage_manager()
        lead_id = storage.add_lead(lead)
        
        if lead_id:
            return {
                "success": True,
                "lead_id": lead_id,
                "message": "Lead added successfully"
            }
        else:
            raise HTTPException(status_code=400, detail="Failed to add lead")
            
    except Exception as e:
        logger.error(f"Error adding lead: {e}")
        raise HTTPException(status_code=500, detail=f"Error adding lead: {str(e)}")


@router.get("/leads")
async def get_leads(
    status: Optional[str] = None,
    company: Optional[str] = None,
    limit: int = 100,
    offset: int = 0
):
    """Get leads from local storage with optional filtering."""
    try:
        storage = get_storage_manager()
        
        if status:
            leads = storage.get_leads_by_status(status)
        elif company:
            leads = storage.get_leads_by_company(company)
        else:
            leads = storage.get_all_leads()
        
        # Apply pagination
        total = len(leads)
        leads = leads[offset:offset + limit]
        
        return {
            "leads": leads,
            "total": total,
            "limit": limit,
            "offset": offset,
            "has_more": offset + limit < total
        }
        
    except Exception as e:
        logger.error(f"Error getting leads: {e}")
        raise HTTPException(status_code=500, detail=f"Error getting leads: {str(e)}")


@router.get("/leads/{lead_id}")
async def get_lead(lead_id: str):
    """Get a specific lead by ID."""
    try:
        storage = get_storage_manager()
        lead = storage.get_lead(lead_id)
        
        if lead:
            return lead
        else:
            raise HTTPException(status_code=404, detail="Lead not found")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting lead {lead_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Error getting lead: {str(e)}")


@router.put("/leads/{lead_id}")
async def update_lead(lead_id: str, updates: Dict[str, Any]):
    """Update an existing lead."""
    try:
        storage = get_storage_manager()
        success = storage.update_lead(lead_id, updates)
        
        if success:
            return {
                "success": True,
                "message": "Lead updated successfully"
            }
        else:
            raise HTTPException(status_code=404, detail="Lead not found or update failed")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating lead {lead_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Error updating lead: {str(e)}")


@router.delete("/leads/{lead_id}")
async def delete_lead(lead_id: str):
    """Delete a lead from local storage."""
    try:
        storage = get_storage_manager()
        success = storage.delete_lead(lead_id)
        
        if success:
            return {
                "success": True,
                "message": "Lead deleted successfully"
            }
        else:
            raise HTTPException(status_code=404, detail="Lead not found")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting lead {lead_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Error deleting lead: {str(e)}")


@router.post("/leads/{lead_id}/enrich")
async def add_enrichment_result(lead_id: str, result: EnrichmentResult):
    """Add enrichment result for a lead."""
    try:
        storage = get_storage_manager()
        success = storage.add_enrichment_result(result)
        
        if success:
            return {
                "success": True,
                "message": "Enrichment result added successfully"
            }
        else:
            raise HTTPException(status_code=400, detail="Failed to add enrichment result")
            
    except Exception as e:
        logger.error(f"Error adding enrichment result: {e}")
        raise HTTPException(status_code=500, detail=f"Error adding enrichment result: {str(e)}")


@router.get("/statistics")
async def get_statistics():
    """Get storage statistics."""
    try:
        storage = get_storage_manager()
        stats = storage.get_statistics()
        return stats
        
    except Exception as e:
        logger.error(f"Error getting statistics: {e}")
        raise HTTPException(status_code=500, detail=f"Error getting statistics: {str(e)}")


@router.post("/backup")
async def create_backup():
    """Create a backup of all data."""
    try:
        storage = get_storage_manager()
        success = storage.backup_data()
        
        if success:
            return {
                "success": True,
                "message": "Backup created successfully"
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to create backup")
            
    except Exception as e:
        logger.error(f"Error creating backup: {e}")
        raise HTTPException(status_code=500, detail=f"Error creating backup: {str(e)}")


@router.post("/export/csv")
async def export_to_csv(
    file_name: str = Form("leads_export.csv"),
    filters: Optional[str] = Form(None)
):
    """Export leads to CSV file."""
    try:
        storage = get_storage_manager()
        
        # Parse filters if provided
        filter_dict = None
        if filters:
            try:
                filter_dict = eval(filters)  # Simple filter parsing
            except:
                filter_dict = None
        
        # Create export path
        export_dir = storage.base_directory / "exports"
        export_dir.mkdir(exist_ok=True)
        export_path = export_dir / file_name
        
        # Export to CSV
        success = storage.export_to_csv(str(export_path), filter_dict)
        
        if success and export_path.exists():
            return FileResponse(
                path=str(export_path),
                filename=file_name,
                media_type="text/csv"
            )
        else:
            raise HTTPException(status_code=500, detail="Failed to export CSV")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error exporting to CSV: {e}")
        raise HTTPException(status_code=500, detail=f"Error exporting to CSV: {str(e)}")


@router.post("/import/csv")
async def import_from_csv(
    file: UploadFile = File(...),
    update_existing: bool = Form(False)
):
    """Import leads from CSV file."""
    try:
        storage = get_storage_manager()
        
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name
        
        try:
            # Import from CSV
            added, updated = storage.import_from_csv(temp_file_path, update_existing)
            
            return {
                "success": True,
                "added": added,
                "updated": updated,
                "message": f"Import completed: {added} added, {updated} updated"
            }
            
        finally:
            # Clean up temporary file
            if os.path.exists(temp_file_path):
                os.unlink(temp_file_path)
                
    except Exception as e:
        logger.error(f"Error importing from CSV: {e}")
        raise HTTPException(status_code=500, detail=f"Error importing from CSV: {str(e)}")


@router.get("/search")
async def search_leads(
    first_name: Optional[str] = None,
    last_name: Optional[str] = None,
    email: Optional[str] = None,
    company: Optional[str] = None,
    status: Optional[str] = None
):
    """Search leads by multiple criteria."""
    try:
        storage = get_storage_manager()
        
        # Build search query
        query = {}
        if first_name:
            query['first_name'] = first_name
        if last_name:
            query['last_name'] = last_name
        if email:
            query['email'] = email
        if company:
            query['company'] = company
        if status:
            query['enrichment_status'] = status
        
        if not query:
            # No filters, return all leads
            leads = storage.get_all_leads()
        else:
            leads = storage.search_leads(query)
        
        return {
            "leads": leads,
            "total": len(leads),
            "query": query
        }
        
    except Exception as e:
        logger.error(f"Error searching leads: {e}")
        raise HTTPException(status_code=500, detail=f"Error searching leads: {str(e)}")
