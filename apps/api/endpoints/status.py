"""
Status and monitoring endpoints for CrokBot API.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Dict, Any, List
import structlog
from datetime import datetime, timedelta

from packages.common.models.database import get_db
from packages.common.models.leads import Lead
from packages.common.models.jobs import Job, Task
from packages.common.models.exports import Export
from packages.common.schemas import JobStatus, TaskStatus

logger = structlog.get_logger()
router = APIRouter()


@router.get("/status")
async def get_system_status():
    """
    Get overall system status and health.
    
    Returns a comprehensive overview of the system including
    job counts, lead counts, and system health indicators.
    """
    try:
        db = next(get_db())
        
        # Get basic counts
        total_leads = db.query(func.count(Lead.id)).scalar() or 0
        total_jobs = db.query(func.count(Job.id)).scalar() or 0
        total_tasks = db.query(func.count(Task.id)).scalar() or 0
        total_exports = db.query(func.count(Export.id)).scalar() or 0
        
        # Get job status counts
        job_status_counts = {}
        for status in JobStatus:
            count = db.query(func.count(Job.id)).filter(Job.status == status.value).scalar() or 0
            job_status_counts[status.value] = count
        
        # Get task status counts
        task_status_counts = {}
        for status in TaskStatus:
            count = db.query(func.count(Task.id)).filter(Task.status == status.value).scalar() or 0
            task_status_counts[status.value] = count
        
        # Get lead enrichment status counts
        lead_status_counts = {}
        lead_statuses = db.query(Lead.enrichment_status, func.count(Lead.id)).group_by(Lead.enrichment_status).all()
        for status, count in lead_statuses:
            lead_status_counts[status] = count
        
        # Get recent activity
        recent_jobs = db.query(Job).order_by(Job.updated_at.desc()).limit(5).all()
        recent_tasks = db.query(Task).order_by(Task.updated_at.desc()).limit(10).all()
        
        # Calculate system health
        system_health = "healthy"
        warnings = []
        
        # Check for stuck jobs
        stuck_jobs = db.query(Job).filter(
            Job.status == "in_progress",
            Job.updated_at < datetime.utcnow() - timedelta(hours=1)
        ).count()
        
        if stuck_jobs > 0:
            system_health = "degraded"
            warnings.append(f"{stuck_jobs} jobs appear to be stuck")
        
        # Check for failed tasks
        failed_tasks = db.query(Task).filter(Task.status == "failed").count()
        if failed_tasks > 10:
            system_health = "degraded"
            warnings.append(f"{failed_tasks} tasks have failed")
        
        # Check for long-running jobs
        long_running_jobs = db.query(Job).filter(
            Job.status == "in_progress",
            Job.started_at < datetime.utcnow() - timedelta(hours=2)
        ).count()
        
        if long_running_jobs > 0:
            warnings.append(f"{long_running_jobs} jobs have been running for over 2 hours")
        
        status_response = {
            "system_health": system_health,
            "timestamp": datetime.utcnow().isoformat(),
            "warnings": warnings,
            "counts": {
                "leads": total_leads,
                "jobs": total_jobs,
                "tasks": total_tasks,
                "exports": total_exports
            },
            "job_status": job_status_counts,
            "task_status": task_status_counts,
            "lead_status": lead_status_counts,
            "recent_activity": {
                "jobs": [
                    {
                        "id": str(job.id),
                        "name": job.name,
                        "status": job.status,
                        "updated_at": job.updated_at.isoformat()
                    }
                    for job in recent_jobs
                ],
                "tasks": [
                    {
                        "id": str(task.id),
                        "job_id": str(task.job_id),
                        "type": task.task_type,
                        "status": task.status,
                        "updated_at": task.updated_at.isoformat()
                    }
                    for task in recent_tasks
                ]
            }
        }
        
        return status_response
        
    except Exception as e:
        logger.error(
            "Failed to get system status",
            error=str(e),
            exc_info=True
        )
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get system status: {str(e)}"
        )
    finally:
        if 'db' in locals():
            db.close()


@router.get("/status/jobs")
async def get_jobs_status(
    limit: int = 100,
    offset: int = 0,
    status: str = None,
    db: Session = Depends(get_db)
):
    """
    Get status of all jobs with optional filtering.
    
    Returns a paginated list of jobs with their current status
    and progress information.
    """
    try:
        query = db.query(Job)
        
        # Apply status filter
        if status:
            query = query.filter(Job.status == status)
        
        # Apply pagination and ordering
        jobs = query.order_by(Job.created_at.desc()).offset(offset).limit(limit).all()
        
        # Format response
        jobs_response = []
        for job in jobs:
            job_data = {
                "id": str(job.id),
                "name": job.name,
                "status": job.status,
                "total_leads": job.total_leads,
                "processed_leads": job.processed_leads,
                "successful_leads": job.successful_leads,
                "failed_leads": job.failed_leads,
                "progress_percentage": float(job.progress_percentage),
                "priority": job.priority,
                "created_at": job.created_at.isoformat(),
                "updated_at": job.updated_at.isoformat(),
                "started_at": job.started_at.isoformat() if job.started_at else None,
                "completed_at": job.completed_at.isoformat() if job.completed_at else None
            }
            jobs_response.append(job_data)
        
        return {
            "jobs": jobs_response,
            "pagination": {
                "limit": limit,
                "offset": offset,
                "total": len(jobs_response)
            }
        }
        
    except Exception as e:
        logger.error(
            "Failed to get jobs status",
            error=str(e),
            exc_info=True
        )
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get jobs status: {str(e)}"
        )


@router.get("/status/jobs/{job_id}")
async def get_job_detailed_status(
    job_id: str,
    db: Session = Depends(get_db)
):
    """
    Get detailed status of a specific job.
    
    Returns comprehensive information about a job including
    all related tasks and their status.
    """
    try:
        # Get job
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        # Get all tasks for this job
        tasks = db.query(Task).filter(Task.job_id == job_id).all()
        
        # Get leads for this job (if relationship exists)
        # TODO: Implement proper lead-job relationship
        leads = []
        
        # Format tasks
        tasks_data = []
        for task in tasks:
            task_data = {
                "id": str(task.id),
                "type": task.task_type,
                "status": task.status,
                "priority": task.priority,
                "attempts": task.attempts,
                "max_attempts": task.max_attempts,
                "created_at": task.created_at.isoformat(),
                "updated_at": task.updated_at.isoformat(),
                "started_at": task.started_at.isoformat() if task.started_at else None,
                "completed_at": task.completed_at.isoformat() if task.completed_at else None,
                "error_message": task.error_message
            }
            tasks_data.append(task_data)
        
        # Calculate task statistics
        task_stats = {}
        for status in TaskStatus:
            task_stats[status.value] = len([t for t in tasks if t.status == status.value])
        
        # Calculate estimated completion time
        estimated_completion = None
        if job.status == "in_progress" and job.processed_leads > 0:
            # Simple estimation
            avg_time_per_lead = 30  # seconds - placeholder
            remaining_leads = job.total_leads - job.processed_leads
            estimated_completion = datetime.utcnow() + timedelta(seconds=remaining_leads * avg_time_per_lead)
        
        response = {
            "job": {
                "id": str(job.id),
                "name": job.name,
                "status": job.status,
                "total_leads": job.total_leads,
                "processed_leads": job.processed_leads,
                "successful_leads": job.successful_leads,
                "failed_leads": job.failed_leads,
                "progress_percentage": float(job.progress_percentage),
                "priority": job.priority,
                "created_at": job.created_at.isoformat(),
                "updated_at": job.updated_at.isoformat(),
                "started_at": job.started_at.isoformat() if job.started_at else None,
                "completed_at": job.completed_at.isoformat() if job.completed_at else None,
                "estimated_completion": estimated_completion.isoformat() if estimated_completion else None
            },
            "tasks": {
                "total": len(tasks),
                "statistics": task_stats,
                "list": tasks_data
            },
            "leads": {
                "total": len(leads),
                "list": leads
            }
        }
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "Failed to get job detailed status",
            job_id=job_id,
            error=str(e),
            exc_info=True
        )
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get job detailed status: {str(e)}"
        )


@router.get("/status/tasks")
async def get_tasks_status(
    limit: int = 100,
    offset: int = 0,
    status: str = None,
    task_type: str = None,
    job_id: str = None,
    db: Session = Depends(get_db)
):
    """
    Get status of all tasks with optional filtering.
    
    Returns a paginated list of tasks with their current status
    and execution information.
    """
    try:
        query = db.query(Task)
        
        # Apply filters
        if status:
            query = query.filter(Task.status == status)
        if task_type:
            query = query.filter(Task.task_type == task_type)
        if job_id:
            query = query.filter(Task.job_id == job_id)
        
        # Apply pagination and ordering
        tasks = query.order_by(Task.created_at.desc()).offset(offset).limit(limit).all()
        
        # Format response
        tasks_response = []
        for task in tasks:
            task_data = {
                "id": str(task.id),
                "job_id": str(task.job_id),
                "lead_id": str(task.lead_id) if task.lead_id else None,
                "type": task.task_type,
                "status": task.status,
                "priority": task.priority,
                "attempts": task.attempts,
                "max_attempts": task.max_attempts,
                "created_at": task.created_at.isoformat(),
                "updated_at": task.updated_at.isoformat(),
                "started_at": task.started_at.isoformat() if task.started_at else None,
                "completed_at": task.completed_at.isoformat() if task.completed_at else None,
                "error_message": task.error_message
            }
            tasks_response.append(task_data)
        
        return {
            "tasks": tasks_response,
            "pagination": {
                "limit": limit,
                "offset": offset,
                "total": len(tasks_response)
            }
        }
        
    except Exception as e:
        logger.error(
            "Failed to get tasks status",
            error=str(e),
            exc_info=True
        )
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get tasks status: {str(e)}"
        )


@router.get("/status/leads")
async def get_leads_status(
    limit: int = 100,
    offset: int = 0,
    enrichment_status: str = None,
    db: Session = Depends(get_db)
):
    """
    Get status of all leads with optional filtering.
    
    Returns a paginated list of leads with their enrichment status
    and basic information.
    """
    try:
        query = db.query(Lead)
        
        # Apply status filter
        if enrichment_status:
            query = query.filter(Lead.enrichment_status == enrichment_status)
        
        # Apply pagination and ordering
        leads = query.order_by(Lead.created_at.desc()).offset(offset).limit(limit).all()
        
        # Format response
        leads_response = []
        for lead in leads:
            lead_data = {
                "id": str(lead.id),
                "first_name": lead.first_name,
                "last_name": lead.last_name,
                "email": lead.email,
                "company": lead.company,
                "enrichment_status": lead.enrichment_status,
                "last_enriched_at": lead.last_enriched_at.isoformat() if lead.last_enriched_at else None,
                "created_at": lead.created_at.isoformat(),
                "updated_at": lead.updated_at.isoformat()
            }
            leads_response.append(lead_data)
        
        return {
            "leads": leads_response,
            "pagination": {
                "limit": limit,
                "offset": offset,
                "total": len(leads_response)
            }
        }
        
    except Exception as e:
        logger.error(
            "Failed to get leads status",
            error=str(e),
            exc_info=True
        )
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get leads status: {str(e)}"
        )
