"""
Freshness and scheduling schemas for CrokBot.
"""

from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from datetime import datetime


class FreshnessRuleSchema(BaseModel):
    """Schema for freshness rules."""
    lead_type: str = Field(..., description="Type of lead (email, phone, company, etc.)")
    max_age_days: int = Field(..., description="Maximum age in days before refresh is needed")
    refresh_priority: int = Field(..., description="Refresh priority (1=highest, 5=lowest)")
    enabled: bool = Field(True, description="Whether this rule is enabled")
    batch_size: int = Field(100, description="Number of leads to process in each batch")
    max_concurrent: int = Field(10, description="Maximum concurrent jobs for this type")
    created_at: Optional[datetime] = Field(None, description="When this rule was created")


class RefreshJobSchema(BaseModel):
    """Schema for refresh jobs."""
    job_id: str = Field(..., description="Unique identifier for the refresh job")
    lead_ids: List[str] = Field(..., description="List of lead IDs to refresh")
    lead_type: str = Field(..., description="Type of leads being refreshed")
    priority: int = Field(..., description="Job priority (1=highest, 5=lowest)")
    status: str = Field(..., description="Current job status")
    created_at: Optional[datetime] = Field(None, description="When the job was created")
    started_at: Optional[datetime] = Field(None, description="When the job started processing")
    completed_at: Optional[datetime] = Field(None, description="When the job completed")
    total_leads: int = Field(0, description="Total number of leads in the job")
    processed_leads: int = Field(0, description="Number of leads processed so far")
    successful_refreshes: int = Field(0, description="Number of successful refreshes")
    failed_refreshes: int = Field(0, description="Number of failed refreshes")
    error_message: Optional[str] = Field(None, description="Error message if job failed")


class StaleLeadSchema(BaseModel):
    """Schema for stale leads."""
    lead_id: str = Field(..., description="Unique identifier for the lead")
    lead_type: str = Field(..., description="Type of lead")
    last_refreshed: Optional[datetime] = Field(None, description="When the lead was last refreshed")
    age_days: int = Field(..., description="Age of the lead in days")
    refresh_priority: int = Field(..., description="Refresh priority for this lead")
    source: str = Field(..., description="Source of the lead")
    confidence_score: float = Field(..., description="Confidence score for the lead")
    created_at: Optional[datetime] = Field(None, description="When this record was created")


class RefreshTriggerRequest(BaseModel):
    """Request to trigger a manual refresh."""
    lead_type: str = Field(..., description="Type of leads to refresh")
    max_age_days: Optional[int] = Field(None, description="Maximum age filter for leads")
    batch_size: Optional[int] = Field(None, description="Custom batch size for this refresh")


class RefreshTriggerResponse(BaseModel):
    """Response from triggering a refresh."""
    message: str = Field(..., description="Status message")
    lead_type: str = Field(..., description="Type of leads being refreshed")
    max_age_days: Optional[int] = Field(None, description="Maximum age filter applied")
    batch_size: Optional[int] = Field(None, description="Batch size used")
    triggered_at: datetime = Field(..., description="When the refresh was triggered")


class JobStatusResponse(BaseModel):
    """Response for job status."""
    job_id: str = Field(..., description="Unique identifier for the refresh job")
    lead_type: str = Field(..., description="Type of leads being refreshed")
    priority: int = Field(..., description="Job priority")
    status: str = Field(..., description="Current job status")
    total_leads: int = Field(..., description="Total number of leads in the job")
    processed_leads: int = Field(..., description="Number of leads processed so far")
    successful_refreshes: int = Field(..., description="Number of successful refreshes")
    failed_refreshes: int = Field(..., description="Number of failed refreshes")
    created_at: Optional[datetime] = Field(None, description="When the job was created")
    started_at: Optional[datetime] = Field(None, description="When the job started processing")
    completed_at: Optional[datetime] = Field(None, description="When the job completed")
    error_message: Optional[str] = Field(None, description="Error message if job failed")


class SchedulerStatusResponse(BaseModel):
    """Response for scheduler status."""
    is_running: bool = Field(..., description="Whether the scheduler is currently running")
    active_jobs: int = Field(..., description="Number of currently active jobs")
    completed_jobs: int = Field(..., description="Number of completed jobs")
    total_jobs_created: int = Field(..., description="Total jobs created since startup")
    total_jobs_completed: int = Field(..., description="Total jobs completed since startup")
    total_leads_refreshed: int = Field(..., description="Total leads refreshed since startup")
    freshness_rules: Dict[str, Dict[str, Any]] = Field(..., description="Current freshness rules")
    last_updated: datetime = Field(..., description="When this status was last updated")


class FreshnessStatusResponse(BaseModel):
    """Response for freshness status."""
    scheduler_status: SchedulerStatusResponse = Field(..., description="Current scheduler status")
    stale_leads_count: int = Field(..., description="Total number of stale leads")
    next_refresh_window: Optional[datetime] = Field(None, description="Next scheduled refresh window")
    last_refresh_cycle: Optional[datetime] = Field(None, description="Last refresh cycle completion")
    system_health: str = Field(..., description="Overall system health status")


class AddStaleLeadRequest(BaseModel):
    """Request to add a stale lead."""
    lead_id: str = Field(..., description="Unique identifier for the lead")
    lead_type: str = Field(..., description="Type of lead")
    source: str = Field(..., description="Source of the lead")
    confidence_score: float = Field(..., description="Confidence score for the lead")
    last_refreshed: Optional[datetime] = Field(None, description="When the lead was last refreshed")


class BatchAddStaleLeadsRequest(BaseModel):
    """Request to add multiple stale leads in batch."""
    leads: List[AddStaleLeadRequest] = Field(..., description="List of leads to add")


class UpdateFreshnessRuleRequest(BaseModel):
    """Request to update a freshness rule."""
    lead_type: str = Field(..., description="Type of lead to update rule for")
    max_age_days: Optional[int] = Field(None, description="New maximum age in days")
    refresh_priority: Optional[int] = Field(None, description="New refresh priority")
    enabled: Optional[bool] = Field(None, description="Whether to enable/disable the rule")
    batch_size: Optional[int] = Field(None, description="New batch size")
    max_concurrent: Optional[int] = Field(None, description="New maximum concurrent jobs")


class SchedulerControlRequest(BaseModel):
    """Request to control the scheduler."""
    action: str = Field(..., description="Action to perform (start, stop, restart)")
    force: bool = Field(False, description="Whether to force the action")


class SchedulerControlResponse(BaseModel):
    """Response from scheduler control actions."""
    message: str = Field(..., description="Status message")
    status: str = Field(..., description="Current scheduler status")
    action_performed: str = Field(..., description="Action that was performed")
    timestamp: datetime = Field(..., description="When the action was performed")


class RefreshMetricsResponse(BaseModel):
    """Response for refresh metrics."""
    total_refreshes: int = Field(..., description="Total number of refreshes performed")
    successful_refreshes: int = Field(..., description="Number of successful refreshes")
    failed_refreshes: int = Field(..., description="Number of failed refreshes")
    average_refresh_time: float = Field(..., description="Average time per refresh in seconds")
    refresh_success_rate: float = Field(..., description="Success rate as a percentage")
    last_24_hours: Dict[str, int] = Field(..., description="Refresh counts for last 24 hours")
    lead_type_breakdown: Dict[str, Dict[str, int]] = Field(..., description="Breakdown by lead type")
    generated_at: datetime = Field(..., description="When these metrics were generated")
