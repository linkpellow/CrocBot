"""
Job and task management schemas for CrokBot.
Defines the data contracts for batch processing jobs and individual tasks.
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, validator
from enum import Enum
from .leads import LeadIn


class JobStatus(str, Enum):
    """Status of a batch job."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"


class TaskStatus(str, Enum):
    """Status of an individual task."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    RETRY = "retry"
    CANCELLED = "cancelled"


class TaskType(str, Enum):
    """Types of tasks that can be performed."""
    SCRAPE = "scrape"
    VALIDATE = "validate"
    ENRICH = "enrich"
    RESOLVE = "resolve"
    SCORE = "score"
    EXPORT = "export"
    NOTIFY = "notify"


class JobPriority(int, Enum):
    """Priority levels for jobs."""
    LOW = 1
    NORMAL = 5
    HIGH = 8
    URGENT = 10


class Job(BaseModel):
    """Batch job for processing multiple leads."""
    id: str = Field(..., description="Unique job identifier")
    name: str = Field(..., description="Human-readable job name")
    status: JobStatus = Field(JobStatus.PENDING, description="Current job status")
    total_leads: int = Field(0, ge=0, description="Total number of leads in job")
    processed_leads: int = Field(0, ge=0, description="Number of leads processed")
    failed_leads: int = Field(0, ge=0, description="Number of leads that failed")
    successful_leads: int = Field(0, ge=0, description="Number of leads successfully processed")
    priority: JobPriority = Field(JobPriority.NORMAL, description="Job priority level")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="When job was created")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="When job was last updated")
    started_at: Optional[datetime] = Field(None, description="When job processing started")
    completed_at: Optional[datetime] = Field(None, description="When job completed")
    estimated_completion: Optional[datetime] = Field(None, description="Estimated completion time")
    progress_percentage: float = Field(0.0, ge=0.0, le=100.0, description="Job progress percentage")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional job metadata")
    
    @validator('progress_percentage')
    def validate_progress(cls, v):
        if not 0.0 <= v <= 100.0:
            raise ValueError('Progress percentage must be between 0.0 and 100.0')
        return v
    
    @validator('processed_leads')
    def validate_processed_leads(cls, v, values):
        total = values.get('total_leads', 0)
        if v > total:
            raise ValueError('Processed leads cannot exceed total leads')
        return v


class Task(BaseModel):
    """Individual task within a job."""
    id: str = Field(..., description="Unique task identifier")
    job_id: str = Field(..., description="Parent job identifier")
    lead_id: Optional[str] = Field(None, description="Associated lead identifier")
    task_type: TaskType = Field(..., description="Type of task to perform")
    status: TaskStatus = Field(TaskStatus.PENDING, description="Current task status")
    priority: int = Field(0, ge=0, le=10, description="Task priority (0-10)")
    attempts: int = Field(0, ge=0, description="Number of attempts made")
    max_attempts: int = Field(3, ge=1, le=10, description="Maximum number of attempts allowed")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="When task was created")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="When task was last updated")
    started_at: Optional[datetime] = Field(None, description="When task execution started")
    completed_at: Optional[datetime] = Field(None, description="When task completed")
    scheduled_at: Optional[datetime] = Field(None, description="When task is scheduled to run")
    result: Optional[Dict[str, Any]] = Field(None, description="Task execution result")
    error_message: Optional[str] = Field(None, description="Error message if task failed")
    retry_after: Optional[datetime] = Field(None, description="When to retry failed task")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional task metadata")
    
    @validator('attempts')
    def validate_attempts(cls, v, values):
        max_attempts = values.get('max_attempts', 3)
        if v > max_attempts:
            raise ValueError('Attempts cannot exceed max_attempts')
        return v


class JobCreateRequest(BaseModel):
    """Request to create a new batch job."""
    name: str = Field(..., min_length=1, max_length=255, description="Job name")
    leads: List[LeadIn] = Field(..., min_items=1, max_items=10000, description="Leads to process")
    priority: Optional[JobPriority] = Field(JobPriority.NORMAL, description="Job priority")
    enrichment_options: Optional[Dict[str, Any]] = Field(None, description="Enrichment configuration")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional job metadata")


class JobUpdateRequest(BaseModel):
    """Request to update an existing job."""
    name: Optional[str] = Field(None, min_length=1, max_length=255, description="New job name")
    priority: Optional[JobPriority] = Field(None, description="New priority level")
    status: Optional[JobStatus] = Field(None, description="New status")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Updated metadata")


class JobStatusResponse(BaseModel):
    """Response containing job status information."""
    job: Job = Field(..., description="Job information")
    tasks_summary: Dict[TaskStatus, int] = Field(..., description="Count of tasks by status")
    recent_tasks: List[Task] = Field(default_factory=list, description="Recent tasks")
    estimated_time_remaining: Optional[int] = Field(None, description="Estimated seconds remaining")


class TaskCreateRequest(BaseModel):
    """Request to create a new task."""
    job_id: str = Field(..., description="Parent job identifier")
    lead_id: Optional[str] = Field(None, description="Associated lead identifier")
    task_type: TaskType = Field(..., description="Type of task to perform")
    priority: Optional[int] = Field(0, ge=0, le=10, description="Task priority")
    scheduled_at: Optional[datetime] = Field(None, description="When to schedule task")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional task metadata")


class TaskUpdateRequest(BaseModel):
    """Request to update an existing task."""
    status: Optional[TaskStatus] = Field(None, description="New task status")
    priority: Optional[int] = Field(None, ge=0, le=10, description="New priority level")
    result: Optional[Dict[str, Any]] = Field(None, description="Task execution result")
    error_message: Optional[str] = Field(None, description="Error message if failed")
    retry_after: Optional[datetime] = Field(None, description="When to retry failed task")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Updated metadata")
