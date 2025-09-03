"""
Individual lead enrichment endpoints for CrokBot API.
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
import structlog
from datetime import datetime

from packages.common.models.database import get_db
from packages.common.models.leads import Lead, Contact, Evidence
from packages.common.schemas import (
    LeadIn,
    EnrichmentResult,
    ContactInfo,
    EmailContact,
    PhoneContact,
    Demographics,
    Evidence as EvidenceSchema
)
from apps.worker.tasks.enrichment import process_lead

logger = structlog.get_logger()
router = APIRouter()


@router.post("/enrich", response_model=EnrichmentResult)
async def enrich_lead(
    lead_data: LeadIn,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Enrich a single lead with additional information.
    
    This endpoint accepts lead data and enriches it with
    contact information, demographics, and other data.
    """
    try:
        logger.info(
            "Starting lead enrichment",
            first_name=lead_data.first_name,
            last_name=lead_data.last_name,
            email=lead_data.email
        )
        
        # Check if lead already exists
        existing_lead = None
        if lead_data.email:
            existing_lead = db.query(Lead).filter(Lead.email == lead_data.email).first()
        
        if existing_lead:
            # Update existing lead
            existing_lead.first_name = lead_data.first_name
            existing_lead.last_name = lead_data.last_name
            existing_lead.zip_code = lead_data.zip_code
            existing_lead.company = lead_data.company
            existing_lead.job_title = lead_data.job_title
            existing_lead.updated_at = datetime.utcnow()
            existing_lead.metadata.update(lead_data.metadata or {})
            
            lead = existing_lead
            logger.info("Updated existing lead", lead_id=str(lead.id))
        else:
            # Create new lead
            lead = Lead(
                first_name=lead_data.first_name,
                last_name=lead_data.last_name,
                email=lead_data.email,
                zip_code=lead_data.zip_code,
                company=lead_data.company,
                job_title=lead_data.job_title,
                enrichment_status="pending",
                metadata=lead_data.metadata or {}
            )
            
            db.add(lead)
            db.commit()
            db.refresh(lead)
            
            logger.info("Created new lead", lead_id=str(lead.id))
        
        # Start background enrichment
        background_tasks.add_task(process_lead, str(lead.id))
        
        # Create initial response (will be updated by background task)
        # TODO: Implement actual enrichment logic
        # For now, return placeholder data
        
        # Placeholder contacts
        contacts = {}
        if lead_data.email:
            email_contact = EmailContact(
                value=lead_data.email,
                validation_status="pending",
                confidence_score=0.5
            )
            contacts["email"] = [email_contact]
        
        # Placeholder demographics
        demographics = Demographics(
            company={"value": lead_data.company, "confidence": 0.8} if lead_data.company else None,
            job_title={"value": lead_data.job_title, "confidence": 0.7} if lead_data.job_title else None
        )
        
        # Placeholder evidence
        evidence = [
            EvidenceSchema(
                source="manual_input",
                captured_at=datetime.utcnow(),
                parsed_fields={
                    "first_name": lead_data.first_name,
                    "last_name": lead_data.last_name,
                    "email": lead_data.email
                },
                confidence_score=0.9
            )
        ]
        
        enrichment_result = EnrichmentResult(
            lead_id=str(lead.id),
            normalized=lead_data,
            contacts=contacts,
            demographics=demographics,
            evidence=evidence,
            enrichment_status="pending",
            confidence_score=0.5
        )
        
        logger.info(
            "Lead enrichment initiated",
            lead_id=str(lead.id),
            status="pending"
        )
        
        return enrichment_result
        
    except Exception as e:
        logger.error(
            "Failed to enrich lead",
            lead_data=lead_data.dict(),
            error=str(e),
            exc_info=True
        )
        raise HTTPException(
            status_code=500,
            detail=f"Failed to enrich lead: {str(e)}"
        )


@router.get("/enrich/{lead_id}", response_model=EnrichmentResult)
async def get_lead_enrichment(
    lead_id: str,
    db: Session = Depends(get_db)
):
    """
    Get enrichment results for a specific lead.
    
    Returns the current enrichment status and all
    discovered information for the lead.
    """
    try:
        # Get lead
        lead = db.query(Lead).filter(Lead.id == lead_id).first()
        if not lead:
            raise HTTPException(status_code=404, detail="Lead not found")
        
        # Get contacts
        contacts = db.query(Contact).filter(Contact.lead_id == lead_id).all()
        
        # Group contacts by type
        contacts_by_type = {}
        for contact in contacts:
            if contact.contact_type not in contacts_by_type:
                contacts_by_type[contact.contact_type] = []
            
            # Convert to Pydantic model
            if contact.contact_type == "email":
                contact_model = EmailContact(
                    value=contact.value,
                    normalized_value=contact.normalized_value,
                    validation_status=contact.validation_status,
                    confidence_score=float(contact.confidence_score),
                    source_evidence_id=str(contact.source_evidence_id) if contact.source_evidence_id else None,
                    mx_status=contact.mx_status,
                    smtp_status=contact.smtp_status,
                    disposable_flag=contact.disposable_flag,
                    metadata=contact.metadata
                )
            else:  # phone
                contact_model = PhoneContact(
                    value=contact.value,
                    normalized_value=contact.normalized_value,
                    validation_status=contact.validation_status,
                    confidence_score=float(contact.confidence_score),
                    source_evidence_id=str(contact.source_evidence_id) if contact.source_evidence_id else None,
                    e164=contact.e164,
                    line_type=contact.line_type,
                    carrier=contact.carrier,
                    dnc_flag=contact.dnc_flag,
                    metadata=contact.metadata
                )
            
            contacts_by_type[contact.contact_type].append(contact_model)
        
        # Get evidence
        evidence_records = db.query(Evidence).filter(Evidence.lead_id == lead_id).all()
        
        evidence_list = []
        for evidence_record in evidence_records:
            evidence_model = EvidenceSchema(
                source=evidence_record.source,
                url=evidence_record.url,
                captured_at=evidence_record.captured_at,
                parsed_fields=evidence_record.parsed_fields,
                raw_snippet_hash=evidence_record.raw_snippet_hash,
                confidence_score=float(evidence_record.confidence_score) if evidence_record.confidence_score else None,
                metadata=evidence_record.metadata
            )
            evidence_list.append(evidence_model)
        
        # Create demographics from evidence
        demographics = Demographics()
        
        # Extract company and job title from evidence
        for evidence in evidence_list:
            if evidence.parsed_fields:
                if "company" in evidence.parsed_fields and not demographics.company:
                    demographics.company = {
                        "value": evidence.parsed_fields["company"],
                        "confidence": evidence.confidence_score or 0.5
                    }
                if "job_title" in evidence.parsed_fields and not demographics.job_title:
                    demographics.job_title = {
                        "value": evidence.parsed_fields["job_title"],
                        "confidence": evidence.confidence_score or 0.5
                    }
        
        # Create normalized lead data
        normalized_lead = LeadIn(
            first_name=lead.first_name,
            last_name=lead.last_name,
            email=lead.email,
            zip_code=lead.zip_code,
            company=lead.company,
            job_title=lead.job_title,
            metadata=lead.metadata
        )
        
        # Calculate overall confidence score
        confidence_scores = []
        for contact_list in contacts_by_type.values():
            for contact in contact_list:
                confidence_scores.append(contact.confidence_score)
        
        for evidence in evidence_list:
            if evidence.confidence_score:
                confidence_scores.append(evidence.confidence_score)
        
        overall_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0.0
        
        enrichment_result = EnrichmentResult(
            lead_id=str(lead.id),
            normalized=normalized_lead,
            contacts=contacts_by_type,
            demographics=demographics,
            evidence=evidence_list,
            enrichment_status=lead.enrichment_status,
            confidence_score=overall_confidence,
            created_at=lead.created_at,
            updated_at=lead.updated_at
        )
        
        return enrichment_result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "Failed to get lead enrichment",
            lead_id=lead_id,
            error=str(e),
            exc_info=True
        )
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get lead enrichment: {str(e)}"
        )


@router.put("/enrich/{lead_id}")
async def update_lead_enrichment(
    lead_id: str,
    lead_data: LeadIn,
    db: Session = Depends(get_db)
):
    """
    Update lead information and trigger re-enrichment.
    
    Updates the lead data and marks it for re-enrichment
    to discover new or updated information.
    """
    try:
        # Get lead
        lead = db.query(Lead).filter(Lead.id == lead_id).first()
        if not lead:
            raise HTTPException(status_code=404, detail="Lead not found")
        
        # Update lead data
        lead.first_name = lead_data.first_name
        lead.last_name = lead_data.last_name
        lead.email = lead_data.email
        lead.zip_code = lead_data.zip_code
        lead.company = lead_data.company
        lead.job_title = lead_data.job_title
        lead.enrichment_status = "pending"
        lead.updated_at = datetime.utcnow()
        lead.metadata.update(lead_data.metadata or {})
        
        db.commit()
        
        logger.info(
            "Lead updated and marked for re-enrichment",
            lead_id=lead_id
        )
        
        return {
            "message": "Lead updated successfully",
            "lead_id": lead_id,
            "status": "pending_re_enrichment"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "Failed to update lead",
            lead_id=lead_id,
            error=str(e),
            exc_info=True
        )
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update lead: {str(e)}"
        )


@router.delete("/enrich/{lead_id}")
async def delete_lead(
    lead_id: str,
    db: Session = Depends(get_db)
):
    """
    Delete a lead and all associated data.
    
    Removes the lead, contacts, evidence, and any related
    data from the system.
    """
    try:
        # Get lead
        lead = db.query(Lead).filter(Lead.id == lead_id).first()
        if not lead:
            raise HTTPException(status_code=404, detail="Lead not found")
        
        # Delete lead (cascades to contacts and evidence)
        db.delete(lead)
        db.commit()
        
        logger.info(
            "Lead deleted successfully",
            lead_id=lead_id
        )
        
        return {
            "message": "Lead deleted successfully",
            "lead_id": lead_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "Failed to delete lead",
            lead_id=lead_id,
            error=str(e),
            exc_info=True
        )
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete lead: {str(e)}"
        )


@router.get("/enrich", response_model=List[EnrichmentResult])
async def list_leads_enrichment(
    limit: int = 100,
    offset: int = 0,
    enrichment_status: str = None,
    db: Session = Depends(get_db)
):
    """
    List leads with their enrichment status.
    
    Returns a paginated list of leads with basic
    enrichment information.
    """
    try:
        query = db.query(Lead)
        
        # Apply status filter
        if enrichment_status:
            query = query.filter(Lead.enrichment_status == enrichment_status)
        
        # Apply pagination and ordering
        leads = query.order_by(Lead.created_at.desc()).offset(offset).limit(limit).all()
        
        # Convert to enrichment results (simplified)
        enrichment_results = []
        for lead in leads:
            # Create minimal enrichment result
            normalized_lead = LeadIn(
                first_name=lead.first_name,
                last_name=lead.last_name,
                email=lead.email,
                zip_code=lead.zip_code,
                company=lead.company,
                job_title=lead.job_title,
                metadata=lead.metadata
            )
            
            enrichment_result = EnrichmentResult(
                lead_id=str(lead.id),
                normalized=normalized_lead,
                contacts={},
                evidence=[],
                enrichment_status=lead.enrichment_status,
                confidence_score=0.0,
                created_at=lead.created_at,
                updated_at=lead.updated_at
            )
            
            enrichment_results.append(enrichment_result)
        
        return enrichment_results
        
    except Exception as e:
        logger.error(
            "Failed to list leads enrichment",
            error=str(e),
            exc_info=True
        )
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list leads enrichment: {str(e)}"
        )
