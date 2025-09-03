"""
Configuration for local storage package.
"""

import os
from pathlib import Path
from typing import Optional
from dataclasses import dataclass
from enum import Enum


class StorageFormat(str, Enum):
    """Supported storage formats."""
    JSON = "json"
    CSV = "csv"
    PARQUET = "parquet"


@dataclass
class LocalStorageConfig:
    """Configuration for local storage."""
    
    # Base directory for storage
    base_directory: str = "local_storage"
    
    # Default storage format
    default_format: StorageFormat = StorageFormat.JSON
    
    # Backup settings
    backup_enabled: bool = True
    max_backups: int = 5
    
    # File settings
    max_file_size_mb: int = 100
    enable_compression: bool = False
    
    # CSV specific settings
    csv_encoding: str = "utf-8"
    csv_delimiter: str = ","
    
    # Performance settings
    batch_size: int = 1000
    enable_indexing: bool = False
    
    @classmethod
    def from_environment(cls) -> 'LocalStorageConfig':
        """Create configuration from environment variables."""
        return cls(
            base_directory=os.getenv("LOCAL_STORAGE_DIR", "local_storage"),
            default_format=StorageFormat(os.getenv("LOCAL_STORAGE_FORMAT", "json")),
            backup_enabled=os.getenv("LOCAL_STORAGE_BACKUP", "true").lower() == "true",
            max_backups=int(os.getenv("LOCAL_STORAGE_MAX_BACKUPS", "5")),
            max_file_size_mb=int(os.getenv("LOCAL_STORAGE_MAX_FILE_SIZE_MB", "100")),
            enable_compression=os.getenv("LOCAL_STORAGE_COMPRESSION", "false").lower() == "true",
            csv_encoding=os.getenv("LOCAL_STORAGE_CSV_ENCODING", "utf-8"),
            csv_delimiter=os.getenv("LOCAL_STORAGE_CSV_DELIMITER", ","),
            batch_size=int(os.getenv("LOCAL_STORAGE_BATCH_SIZE", "1000")),
            enable_indexing=os.getenv("LOCAL_STORAGE_INDEXING", "false").lower() == "true"
        )
    
    def get_storage_path(self, filename: str) -> Path:
        """Get full path for a storage file."""
        return Path(self.base_directory) / filename
    
    def get_backup_path(self, timestamp: str) -> Path:
        """Get backup directory path for a timestamp."""
        return Path(self.base_directory) / "backups" / timestamp
    
    def get_export_path(self, filename: str) -> Path:
        """Get export directory path for a file."""
        return Path(self.base_directory) / "exports" / filename
    
    def get_temp_path(self, filename: str) -> Path:
        """Get temporary directory path for a file."""
        return Path(self.base_directory) / "temp" / filename
    
    def validate(self) -> list:
        """Validate configuration and return list of warnings."""
        warnings = []
        
        # Check base directory
        if not self.base_directory:
            warnings.append("Base directory is empty")
        
        # Check file size limit
        if self.max_file_size_mb <= 0:
            warnings.append("Max file size must be positive")
        
        # Check backup count
        if self.max_backups < 0:
            warnings.append("Max backups cannot be negative")
        
        # Check batch size
        if self.batch_size <= 0:
            warnings.append("Batch size must be positive")
        
        return warnings


# Default configuration
DEFAULT_CONFIG = LocalStorageConfig()

# Environment-based configuration
ENV_CONFIG = LocalStorageConfig.from_environment()
