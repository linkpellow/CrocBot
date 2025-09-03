"""
Freshness endpoints for CrokBot API.
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
import structlog
from datetime import datetime, timedelta

from packages.database import get_db
from packages.scheduler import create_freshness_scheduler, FreshnessRule
from packages.schemas.freshness import (
    FreshnessStatusResponse,
    RefreshTriggerRequest,
    RefreshTriggerResponse,
    JobStatusResponse,
    SchedulerStatusResponse
)

logger = structlog.get_logger()

router = APIRouter(prefix="/freshness", tags=["freshness"])

# Global scheduler instance
_freshness_scheduler = None


async def get_freshness_scheduler():
    """Get or create the global freshness scheduler."""
    global _freshness_scheduler
    if _freshness_scheduler is None:
        _freshness_scheduler = await create_freshness_scheduler()
        # Start the scheduler
        await _freshness_scheduler.start_scheduler()
        logger.info("Freshness scheduler started")
    return _freshness_scheduler


@router.get("/status", response_model=SchedulerStatusResponse)
async def get_freshness_status(
    scheduler = Depends(get_freshness_scheduler)
):
    """Get the current freshness scheduler status."""
    try:
        status = scheduler.get_scheduler_status()
        return SchedulerStatusResponse(
            is_running=status["is_running"],
            active_jobs=status["active_jobs"],
            completed_jobs=status["completed_jobs"],
            total_jobs_created=status["total_jobs_created"],
            total_jobs_completed=status["total_jobs_completed"],
            total_leads_refreshed=status["total_leads_refreshed"],
            freshness_rules=status["freshness_rules"],
            last_updated=datetime.utcnow()
        )
    except Exception as e:
        logger.error(f"Failed to get freshness status: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get freshness status: {str(e)}")


@router.post("/refresh/trigger", response_model=RefreshTriggerResponse)
async def trigger_refresh(
    request: RefreshTriggerRequest,
    background_tasks: BackgroundTasks,
    scheduler = Depends(get_freshness_scheduler)
):
    """Manually trigger a refresh for a specific lead type."""
    try:
        logger.info(f"Manual refresh triggered for {request.lead_type}")
        
        # Trigger the refresh in the background
        background_tasks.add_task(
            _trigger_refresh_background,
            scheduler,
            request.lead_type,
            request.max_age_days,
            request.batch_size
        )
        
        return RefreshTriggerResponse(
            message=f"Refresh triggered for {request.lead_type}",
            lead_type=request.lead_type,
            max_age_days=request.max_age_days,
            batch_size=request.batch_size,
            triggered_at=datetime.utcnow()
        )
        
    except Exception as e:
        logger.error(f"Failed to trigger refresh: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to trigger refresh: {str(e)}")


async def _trigger_refresh_background(
    scheduler,
    lead_type: str,
    max_age_days: Optional[int],
    batch_size: Optional[int]
):
    """Background task to trigger refresh."""
    try:
        result = await scheduler.trigger_manual_refresh(
            lead_type=lead_type,
            max_age_days=max_age_days,
            batch_size=batch_size
        )
        logger.info(f"Background refresh completed: {result}")
    except Exception as e:
        logger.error(f"Background refresh failed: {e}")


@router.get("/refresh/jobs", response_model=List[JobStatusResponse])
async def list_refresh_jobs(
    status: Optional[str] = None,
    lead_type: Optional[str] = None,
    scheduler = Depends(get_freshness_scheduler)
):
    """List refresh jobs with optional filtering."""
    try:
        jobs = []
        
        # Get active jobs
        for job in scheduler.active_jobs.values():
            if status and job.status != status:
                continue
            if lead_type and job.lead_type != lead_type:
                continue
            
            job_status = scheduler.get_job_status(job.job_id)
            if job_status:
                jobs.append(JobStatusResponse(**job_status))
        
        # Get completed jobs
        for job in scheduler.completed_jobs.values():
            if status and job.status != status:
                continue
            if lead_type and job.lead_type != lead_type:
                continue
            
            job_status = scheduler.get_job_status(job.job_id)
            if job_status:
                jobs.append(JobStatusResponse(**job_status))
        
        # Sort by creation time (newest first)
        jobs.sort(key=lambda x: x.created_at or datetime.min, reverse=True)
        
        return jobs
        
    except Exception as e:
        logger.error(f"Failed to list refresh jobs: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to list refresh jobs: {str(e)}")


@router.get("/refresh/jobs/{job_id}", response_model=JobStatusResponse)
async def get_refresh_job_status(
    job_id: str,
    scheduler = Depends(get_freshness_scheduler)
):
    """Get the status of a specific refresh job."""
    try:
        job_status = scheduler.get_job_status(job_id)
        if not job_status:
            raise HTTPException(status_code=404, detail=f"Refresh job {job_id} not found")
        
        return JobStatusResponse(**job_status)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get job status for {job_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get job status: {str(e)}")


@router.post("/refresh/leads/add")
async def add_stale_lead(
    lead_id: str,
    lead_type: str,
    source: str,
    confidence_score: float,
    last_refreshed: Optional[datetime] = None,
    scheduler = Depends(get_freshness_scheduler)
):
    """Add a lead to the stale leads tracking."""
    try:
        await scheduler.add_stale_lead(
            lead_id=lead_id,
            lead_type=lead_type,
            source=source,
            confidence_score=confidence_score,
            last_refreshed=last_refreshed
        )
        
        return {
            "message": f"Lead {lead_id} added to stale leads tracking",
            "lead_id": lead_id,
            "lead_type": lead_type,
            "added_at": datetime.utcnow()
        }
        
    except Exception as e:
        logger.error(f"Failed to add stale lead {lead_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to add stale lead: {str(e)}")


@router.post("/refresh/leads/batch")
async def add_stale_leads_batch(
    leads: List[Dict[str, Any]],
    scheduler = Depends(get_freshness_scheduler)
):
    """Add multiple leads to stale leads tracking in batch."""
    try:
        added_count = 0
        failed_count = 0
        
        for lead_data in leads:
            try:
                await scheduler.add_stale_lead(
                    lead_id=lead_data["lead_id"],
                    lead_type=lead_data["lead_type"],
                    source=lead_data["source"],
                    confidence_score=lead_data["confidence_score"],
                    last_refreshed=lead_data.get("last_refreshed")
                )
                added_count += 1
            except Exception as e:
                logger.warning(f"Failed to add lead {lead_data.get('lead_id', 'unknown')}: {e}")
                failed_count += 1
        
        return {
            "message": f"Batch add completed: {added_count} added, {failed_count} failed",
            "total_requested": len(leads),
            "added_count": added_count,
            "failed_count": failed_count,
            "completed_at": datetime.utcnow()
        }
        
    except Exception as e:
        logger.error(f"Failed to add stale leads batch: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to add stale leads batch: {str(e)}")


@router.get("/rules", response_model=List[Dict[str, Any]])
async def get_freshness_rules(
    scheduler = Depends(get_freshness_scheduler)
):
    """Get all freshness rules."""
    try:
        status = scheduler.get_scheduler_status()
        return [
            {
                "lead_type": lead_type,
                **rule_data
            }
            for lead_type, rule_data in status["freshness_rules"].items()
        ]
        
    except Exception as e:
        logger.error(f"Failed to get freshness rules: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get freshness rules: {str(e)}")


@router.post("/rules/update")
async def update_freshness_rule(
    lead_type: str,
    max_age_days: Optional[int] = None,
    refresh_priority: Optional[int] = None,
    enabled: Optional[bool] = None,
    batch_size: Optional[int] = None,
    max_concurrent: Optional[int] = None,
    scheduler = Depends(get_freshness_scheduler)
):
    """Update a freshness rule."""
    try:
        # Get current rule
        status = scheduler.get_scheduler_status()
        current_rule = status["freshness_rules"].get(lead_type)
        
        if not current_rule:
            raise HTTPException(status_code=404, detail=f"Freshness rule for {lead_type} not found")
        
        # Create updated rule
        updated_rule = FreshnessRule(
            lead_type=lead_type,
            max_age_days=max_age_days or current_rule["max_age_days"],
            refresh_priority=refresh_priority or current_rule["refresh_priority"],
            enabled=enabled if enabled is not None else current_rule["enabled"],
            batch_size=batch_size or current_rule["batch_size"],
            max_concurrent=max_concurrent or current_rule["max_concurrent"]
        )
        
        # Update the rule in the scheduler
        scheduler.freshness_rules[lead_type] = updated_rule
        
        # Update database
        await _update_rule_in_database(scheduler, updated_rule)
        
        return {
            "message": f"Freshness rule for {lead_type} updated successfully",
            "lead_type": lead_type,
            "updated_rule": {
                "max_age_days": updated_rule.max_age_days,
                "refresh_priority": updated_rule.refresh_priority,
                "enabled": updated_rule.enabled,
                "batch_size": updated_rule.batch_size,
                "max_concurrent": updated_rule.max_concurrent
            },
            "updated_at": datetime.utcnow()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update freshness rule for {lead_type}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to update freshness rule: {str(e)}")


async def _update_rule_in_database(scheduler, rule: FreshnessRule):
    """Update a rule in the database."""
    try:
        import sqlite3
        conn = sqlite3.connect(str(scheduler.db_path))
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE freshness_rules 
            SET max_age_days = ?, refresh_priority = ?, enabled = ?, 
                batch_size = ?, max_concurrent = ?
            WHERE lead_type = ?
        """, (
            rule.max_age_days,
            rule.refresh_priority,
            rule.enabled,
            rule.batch_size,
            rule.max_concurrent,
            rule.lead_type
        ))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Updated freshness rule for {rule.lead_type} in database")
        
    except Exception as e:
        logger.error(f"Failed to update rule in database: {e}")
        raise


@router.post("/scheduler/start")
async def start_scheduler(
    scheduler = Depends(get_freshness_scheduler)
):
    """Start the freshness scheduler."""
    try:
        if scheduler.is_running:
            return {"message": "Scheduler is already running", "status": "running"}
        
        await scheduler.start_scheduler()
        return {"message": "Freshness scheduler started successfully", "status": "started"}
        
    except Exception as e:
        logger.error(f"Failed to start scheduler: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to start scheduler: {str(e)}")


@router.post("/scheduler/stop")
async def stop_scheduler(
    scheduler = Depends(get_freshness_scheduler)
):
    """Stop the freshness scheduler."""
    try:
        if not scheduler.is_running:
            return {"message": "Scheduler is not running", "status": "stopped"}
        
        await scheduler.stop_scheduler()
        return {"message": "Freshness scheduler stopped successfully", "status": "stopped"}
        
    except Exception as e:
        logger.error(f"Failed to stop scheduler: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to stop scheduler: {str(e)}")


@router.post("/scheduler/restart")
async def restart_scheduler(
    scheduler = Depends(get_freshness_scheduler)
):
    """Restart the freshness scheduler."""
    try:
        if scheduler.is_running:
            await scheduler.stop_scheduler()
        
        await scheduler.start_scheduler()
        return {"message": "Freshness scheduler restarted successfully", "status": "restarted"}
        
    except Exception as e:
        logger.error(f"Failed to restart scheduler: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to restart scheduler: {str(e)}")
