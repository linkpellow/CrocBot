"""
Batch processing endpoints for CrokBot API.
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
import structlog
import uuid
from datetime import datetime

from packages.common.models.database import get_db
from packages.common.models.leads import Lead
from packages.common.models.jobs import Job
from packages.common.schemas import (
    BatchEnrichmentRequest,
    BatchEnrichmentResponse,
    JobCreateRequest,
    JobUpdateRequest,
    JobStatusResponse
)
from apps.worker.tasks.enrichment import process_batch

logger = structlog.get_logger()
router = APIRouter()


@router.post("/batch", response_model=BatchEnrichmentResponse)
async def create_batch_enrichment(
    request: BatchEnrichmentRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Create a new batch enrichment job.
    
    This endpoint accepts a list of leads and creates a batch job for processing.
    The job is processed asynchronously in the background.
    """
    try:
        logger.info(
            "Creating batch enrichment job",
            total_leads=len(request.leads),
            priority=request.priority
        )
        
        # Create job record
        job = Job(
            name=f"Batch Enrichment - {len(request.leads)} leads",
            status="pending",
            total_leads=len(request.leads),
            priority=request.priority.value if request.priority else 5,
            metadata=request.metadata or {}
        )
        
        db.add(job)
        db.commit()
        db.refresh(job)
        
        # Create lead records
        leads_created = 0
        leads_rejected = 0
        
        for lead_data in request.leads:
            try:
                # Validate lead data
                if not lead_data.first_name or not lead_data.last_name:
                    leads_rejected += 1
                    continue
                
                # Create lead record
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
                leads_created += 1
                
            except Exception as e:
                logger.warning(
                    "Failed to create lead record",
                    lead_data=lead_data.dict(),
                    error=str(e)
                )
                leads_rejected += 1
        
        db.commit()
        
        # Update job with actual counts
        job.total_leads = leads_created
        db.commit()
        
        # Start background processing
        background_tasks.add_task(process_batch, str(job.id))
        
        # Create response
        response = BatchEnrichmentResponse(
            job_id=str(job.id),
            total_leads=len(request.leads),
            accepted_leads=leads_created,
            rejected_leads=leads_rejected,
            status_url=f"/api/v1/status/{job.id}",
            metadata={
                "enrichment_options": request.enrichment_options,
                "priority": request.priority.value if request.priority else 5
            }
        )
        
        logger.info(
            "Batch enrichment job created successfully",
            job_id=str(job.id),
            accepted_leads=leads_created,
            rejected_leads=leads_rejected
        )
        
        return response
        
    except Exception as e:
        logger.error(
            "Failed to create batch enrichment job",
            error=str(e),
            exc_info=True
        )
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create batch enrichment job: {str(e)}"
        )


@router.get("/batch/{job_id}", response_model=JobStatusResponse)
async def get_batch_status(
    job_id: str,
    db: Session = Depends(get_db)
):
    """
    Get the status of a batch enrichment job.
    
    Returns detailed information about the job progress, including
    task summaries and estimated completion time.
    """
    try:
        # Get job
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        # Get task summary
        from packages.common.models.jobs import Task
        from packages.common.schemas import TaskStatus
        
        tasks = db.query(Task).filter(Task.job_id == job_id).all()
        
        # Count tasks by status
        tasks_summary = {}
        for status in TaskStatus:
            tasks_summary[status] = len([t for t in tasks if t.status == status.value])
        
        # Get recent tasks
        recent_tasks = sorted(tasks, key=lambda t: t.updated_at, reverse=True)[:10]
        
        # Calculate estimated time remaining
        estimated_time_remaining = None
        if job.status == "in_progress" and job.processed_leads > 0:
            # Simple estimation based on current progress
            if job.processed_leads > 0:
                avg_time_per_lead = 30  # seconds - placeholder
                remaining_leads = job.total_leads - job.processed_leads
                estimated_time_remaining = remaining_leads * avg_time_per_lead
        
        response = JobStatusResponse(
            job=job,
            tasks_summary=tasks_summary,
            recent_tasks=recent_tasks,
            estimated_time_remaining=estimated_time_remaining
        )
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "Failed to get batch status",
            job_id=job_id,
            error=str(e),
            exc_info=True
        )
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get batch status: {str(e)}"
        )


@router.put("/batch/{job_id}")
async def update_batch_job(
    job_id: str,
    request: JobUpdateRequest,
    db: Session = Depends(get_db)
):
    """
    Update a batch enrichment job.
    
    Allows updating job name, priority, and status.
    """
    try:
        # Get job
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        # Update fields
        if request.name is not None:
            job.name = request.name
        if request.priority is not None:
            job.priority = request.priority.value
        if request.status is not None:
            job.status = request.status.value
        if request.metadata is not None:
            job.metadata.update(request.metadata)
        
        job.updated_at = datetime.utcnow()
        db.commit()
        
        logger.info(
            "Batch job updated successfully",
            job_id=job_id,
            updates=request.dict(exclude_unset=True)
        )
        
        return {"message": "Job updated successfully", "job_id": job_id}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "Failed to update batch job",
            job_id=job_id,
            error=str(e),
            exc_info=True
        )
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update batch job: {str(e)}"
        )


@router.delete("/batch/{job_id}")
async def cancel_batch_job(
    job_id: str,
    db: Session = Depends(get_db)
):
    """
    Cancel a batch enrichment job.
    
    Marks the job as cancelled and stops further processing.
    """
    try:
        # Get job
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        # Check if job can be cancelled
        if job.status in ["completed", "failed", "cancelled"]:
            raise HTTPException(
                status_code=400,
                detail=f"Job cannot be cancelled in status: {job.status}"
            )
        
        # Cancel job
        job.status = "cancelled"
        job.completed_at = datetime.utcnow()
        job.updated_at = datetime.utcnow()
        
        # Cancel related tasks
        from packages.common.models.jobs import Task
        tasks = db.query(Task).filter(Task.job_id == job_id).all()
        for task in tasks:
            if task.status in ["pending", "in_progress"]:
                task.status = "cancelled"
                task.completed_at = datetime.utcnow()
                task.updated_at = datetime.utcnow()
        
        db.commit()
        
        logger.info(
            "Batch job cancelled successfully",
            job_id=job_id
        )
        
        return {"message": "Job cancelled successfully", "job_id": job_id}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "Failed to cancel batch job",
            job_id=job_id,
            error=str(e),
            exc_info=True
        )
        raise HTTPException(
            status_code=500,
            detail=f"Failed to cancel batch job: {str(e)}"
        )


@router.get("/batch", response_model=List[Job])
async def list_batch_jobs(
    limit: int = 100,
    offset: int = 0,
    status: str = None,
    db: Session = Depends(get_db)
):
    """
    List batch enrichment jobs.
    
    Returns a paginated list of jobs with optional status filtering.
    """
    try:
        query = db.query(Job)
        
        # Apply status filter
        if status:
            query = query.filter(Job.status == status)
        
        # Apply pagination
        jobs = query.order_by(Job.created_at.desc()).offset(offset).limit(limit).all()
        
        return jobs
        
    except Exception as e:
        logger.error(
            "Failed to list batch jobs",
            error=str(e),
            exc_info=True
        )
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list batch jobs: {str(e)}"
        )
