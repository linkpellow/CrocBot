"""
Export manager for generating email/phone CSVs per job for CrokBot.
"""

import asyncio
import csv
import json
import pandas as pd
from typing import Dict, Any, List, Optional, Tuple, Union
from dataclasses import dataclass
from datetime import datetime
import structlog
from pathlib import Path
import hashlib
import os

logger = structlog.get_logger()


@dataclass
class ExportJob:
    """Represents an export job configuration."""
    job_id: str
    export_type: str  # email_only, phone_only, email_phone
    filters: Dict[str, Any]  # filtering criteria
    format_options: Dict[str, Any]  # CSV format options
    created_at: Optional[datetime] = None
    status: str = "pending"  # pending, processing, completed, failed
    file_path: Optional[str] = None
    row_count: Optional[int] = None
    file_size: Optional[int] = None
    error_message: Optional[str] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()


@dataclass
class ExportResult:
    """Result of an export operation."""
    job_id: str
    export_type: str
    success: bool
    file_path: Optional[str] = None
    row_count: Optional[int] = None
    file_size: Optional[int] = None
    processing_time: Optional[float] = None
    error_message: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    created_at: Optional[datetime] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()


@dataclass
class CSVFormat:
    """Configuration for CSV export format."""
    delimiter: str = ","
    quotechar: str = '"'
    quoting: int = csv.QUOTE_MINIMAL
    encoding: str = "utf-8"
    include_header: bool = True
    date_format: str = "%Y-%m-%d %H:%M:%S"
    null_value: str = ""
    boolean_true: str = "true"
    boolean_false: str = "false"


class ExportManager:
    """Main export manager for generating email/phone CSVs per job."""
    
    def __init__(
        self,
        export_directory: str = "exports",
        default_csv_format: Optional[CSVFormat] = None,
        max_file_size_mb: int = 100,
        enable_compression: bool = False
    ):
        self.export_directory = Path(export_directory)
        self.default_csv_format = default_csv_format or CSVFormat()
        self.max_file_size_mb = max_file_size_mb
        self.enable_compression = enable_compression
        
        # Ensure export directory exists
        self.export_directory.mkdir(parents=True, exist_ok=True)
        
        # Export job tracking
        self.export_jobs: Dict[str, ExportJob] = {}
        self.export_results: Dict[str, ExportResult] = {}
        
        # Statistics
        self.export_stats = {
            "total_exports": 0,
            "successful_exports": 0,
            "failed_exports": 0,
            "total_rows_exported": 0,
            "total_file_size_mb": 0.0
        }
    
    async def create_export_job(
        self,
        job_id: str,
        export_type: str,
        filters: Optional[Dict[str, Any]] = None,
        format_options: Optional[Dict[str, Any]] = None
    ) -> ExportJob:
        """Create a new export job."""
        try:
            # Validate export type
            if export_type not in ["email_only", "phone_only", "email_phone"]:
                raise ValueError(f"Invalid export type: {export_type}")
            
            # Create export job
            export_job = ExportJob(
                job_id=job_id,
                export_type=export_type,
                filters=filters or {},
                format_options=format_options or {}
            )
            
            # Store job
            self.export_jobs[job_id] = export_job
            
            logger.info(f"Created export job: {job_id} ({export_type})")
            return export_job
            
        except Exception as e:
            logger.error(f"Failed to create export job {job_id}: {e}")
            raise
    
    async def generate_csv_export(
        self,
        job_id: str,
        data: List[Dict[str, Any]],
        csv_format: Optional[CSVFormat] = None
    ) -> ExportResult:
        """Generate CSV export for a job."""
        start_time = datetime.utcnow()
        
        try:
            # Get export job
            if job_id not in self.export_jobs:
                raise ValueError(f"Export job {job_id} not found")
            
            export_job = self.export_jobs[job_id]
            export_job.status = "processing"
            
            # Use provided format or default
            format_config = csv_format or self.default_csv_format
            
            # Generate filename
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            filename = f"{export_job.export_type}_{job_id}_{timestamp}.csv"
            file_path = self.export_directory / filename
            
            # Process data based on export type
            processed_data = await self._process_data_for_export(
                data, export_job.export_type, export_job.filters
            )
            
            # Generate CSV
            row_count = await self._write_csv_file(
                processed_data, file_path, format_config
            )
            
            # Get file size
            file_size = file_path.stat().st_size if file_path.exists() else 0
            file_size_mb = file_size / (1024 * 1024)
            
            # Update job status
            export_job.status = "completed"
            export_job.file_path = str(file_path)
            export_job.row_count = row_count
            export_job.file_size = file_size
            
            # Calculate processing time
            processing_time = (datetime.utcnow() - start_time).total_seconds()
            
            # Create export result
            export_result = ExportResult(
                job_id=job_id,
                export_type=export_job.export_type,
                success=True,
                file_path=str(file_path),
                row_count=row_count,
                file_size=file_size,
                processing_time=processing_time,
                metadata={
                    "filters_applied": export_job.filters,
                    "format_options": export_job.format_options,
                    "data_source_count": len(data),
                    "processed_count": len(processed_data)
                }
            )
            
            # Store result
            self.export_results[job_id] = export_result
            
            # Update statistics
            self._update_export_stats(export_result)
            
            logger.info(
                f"CSV export completed for job {job_id}",
                export_type=export_job.export_type,
                row_count=row_count,
                file_size_mb=file_size_mb,
                processing_time=processing_time
            )
            
            return export_result
            
        except Exception as e:
            # Update job status
            if job_id in self.export_jobs:
                self.export_jobs[job_id].status = "failed"
                self.export_jobs[job_id].error_message = str(e)
            
            # Create error result
            export_result = ExportResult(
                job_id=job_id,
                export_type=export_job.export_type if 'export_job' in locals() else "unknown",
                success=False,
                error_message=str(e),
                processing_time=(datetime.utcnow() - start_time).total_seconds()
            )
            
            # Store result
            self.export_results[job_id] = export_result
            
            logger.error(f"CSV export failed for job {job_id}: {e}")
            return export_result
    
    async def _process_data_for_export(
        self,
        data: List[Dict[str, Any]],
        export_type: str,
        filters: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Process data for specific export type and apply filters."""
        processed_data = []
        
        for item in data:
            # Apply filters
            if not self._passes_filters(item, filters):
                continue
            
            # Process based on export type
            if export_type == "email_only":
                processed_item = self._process_email_only(item)
            elif export_type == "phone_only":
                processed_item = self._process_phone_only(item)
            elif export_type == "email_phone":
                processed_item = self._process_email_phone(item)
            else:
                processed_item = item
            
            if processed_item:
                processed_data.append(processed_item)
        
        return processed_data
    
    def _passes_filters(self, item: Dict[str, Any], filters: Dict[str, Any]) -> bool:
        """Check if item passes all filters."""
        for filter_key, filter_value in filters.items():
            if filter_key not in item:
                return False
            
            item_value = item[filter_key]
            
            # Handle different filter types
            if isinstance(filter_value, dict):
                # Range filter
                if "min" in filter_value and item_value < filter_value["min"]:
                    return False
                if "max" in filter_value and item_value > filter_value["max"]:
                    return False
                if "in" in filter_value and item_value not in filter_value["in"]:
                    return False
                if "not_in" in filter_value and item_value in filter_value["not_in"]:
                    return False
            else:
                # Exact match
                if item_value != filter_value:
                    return False
        
        return True
    
    def _process_email_only(self, item: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Process item for email-only export."""
        # Extract email-related fields
        email_fields = {}
        
        # Basic contact info
        if "email" in item and item["email"]:
            email_fields["email"] = item["email"]
        else:
            return None  # Skip items without email
        
        # Personal info
        if "first_name" in item:
            email_fields["first_name"] = item["first_name"]
        if "last_name" in item:
            email_fields["last_name"] = item["last_name"]
        
        # Company info
        if "company" in item:
            email_fields["company"] = item["company"]
        if "title" in item:
            email_fields["title"] = item["title"]
        
        # Email validation info
        if "email_validation" in item:
            email_validation = item["email_validation"]
            if isinstance(email_validation, dict):
                email_fields["mx_status"] = email_validation.get("mx_status", "")
                email_fields["smtp_status"] = email_validation.get("smtp_status", "")
                email_fields["is_disposable"] = email_validation.get("is_disposable", False)
                email_fields["confidence_score"] = email_validation.get("confidence_score", 0.0)
        
        # Source and metadata
        if "source" in item:
            email_fields["source"] = item["source"]
        if "created_at" in item:
            email_fields["created_at"] = item["created_at"]
        
        return email_fields
    
    def _process_phone_only(self, item: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Process item for phone-only export."""
        # Extract phone-related fields
        phone_fields = {}
        
        # Basic contact info
        if "phone" in item and item["phone"]:
            phone_fields["phone"] = item["phone"]
        else:
            return None  # Skip items without phone
        
        # Personal info
        if "first_name" in item:
            phone_fields["first_name"] = item["first_name"]
        if "last_name" in item:
            phone_fields["last_name"] = item["last_name"]
        
        # Company info
        if "company" in item:
            phone_fields["company"] = item["company"]
        if "title" in item:
            phone_fields["title"] = item["title"]
        
        # Phone validation info
        if "phone_validation" in item:
            phone_validation = item["phone_validation"]
            if isinstance(phone_validation, dict):
                phone_fields["e164"] = phone_validation.get("e164", "")
                phone_fields["line_type"] = phone_validation.get("line_type", "")
                phone_fields["carrier"] = phone_validation.get("carrier", "")
                phone_fields["dnc_flag"] = phone_validation.get("dnc_flag", False)
                phone_fields["confidence_score"] = phone_validation.get("confidence_score", 0.0)
        
        # Source and metadata
        if "source" in item:
            phone_fields["source"] = item["source"]
        if "created_at" in item:
            phone_fields["created_at"] = item["created_at"]
        
        return phone_fields
    
    def _process_email_phone(self, item: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Process item for email+phone export."""
        # Extract both email and phone fields
        combined_fields = {}
        
        # Personal info
        if "first_name" in item:
            combined_fields["first_name"] = item["first_name"]
        if "last_name" in item:
            combined_fields["last_name"] = item["last_name"]
        
        # Company info
        if "company" in item:
            combined_fields["company"] = item["company"]
        if "title" in item:
            combined_fields["title"] = item["title"]
        
        # Email fields
        if "email" in item and item["email"]:
            combined_fields["email"] = item["email"]
            
            # Email validation info
            if "email_validation" in item:
                email_validation = item["email_validation"]
                if isinstance(email_validation, dict):
                    combined_fields["email_mx_status"] = email_validation.get("mx_status", "")
                    combined_fields["email_smtp_status"] = email_validation.get("smtp_status", "")
                    combined_fields["email_is_disposable"] = email_validation.get("is_disposable", False)
                    combined_fields["email_confidence"] = email_validation.get("confidence_score", 0.0)
        
        # Phone fields
        if "phone" in item and item["phone"]:
            combined_fields["phone"] = item["phone"]
            
            # Phone validation info
            if "phone_validation" in item:
                phone_validation = item["phone_validation"]
                if isinstance(phone_validation, dict):
                    combined_fields["phone_e164"] = phone_validation.get("e164", "")
                    combined_fields["phone_line_type"] = phone_validation.get("line_type", "")
                    combined_fields["phone_carrier"] = phone_validation.get("carrier", "")
                    combined_fields["phone_dnc_flag"] = phone_validation.get("dnc_flag", False)
                    combined_fields["phone_confidence"] = phone_validation.get("confidence_score", 0.0)
        
        # Source and metadata
        if "source" in item:
            combined_fields["source"] = item["source"]
        if "created_at" in item:
            combined_fields["created_at"] = item["created_at"]
        
        # Only include items with at least email or phone
        if "email" not in combined_fields and "phone" not in combined_fields:
            return None
        
        return combined_fields
    
    async def _write_csv_file(
        self,
        data: List[Dict[str, Any]],
        file_path: Path,
        csv_format: CSVFormat
    ) -> int:
        """Write data to CSV file."""
        if not data:
            # Create empty CSV with headers
            with open(file_path, 'w', newline='', encoding=csv_format.encoding) as csvfile:
                writer = csv.writer(
                    csvfile,
                    delimiter=csv_format.delimiter,
                    quotechar=csv_format.quotechar,
                    quoting=csv_format.quoting
                )
                if csv_format.include_header:
                    # Get headers from first item or use default
                    headers = list(data[0].keys()) if data else []
                    writer.writerow(headers)
            return 0
        
        # Write data to CSV
        with open(file_path, 'w', newline='', encoding=csv_format.encoding) as csvfile:
            writer = csv.writer(
                csvfile,
                delimiter=csv_format.delimiter,
                quotechar=csv_format.quotechar,
                quoting=csv_format.quoting
            )
            
            # Write header
            if csv_format.include_header:
                headers = list(data[0].keys())
                writer.writerow(headers)
            
            # Write data rows
            for row in data:
                # Convert row values to strings
                row_values = []
                for value in row.values():
                    if value is None:
                        row_values.append(csv_format.null_value)
                    elif isinstance(value, bool):
                        row_values.append(csv_format.boolean_true if value else csv_format.boolean_false)
                    elif isinstance(value, datetime):
                        row_values.append(value.strftime(csv_format.date_format))
                    else:
                        row_values.append(str(value))
                
                writer.writerow(row_values)
        
        return len(data)
    
    async def generate_all_formats(
        self,
        job_id: str,
        data: List[Dict[str, Any]],
        csv_format: Optional[CSVFormat] = None
    ) -> Dict[str, ExportResult]:
        """Generate all three CSV formats for a job."""
        results = {}
        
        export_types = ["email_only", "phone_only", "email_phone"]
        
        for export_type in export_types:
            # Create export job for this type
            format_job_id = f"{job_id}_{export_type}"
            await self.create_export_job(format_job_id, export_type)
            
            # Generate CSV
            result = await self.generate_csv_export(format_job_id, data, csv_format)
            results[export_type] = result
        
        return results
    
    def _update_export_stats(self, export_result: ExportResult):
        """Update export statistics."""
        self.export_stats["total_exports"] += 1
        
        if export_result.success:
            self.export_stats["successful_exports"] += 1
            if export_result.row_count:
                self.export_stats["total_rows_exported"] += export_result.row_count
            if export_result.file_size:
                self.export_stats["total_file_size_mb"] += export_result.file_size / (1024 * 1024)
        else:
            self.export_stats["failed_exports"] += 1
    
    def get_export_job(self, job_id: str) -> Optional[ExportJob]:
        """Get export job by ID."""
        return self.export_jobs.get(job_id)
    
    def get_export_result(self, job_id: str) -> Optional[ExportResult]:
        """Get export result by ID."""
        return self.export_results.get(job_id)
    
    def list_export_jobs(self, status: Optional[str] = None) -> List[ExportJob]:
        """List export jobs, optionally filtered by status."""
        if status is None:
            return list(self.export_jobs.values())
        
        return [job for job in self.export_jobs.values() if job.status == status]
    
    def get_export_statistics(self) -> Dict[str, Any]:
        """Get export statistics."""
        return {
            **self.export_stats,
            "active_jobs": len([j for j in self.export_jobs.values() if j.status == "pending"]),
            "completed_jobs": len([j for j in self.export_jobs.values() if j.status == "completed"]),
            "failed_jobs": len([j for j in self.export_jobs.values() if j.status == "failed"]),
            "total_jobs": len(self.export_jobs)
        }
    
    def cleanup_old_exports(self, max_age_days: int = 30):
        """Clean up old export files."""
        cutoff_date = datetime.utcnow().timestamp() - (max_age_days * 24 * 3600)
        
        cleaned_files = 0
        cleaned_size = 0
        
        for file_path in self.export_directory.glob("*.csv"):
            try:
                if file_path.stat().st_mtime < cutoff_date:
                    file_size = file_path.stat().st_size
                    file_path.unlink()
                    cleaned_files += 1
                    cleaned_size += file_size
                    logger.info(f"Cleaned up old export file: {file_path}")
            except Exception as e:
                logger.warning(f"Failed to clean up file {file_path}: {e}")
        
        if cleaned_files > 0:
            logger.info(
                f"Cleanup completed",
                files_removed=cleaned_files,
                size_freed_mb=cleaned_size / (1024 * 1024)
            )
    
    def validate_export_file(self, file_path: str) -> Dict[str, Any]:
        """Validate an export file and return statistics."""
        try:
            file_path_obj = Path(file_path)
            if not file_path_obj.exists():
                return {"valid": False, "error": "File not found"}
            
            # Get file info
            file_size = file_path_obj.stat().st_size
            file_size_mb = file_size / (1024 * 1024)
            
            # Read CSV and validate
            with open(file_path_obj, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                rows = list(reader)
            
            if not rows:
                return {"valid": False, "error": "Empty file"}
            
            headers = rows[0]
            data_rows = rows[1:]
            
            # Validate structure
            validation_result = {
                "valid": True,
                "file_path": str(file_path),
                "file_size_mb": round(file_size_mb, 2),
                "row_count": len(data_rows),
                "header_count": len(headers),
                "headers": headers,
                "sample_data": data_rows[:3] if data_rows else [],
                "validation_errors": []
            }
            
            # Check file size limit
            if file_size_mb > self.max_file_size_mb:
                validation_result["valid"] = False
                validation_result["validation_errors"].append(
                    f"File size ({file_size_mb:.2f} MB) exceeds limit ({self.max_file_size_mb} MB)"
                )
            
            # Check for empty rows
            empty_rows = sum(1 for row in data_rows if not any(cell.strip() for cell in row))
            if empty_rows > 0:
                validation_result["validation_errors"].append(f"Found {empty_rows} empty rows")
            
            return validation_result
            
        except Exception as e:
            return {"valid": False, "error": str(e)}


# Factory function for easy creation
async def create_export_manager(
    export_directory: str = "exports",
    default_csv_format: Optional[CSVFormat] = None,
    max_file_size_mb: int = 100,
    enable_compression: bool = False
) -> ExportManager:
    """Create an export manager instance."""
    return ExportManager(
        export_directory=export_directory,
        default_csv_format=default_csv_format,
        max_file_size_mb=max_file_size_mb,
        enable_compression=enable_compression
    )
