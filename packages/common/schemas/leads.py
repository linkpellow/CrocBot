"""
Lead data schemas for CrokBot.
Defines the data contracts for lead enrichment input, output, and evidence.
"""

from datetime import datetime
from decimal import Decimal
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, EmailStr, validator
from enum import Enum


class ContactType(str, Enum):
    """Types of contact information."""
    EMAIL = "email"
    PHONE = "phone"


class ValidationStatus(str, Enum):
    """Validation status for contact information."""
    PENDING = "pending"
    VALID = "valid"
    INVALID = "invalid"
    UNVERIFIED = "unverified"


class EnrichmentStatus(str, Enum):
    """Status of lead enrichment process."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    PARTIAL = "partial"


class ContactInfo(BaseModel):
    """Contact information with validation and confidence."""
    value: str = Field(..., description="Raw contact value")
    normalized_value: Optional[str] = Field(None, description="Normalized/standardized value")
    validation_status: ValidationStatus = Field(ValidationStatus.PENDING, description="Validation status")
    confidence_score: Decimal = Field(..., ge=0, le=1, description="Confidence score (0-1)")
    source_evidence_id: Optional[str] = Field(None, description="ID of source evidence")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    @validator('confidence_score')
    def validate_confidence(cls, v):
        if not 0 <= v <= 1:
            raise ValueError('Confidence score must be between 0 and 1')
        return v


class EmailContact(ContactInfo):
    """Email contact information with email-specific validation."""
    value: EmailStr = Field(..., description="Email address")
    mx_status: Optional[str] = Field(None, description="MX record validation status")
    smtp_status: Optional[str] = Field(None, description="SMTP validation status")
    disposable_flag: Optional[bool] = Field(None, description="Whether email is from disposable domain")


class PhoneContact(ContactInfo):
    """Phone contact information with phone-specific validation."""
    value: str = Field(..., description="Phone number")
    e164: Optional[str] = Field(None, description="E.164 formatted phone number")
    line_type: Optional[str] = Field(None, description="Line type (mobile, landline, etc.)")
    carrier: Optional[str] = Field(None, description="Phone carrier information")
    dnc_flag: Optional[bool] = Field(None, description="Do Not Call list flag")


class Demographics(BaseModel):
    """Demographic information about the lead."""
    gender: Optional[Dict[str, Any]] = Field(None, description="Gender with confidence")
    dob_or_age: Optional[Dict[str, Any]] = Field(None, description="Date of birth or age with confidence")
    location: Optional[Dict[str, Any]] = Field(None, description="Location information")
    company: Optional[Dict[str, Any]] = Field(None, description="Company information")
    job_title: Optional[Dict[str, Any]] = Field(None, description="Job title with confidence")


class Evidence(BaseModel):
    """Evidence source for enriched data."""
    source: str = Field(..., description="Source of the evidence (e.g., whitepages, google_dork)")
    url: Optional[str] = Field(None, description="URL where evidence was found")
    captured_at: datetime = Field(default_factory=datetime.utcnow, description="When evidence was captured")
    parsed_fields: Dict[str, Any] = Field(default_factory=dict, description="Fields parsed from evidence")
    raw_snippet_hash: Optional[str] = Field(None, description="Hash of raw snippet for deduplication")
    confidence_score: Optional[Decimal] = Field(None, ge=0, le=1, description="Confidence in this evidence")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class LeadIn(BaseModel):
    """Input data for lead enrichment."""
    first_name: str = Field(..., min_length=1, max_length=100, description="Lead's first name")
    last_name: str = Field(..., min_length=1, max_length=100, description="Lead's last name")
    email: Optional[EmailStr] = Field(None, description="Lead's email address")
    zip_code: Optional[str] = Field(None, max_length=20, description="Lead's ZIP/postal code")
    company: Optional[str] = Field(None, max_length=255, description="Lead's company")
    job_title: Optional[str] = Field(None, max_length=255, description="Lead's job title")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional input metadata")


class EnrichmentResult(BaseModel):
    """Result of lead enrichment process."""
    lead_id: str = Field(..., description="Unique identifier for the lead")
    normalized: LeadIn = Field(..., description="Normalized input data")
    contacts: Dict[str, List[ContactInfo]] = Field(
        default_factory=dict,
        description="Enriched contact information by type"
    )
    demographics: Optional[Demographics] = Field(None, description="Demographic information")
    evidence: List[Evidence] = Field(default_factory=list, description="Sources of enriched data")
    enrichment_status: EnrichmentStatus = Field(EnrichmentStatus.PENDING, description="Overall enrichment status")
    confidence_score: Decimal = Field(..., ge=0, le=1, description="Overall confidence score")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="When enrichment was created")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="When enrichment was last updated")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional result metadata")
    
    @validator('contacts')
    def validate_contacts(cls, v):
        """Validate that contacts are properly categorized."""
        for contact_type, contacts in v.items():
            if not isinstance(contacts, list):
                raise ValueError(f'Contacts for {contact_type} must be a list')
            for contact in contacts:
                if not isinstance(contact, ContactInfo):
                    raise ValueError(f'Contact must be instance of ContactInfo')
        return v
    
    @validator('confidence_score')
    def validate_confidence(cls, v):
        if not 0 <= v <= 1:
            raise ValueError('Confidence score must be between 0 and 1')
        return v


class BatchEnrichmentRequest(BaseModel):
    """Request for batch lead enrichment."""
    leads: List[LeadIn] = Field(..., min_items=1, max_items=1000, description="List of leads to enrich")
    enrichment_options: Dict[str, Any] = Field(default_factory=dict, description="Enrichment configuration options")
    priority: Optional[int] = Field(1, ge=1, le=10, description="Processing priority (1-10)")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional request metadata")


class BatchEnrichmentResponse(BaseModel):
    """Response for batch lead enrichment."""
    job_id: str = Field(..., description="Unique identifier for the batch job")
    total_leads: int = Field(..., description="Total number of leads in batch")
    accepted_leads: int = Field(..., description="Number of leads accepted for processing")
    rejected_leads: int = Field(..., description="Number of leads rejected")
    estimated_completion: Optional[datetime] = Field(None, description="Estimated completion time")
    status_url: str = Field(..., description="URL to check job status")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional response metadata")
