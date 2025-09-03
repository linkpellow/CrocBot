"""
Freshness scheduler for refreshing stale leads in CrokBot.
"""

import asyncio
import structlog
from typing import Dict, Any, List, Optional, Tuple, Union
from dataclasses import dataclass
from datetime import datetime, timedelta
import json
from pathlib import Path
import sqlite3
import hashlib

logger = structlog.get_logger()


@dataclass
class FreshnessRule:
    """Defines freshness rules for different lead types."""
    lead_type: str  # email, phone, company, etc.
    max_age_days: int
    refresh_priority: int  # 1=highest, 5=lowest
    enabled: bool = True
    batch_size: int = 100
    max_concurrent: int = 10
    created_at: Optional[datetime] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()


@dataclass
class RefreshJob:
    """Represents a lead refresh job."""
    job_id: str
    lead_ids: List[str]
    lead_type: str
    priority: int
    status: str  # pending, processing, completed, failed
    created_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    total_leads: int = 0
    processed_leads: int = 0
    successful_refreshes: int = 0
    failed_refreshes: int = 0
    error_message: Optional[str] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()
        if self.total_leads == 0:
            self.total_leads = len(self.lead_ids)


@dataclass
class StaleLead:
    """Represents a lead that needs refreshing."""
    lead_id: str
    lead_type: str
    last_refreshed: Optional[datetime]
    age_days: int
    refresh_priority: int
    source: str
    confidence_score: float
    created_at: Optional[datetime] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()


class FreshnessScheduler:
    """Main freshness scheduler for refreshing stale leads."""
    
    def __init__(
        self,
        db_path: str = "freshness_scheduler.db",
        default_rules: Optional[List[FreshnessRule]] = None,
        max_jobs: int = 1000,
        cleanup_interval_hours: int = 24
    ):
        self.db_path = Path(db_path)
        self.max_jobs = max_jobs
        self.cleanup_interval_hours = cleanup_interval_hours
        
        # Default freshness rules
        self.default_rules = default_rules or [
            FreshnessRule("email", max_age_days=7, refresh_priority=1, batch_size=100),
            FreshnessRule("phone", max_age_days=14, refresh_priority=2, batch_size=100),
            FreshnessRule("company", max_age_days=30, refresh_priority=3, batch_size=50),
            FreshnessRule("social", max_age_days=21, refresh_priority=2, batch_size=75),
            FreshnessRule("website", max_age_days=45, refresh_priority=4, batch_size=50)
        ]
        
        # Active rules
        self.freshness_rules: Dict[str, FreshnessRule] = {
            rule.lead_type: rule for rule in self.default_rules
        }
        
        # Job tracking
        self.active_jobs: Dict[str, RefreshJob] = {}
        self.completed_jobs: Dict[str, RefreshJob] = {}
        
        # Statistics
        self.scheduler_stats = {
            "total_jobs_created": 0,
            "total_jobs_completed": 0,
            "total_leads_refreshed": 0,
            "total_refresh_time": 0.0,
            "last_cleanup": None
        }
        
        # Initialize database
        self._init_database()
        
        # Scheduler state
        self.is_running = False
        self.scheduler_task = None
        
        logger.info("Freshness scheduler initialized")
    
    def _init_database(self):
        """Initialize the scheduler database."""
        try:
            # Create database directory if it doesn't exist
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Connect to database
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            # Create tables
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS freshness_rules (
                    lead_type TEXT PRIMARY KEY,
                    max_age_days INTEGER,
                    refresh_priority INTEGER,
                    enabled BOOLEAN,
                    batch_size INTEGER,
                    max_concurrent INTEGER,
                    created_at TEXT
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS refresh_jobs (
                    job_id TEXT PRIMARY KEY,
                    lead_ids TEXT,
                    lead_type TEXT,
                    priority INTEGER,
                    status TEXT,
                    created_at TEXT,
                    started_at TEXT,
                    completed_at TEXT,
                    total_leads INTEGER,
                    processed_leads INTEGER,
                    successful_refreshes INTEGER,
                    failed_refreshes INTEGER,
                    error_message TEXT
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS stale_leads (
                    lead_id TEXT PRIMARY KEY,
                    lead_type TEXT,
                    last_refreshed TEXT,
                    age_days INTEGER,
                    refresh_priority INTEGER,
                    source TEXT,
                    confidence_score REAL,
                    created_at TEXT
                )
            """)
            
            # Insert default rules
            for rule in self.default_rules:
                cursor.execute("""
                    INSERT OR REPLACE INTO freshness_rules 
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    rule.lead_type,
                    rule.max_age_days,
                    rule.refresh_priority,
                    rule.enabled,
                    rule.batch_size,
                    rule.max_concurrent,
                    rule.created_at.isoformat()
                ))
            
            conn.commit()
            conn.close()
            
            logger.info("Scheduler database initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize scheduler database: {e}")
            raise
    
    async def start_scheduler(self):
        """Start the freshness scheduler."""
        if self.is_running:
            logger.warning("Scheduler is already running")
            return
        
        try:
            self.is_running = True
            self.scheduler_task = asyncio.create_task(self._scheduler_loop())
            logger.info("Freshness scheduler started")
            
        except Exception as e:
            self.is_running = False
            logger.error(f"Failed to start scheduler: {e}")
            raise
    
    async def stop_scheduler(self):
        """Stop the freshness scheduler."""
        if not self.is_running:
            logger.warning("Scheduler is not running")
            return
        
        try:
            self.is_running = False
            if self.scheduler_task:
                self.scheduler_task.cancel()
                try:
                    await self.scheduler_task
                except asyncio.CancelledError:
                    pass
            
            logger.info("Freshness scheduler stopped")
            
        except Exception as e:
            logger.error(f"Failed to stop scheduler: {e}")
            raise
    
    async def _scheduler_loop(self):
        """Main scheduler loop."""
        while self.is_running:
            try:
                # Check for cleanup
                await self._check_cleanup()
                
                # Find stale leads
                stale_leads = await self._find_stale_leads()
                
                if stale_leads:
                    # Create refresh jobs
                    await self._create_refresh_jobs(stale_leads)
                    
                    # Process pending jobs
                    await self._process_pending_jobs()
                
                # Wait before next iteration
                await asyncio.sleep(3600)  # Check every hour
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Scheduler loop error: {e}")
                await asyncio.sleep(300)  # Wait 5 minutes on error
    
    async def _check_cleanup(self):
        """Check if cleanup is needed."""
        now = datetime.utcnow()
        last_cleanup = self.scheduler_stats.get("last_cleanup")
        
        if not last_cleanup or (now - last_cleanup).total_seconds() > self.cleanup_interval_hours * 3600:
            await self._cleanup_old_jobs()
            self.scheduler_stats["last_cleanup"] = now
    
    async def _find_stale_leads(self) -> List[StaleLead]:
        """Find leads that need refreshing based on freshness rules."""
        stale_leads = []
        
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            for lead_type, rule in self.freshness_rules.items():
                if not rule.enabled:
                    continue
                
                # Calculate cutoff date
                cutoff_date = datetime.utcnow() - timedelta(days=rule.max_age_days)
                
                # Find stale leads of this type
                cursor.execute("""
                    SELECT lead_id, lead_type, last_refreshed, source, confidence_score
                    FROM stale_leads 
                    WHERE lead_type = ? AND (last_refreshed IS NULL OR last_refreshed < ?)
                    ORDER BY refresh_priority ASC, last_refreshed ASC
                    LIMIT ?
                """, (lead_type, cutoff_date.isoformat(), rule.batch_size))
                
                for row in cursor.fetchall():
                    lead_id, lead_type, last_refreshed_str, source, confidence_score = row
                    
                    # Calculate age
                    if last_refreshed_str:
                        last_refreshed = datetime.fromisoformat(last_refreshed_str)
                        age_days = (datetime.utcnow() - last_refreshed).days
                    else:
                        age_days = rule.max_age_days + 1
                    
                    stale_lead = StaleLead(
                        lead_id=lead_id,
                        lead_type=lead_type,
                        last_refreshed=datetime.fromisoformat(last_refreshed_str) if last_refreshed_str else None,
                        age_days=age_days,
                        refresh_priority=rule.refresh_priority,
                        source=source,
                        confidence_score=confidence_score
                    )
                    
                    stale_leads.append(stale_lead)
            
            conn.close()
            
        except Exception as e:
            logger.error(f"Failed to find stale leads: {e}")
        
        return stale_leads
    
    async def _create_refresh_jobs(self, stale_leads: List[StaleLead]):
        """Create refresh jobs for stale leads."""
        # Group leads by type and priority
        leads_by_type = {}
        for lead in stale_leads:
            if lead.lead_type not in leads_by_type:
                leads_by_type[lead.lead_type] = []
            leads_by_type[lead.lead_type].append(lead)
        
        # Create jobs for each type
        for lead_type, leads in leads_by_type.items():
            if lead_type not in self.freshness_rules:
                continue
            
            rule = self.freshness_rules[lead_type]
            
            # Split leads into batches
            for i in range(0, len(leads), rule.batch_size):
                batch = leads[i:i + rule.batch_size]
                
                # Create job
                job_id = f"refresh_{lead_type}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{i//rule.batch_size}"
                
                refresh_job = RefreshJob(
                    job_id=job_id,
                    lead_ids=[lead.lead_id for lead in batch],
                    lead_type=lead_type,
                    priority=rule.refresh_priority
                )
                
                # Store job
                self.active_jobs[job_id] = refresh_job
                self.scheduler_stats["total_jobs_created"] += 1
                
                logger.info(
                    f"Created refresh job {job_id}",
                    lead_type=lead_type,
                    lead_count=len(batch),
                    priority=rule.refresh_priority
                )
    
    async def _process_pending_jobs(self):
        """Process pending refresh jobs."""
        # Get pending jobs sorted by priority
        pending_jobs = [
            job for job in self.active_jobs.values()
            if job.status == "pending"
        ]
        pending_jobs.sort(key=lambda x: x.priority)
        
        # Process jobs based on concurrency limits
        for job in pending_jobs:
            rule = self.freshness_rules.get(job.lead_type)
            if not rule:
                continue
            
            # Check concurrency limit
            active_jobs_of_type = sum(
                1 for j in self.active_jobs.values()
                if j.lead_type == job.lead_type and j.status == "processing"
            )
            
            if active_jobs_of_type < rule.max_concurrent:
                # Start processing this job
                asyncio.create_task(self._process_refresh_job(job))
    
    async def _process_refresh_job(self, job: RefreshJob):
        """Process a single refresh job."""
        try:
            job.status = "processing"
            job.started_at = datetime.utcnow()
            
            logger.info(f"Processing refresh job {job.job_id}")
            
            # Simulate lead refresh processing
            # In production, this would call actual refresh services
            await self._refresh_leads(job)
            
            job.status = "completed"
            job.completed_at = datetime.utcnow()
            
            # Move to completed jobs
            self.completed_jobs[job.job_id] = job
            del self.active_jobs[job.job_id]
            
            self.scheduler_stats["total_jobs_completed"] += 1
            self.scheduler_stats["total_leads_refreshed"] += job.successful_refreshes
            
            logger.info(
                f"Completed refresh job {job.job_id}",
                successful=job.successful_refreshes,
                failed=job.failed_refreshes
            )
            
        except Exception as e:
            job.status = "failed"
            job.error_message = str(e)
            job.completed_at = datetime.utcnow()
            
            logger.error(f"Failed to process refresh job {job.job_id}: {e}")
    
    async def _refresh_leads(self, job: RefreshJob):
        """Refresh leads in a job."""
        # Simulate refresh processing
        for i, lead_id in enumerate(job.lead_ids):
            try:
                # Simulate processing time
                await asyncio.sleep(0.1)
                
                # Simulate success/failure based on confidence score
                # In production, this would be actual refresh logic
                success = True  # Placeholder
                
                if success:
                    job.successful_refreshes += 1
                else:
                    job.failed_refreshes += 1
                
                job.processed_leads += 1
                
            except Exception as e:
                job.failed_refreshes += 1
                job.processed_leads += 1
                logger.warning(f"Failed to refresh lead {lead_id}: {e}")
    
    async def _cleanup_old_jobs(self):
        """Clean up old completed and failed jobs."""
        try:
            # Keep only recent jobs
            cutoff_date = datetime.utcnow() - timedelta(days=7)
            
            jobs_to_remove = []
            for job_id, job in self.completed_jobs.items():
                if job.completed_at and job.completed_at < cutoff_date:
                    jobs_to_remove.append(job_id)
            
            for job_id in jobs_to_remove:
                del self.completed_jobs[job_id]
            
            if jobs_to_remove:
                logger.info(f"Cleaned up {len(jobs_to_remove)} old jobs")
                
        except Exception as e:
            logger.error(f"Failed to cleanup old jobs: {e}")
    
    async def add_stale_lead(
        self,
        lead_id: str,
        lead_type: str,
        source: str,
        confidence_score: float,
        last_refreshed: Optional[datetime] = None
    ):
        """Add a lead to the stale leads tracking."""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            # Calculate age
            if last_refreshed:
                age_days = (datetime.utcnow() - last_refreshed).days
            else:
                age_days = 999  # Very old
            
            # Get priority from rule
            rule = self.freshness_rules.get(lead_type)
            priority = rule.refresh_priority if rule else 5
            
            cursor.execute("""
                INSERT OR REPLACE INTO stale_leads 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                lead_id,
                lead_type,
                last_refreshed.isoformat() if last_refreshed else None,
                age_days,
                priority,
                source,
                confidence_score,
                datetime.utcnow().isoformat()
            ))
            
            conn.commit()
            conn.close()
            
            logger.debug(f"Added stale lead {lead_id} ({lead_type})")
            
        except Exception as e:
            logger.error(f"Failed to add stale lead {lead_id}: {e}")
    
    async def trigger_manual_refresh(
        self,
        lead_type: str,
        max_age_days: Optional[int] = None,
        batch_size: Optional[int] = None
    ) -> str:
        """Manually trigger a refresh for a specific lead type."""
        try:
            # Create a manual refresh job
            job_id = f"manual_refresh_{lead_type}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
            
            # Find stale leads
            stale_leads = await self._find_stale_leads()
            type_leads = [lead for lead in stale_leads if lead.lead_type == lead_type]
            
            if not type_leads:
                return f"No stale leads found for type {lead_type}"
            
            # Apply custom parameters
            if max_age_days:
                cutoff_date = datetime.utcnow() - timedelta(days=max_age_days)
                type_leads = [lead for lead in type_leads if not lead.last_refreshed or lead.last_refreshed < cutoff_date]
            
            if batch_size:
                type_leads = type_leads[:batch_size]
            
            # Create job
            refresh_job = RefreshJob(
                job_id=job_id,
                lead_ids=[lead.lead_id for lead in type_leads],
                lead_type=lead_type,
                priority=1  # High priority for manual triggers
            )
            
            # Store and process immediately
            self.active_jobs[job_id] = refresh_job
            self.scheduler_stats["total_jobs_created"] += 1
            
            # Process immediately
            asyncio.create_task(self._process_refresh_job(refresh_job))
            
            logger.info(f"Manual refresh triggered for {lead_type}: {len(type_leads)} leads")
            return f"Manual refresh job {job_id} created for {len(type_leads)} leads"
            
        except Exception as e:
            logger.error(f"Failed to trigger manual refresh for {lead_type}: {e}")
            return f"Failed to trigger refresh: {str(e)}"
    
    def get_scheduler_status(self) -> Dict[str, Any]:
        """Get current scheduler status."""
        return {
            "is_running": self.is_running,
            "active_jobs": len(self.active_jobs),
            "completed_jobs": len(self.completed_jobs),
            "total_jobs_created": self.scheduler_stats["total_jobs_created"],
            "total_jobs_completed": self.scheduler_stats["total_jobs_completed"],
            "total_leads_refreshed": self.scheduler_stats["total_leads_refreshed"],
            "freshness_rules": {
                lead_type: {
                    "max_age_days": rule.max_age_days,
                    "refresh_priority": rule.refresh_priority,
                    "enabled": rule.enabled,
                    "batch_size": rule.batch_size,
                    "max_concurrent": rule.max_concurrent
                }
                for lead_type, rule in self.freshness_rules.items()
            }
        }
    
    def get_job_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get status of a specific job."""
        job = self.active_jobs.get(job_id) or self.completed_jobs.get(job_id)
        if not job:
            return None
        
        return {
            "job_id": job.job_id,
            "lead_type": job.lead_type,
            "priority": job.priority,
            "status": job.status,
            "total_leads": job.total_leads,
            "processed_leads": job.processed_leads,
            "successful_refreshes": job.successful_refreshes,
            "failed_refreshes": job.failed_refreshes,
            "created_at": job.created_at.isoformat() if job.created_at else None,
            "started_at": job.started_at.isoformat() if job.started_at else None,
            "completed_at": job.completed_at.isoformat() if job.completed_at else None,
            "error_message": job.error_message
        }


# Factory function for easy creation
async def create_freshness_scheduler(
    db_path: str = "freshness_scheduler.db",
    default_rules: Optional[List[FreshnessRule]] = None,
    max_jobs: int = 1000,
    cleanup_interval_hours: int = 24
) -> FreshnessScheduler:
    """Create a freshness scheduler instance."""
    return FreshnessScheduler(
        db_path=db_path,
        default_rules=default_rules,
        max_jobs=max_jobs,
        cleanup_interval_hours=cleanup_interval_hours
    )
