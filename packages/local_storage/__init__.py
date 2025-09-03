"""
Local storage package for CrokBot.
Provides file-based storage for leads, contacts, and evidence without requiring a database.
"""

from .local_storage_manager import LocalStorageManager, create_local_storage_manager
from .file_formats import StorageFormat, JSONStorage, CSVStorage, ParquetStorage

__all__ = [
    "LocalStorageManager",
    "create_local_storage_manager",
    "StorageFormat", 
    "JSONStorage",
    "CSVStorage",
    "ParquetStorage"
]
