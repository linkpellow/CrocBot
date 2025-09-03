"""
Data schemas and validation models for CrokBot.
"""

# Lead and enrichment schemas
from .leads import (
    ContactType,
    ValidationStatus,
    EnrichmentStatus,
    ContactInfo,
    EmailContact,
    PhoneContact,
    Demographics,
    Evidence,
    LeadIn,
    EnrichmentResult,
    BatchEnrichmentRequest,
    BatchEnrichmentResponse,
)

# Job and task management schemas
from .jobs import (
    JobStatus,
    TaskStatus,
    TaskType,
    JobPriority,
    Job,
    Task,
    JobCreateRequest,
    JobUpdateRequest,
    JobStatusResponse,
    TaskCreateRequest,
    TaskUpdateRequest,
)

# Export schemas
from .exports import (
    ExportType,
    ExportFormat,
    ExportStatus,
    Export,
    ExportRequest,
    ExportResponse,
    ExportStatusResponse,
    ExportTemplate,
    ExportTemplateCreateRequest,
    ExportTemplateUpdateRequest,
)

__all__ = [
    # Lead schemas
    "ContactType",
    "ValidationStatus", 
    "EnrichmentStatus",
    "ContactInfo",
    "EmailContact",
    "PhoneContact",
    "Demographics",
    "Evidence",
    "LeadIn",
    "EnrichmentResult",
    "BatchEnrichmentRequest",
    "BatchEnrichmentResponse",
    
    # Job schemas
    "JobStatus",
    "TaskStatus",
    "TaskType",
    "JobPriority",
    "Job",
    "Task",
    "JobCreateRequest",
    "JobUpdateRequest",
    "JobStatusResponse",
    "TaskCreateRequest",
    "TaskUpdateRequest",
    
    # Export schemas
    "ExportType",
    "ExportFormat",
    "ExportStatus",
    "Export",
    "ExportRequest",
    "ExportResponse",
    "ExportStatusResponse",
    "ExportTemplate",
    "ExportTemplateCreateRequest",
    "ExportTemplateUpdateRequest",
]
