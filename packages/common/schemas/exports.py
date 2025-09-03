"""
Export schemas for CrokBot.
Defines the data contracts for data export functionality.
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, validator
from enum import Enum


class ExportType(str, Enum):
    """Types of exports that can be generated."""
    EMAIL_ONLY = "email_only"
    PHONE_ONLY = "phone_only"
    EMAIL_PHONE = "email_phone"
    FULL_ENRICHMENT = "full_enrichment"
    CUSTOM = "custom"


class ExportFormat(str, Enum):
    """Available export formats."""
    CSV = "csv"
    JSON = "json"
    EXCEL = "xlsx"
    PARQUET = "parquet"


class ExportStatus(str, Enum):
    """Status of an export operation."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Export(BaseModel):
    """Export operation details."""
    id: str = Field(..., description="Unique export identifier")
    job_id: str = Field(..., description="Associated job identifier")
    export_type: ExportType = Field(..., description="Type of export to generate")
    format: ExportFormat = Field(ExportFormat.CSV, description="Export file format")
    status: ExportStatus = Field(ExportStatus.PENDING, description="Current export status")
    file_path: Optional[str] = Field(None, description="Path to generated export file")
    file_size: Optional[int] = Field(None, ge=0, description="Size of export file in bytes")
    row_count: Optional[int] = Field(None, ge=0, description="Number of rows in export")
    column_count: Optional[int] = Field(None, ge=0, description="Number of columns in export")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="When export was created")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="When export was last updated")
    started_at: Optional[datetime] = Field(None, description="When export processing started")
    completed_at: Optional[datetime] = Field(None, description="When export completed")
    expires_at: Optional[datetime] = Field(None, description="When export file expires")
    download_url: Optional[str] = Field(None, description="URL to download export file")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional export metadata")


class ExportRequest(BaseModel):
    """Request to create a new export."""
    job_id: str = Field(..., description="Job identifier to export")
    export_type: ExportType = Field(..., description="Type of export to generate")
    format: ExportFormat = Field(ExportFormat.CSV, description="Export file format")
    filters: Optional[Dict[str, Any]] = Field(None, description="Filters to apply to export data")
    columns: Optional[List[str]] = Field(None, description="Specific columns to include")
    sort_by: Optional[str] = Field(None, description="Column to sort by")
    sort_order: Optional[str] = Field("asc", description="Sort order (asc/desc)")
    limit: Optional[int] = Field(None, ge=1, le=1000000, description="Maximum number of rows to export")
    expires_in_hours: Optional[int] = Field(24, ge=1, le=168, description="Hours until export expires")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional export metadata")


class ExportResponse(BaseModel):
    """Response to export creation request."""
    export_id: str = Field(..., description="Created export identifier")
    status: ExportStatus = Field(..., description="Current export status")
    estimated_completion: Optional[datetime] = Field(None, description="Estimated completion time")
    status_url: str = Field(..., description="URL to check export status")
    download_url: Optional[str] = Field(None, description="URL to download when ready")


class ExportStatusResponse(BaseModel):
    """Response containing export status information."""
    export: Export = Field(..., description="Export information")
    progress_percentage: float = Field(0.0, ge=0.0, le=100.0, description="Export progress percentage")
    estimated_time_remaining: Optional[int] = Field(None, description="Estimated seconds remaining")
    error_details: Optional[str] = Field(None, description="Detailed error information if failed")


class ExportTemplate(BaseModel):
    """Template for export configuration."""
    name: str = Field(..., description="Template name")
    description: Optional[str] = Field(None, description="Template description")
    export_type: ExportType = Field(..., description="Export type")
    format: ExportFormat = Field(..., description="Export format")
    columns: List[str] = Field(..., description="Columns to include")
    filters: Dict[str, Any] = Field(default_factory=dict, description="Default filters")
    sort_by: Optional[str] = Field(None, description="Default sort column")
    sort_order: str = Field("asc", description="Default sort order")
    is_default: bool = Field(False, description="Whether this is the default template")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="When template was created")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="When template was last updated")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional template metadata")


class ExportTemplateCreateRequest(BaseModel):
    """Request to create a new export template."""
    name: str = Field(..., min_length=1, max_length=100, description="Template name")
    description: Optional[str] = Field(None, max_length=500, description="Template description")
    export_type: ExportType = Field(..., description="Export type")
    format: ExportFormat = Field(..., description="Export format")
    columns: List[str] = Field(..., min_items=1, description="Columns to include")
    filters: Optional[Dict[str, Any]] = Field(None, description="Default filters")
    sort_by: Optional[str] = Field(None, description="Default sort column")
    sort_order: Optional[str] = Field("asc", description="Default sort order")
    is_default: Optional[bool] = Field(False, description="Whether this is the default template")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional template metadata")


class ExportTemplateUpdateRequest(BaseModel):
    """Request to update an existing export template."""
    name: Optional[str] = Field(None, min_length=1, max_length=100, description="New template name")
    description: Optional[str] = Field(None, max_length=500, description="New template description")
    columns: Optional[List[str]] = Field(None, min_items=1, description="New columns list")
    filters: Optional[Dict[str, Any]] = Field(None, description="New default filters")
    sort_by: Optional[str] = Field(None, description="New default sort column")
    sort_order: Optional[str] = Field(None, description="New default sort order")
    is_default: Optional[bool] = Field(None, description="New default flag")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Updated metadata")
