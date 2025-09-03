"""
File format storage implementations for local lead storage.
"""

import json
import csv
import pandas as pd
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
from datetime import datetime
import structlog
from enum import Enum

logger = structlog.get_logger()


class StorageFormat(str, Enum):
    """Supported storage formats."""
    JSON = "json"
    CSV = "csv"
    PARQUET = "parquet"


class BaseStorage(ABC):
    """Base class for storage implementations."""
    
    def __init__(self, base_directory: str = "local_storage"):
        self.base_directory = Path(base_directory)
        self.base_directory.mkdir(parents=True, exist_ok=True)
    
    @abstractmethod
    def save_leads(self, leads: List[Dict[str, Any]], file_path: str) -> bool:
        """Save leads to file."""
        pass
    
    @abstractmethod
    def load_leads(self, file_path: str) -> List[Dict[str, Any]]:
        """Load leads from file."""
        pass
    
    @abstractmethod
    def append_leads(self, leads: List[Dict[str, Any]], file_path: str) -> bool:
        """Append leads to existing file."""
        pass
    
    def _ensure_directory(self, file_path: str):
        """Ensure the directory for the file exists."""
        Path(file_path).parent.mkdir(parents=True, exist_ok=True)


class JSONStorage(BaseStorage):
    """JSON-based storage for leads."""
    
    def save_leads(self, leads: List[Dict[str, Any]], file_path: str) -> bool:
        """Save leads to JSON file."""
        try:
            self._ensure_directory(file_path)
            
            # Prepare data with metadata
            data = {
                "metadata": {
                    "created_at": datetime.utcnow().isoformat(),
                    "total_leads": len(leads),
                    "format_version": "1.0"
                },
                "leads": leads
            }
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, default=str, ensure_ascii=False)
            
            logger.info(f"Saved {len(leads)} leads to JSON file: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save leads to JSON: {e}")
            return False
    
    def load_leads(self, file_path: str) -> List[Dict[str, Any]]:
        """Load leads from JSON file."""
        try:
            if not Path(file_path).exists():
                logger.warning(f"JSON file not found: {file_path}")
                return []
            
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            leads = data.get("leads", [])
            logger.info(f"Loaded {len(leads)} leads from JSON file: {file_path}")
            return leads
            
        except Exception as e:
            logger.error(f"Failed to load leads from JSON: {e}")
            return []
    
    def append_leads(self, leads: List[Dict[str, Any]], file_path: str) -> bool:
        """Append leads to existing JSON file."""
        try:
            existing_leads = self.load_leads(file_path)
            all_leads = existing_leads + leads
            
            return self.save_leads(all_leads, file_path)
            
        except Exception as e:
            logger.error(f"Failed to append leads to JSON: {e}")
            return False


class CSVStorage(BaseStorage):
    """CSV-based storage for leads."""
    
    def __init__(self, base_directory: str = "local_storage", encoding: str = "utf-8"):
        super().__init__(base_directory)
        self.encoding = encoding
    
    def save_leads(self, leads: List[Dict[str, Any]], file_path: str) -> bool:
        """Save leads to CSV file."""
        try:
            self._ensure_directory(file_path)
            
            if not leads:
                # Create empty CSV with headers
                with open(file_path, 'w', newline='', encoding=self.encoding) as f:
                    writer = csv.writer(f)
                    writer.writerow([])
                return True
            
            # Get all unique keys from leads
            all_keys = set()
            for lead in leads:
                all_keys.update(lead.keys())
            
            # Sort keys for consistent column order
            fieldnames = sorted(all_keys)
            
            with open(file_path, 'w', newline='', encoding=self.encoding) as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                
                for lead in leads:
                    # Convert all values to strings and handle None values
                    row = {}
                    for key in fieldnames:
                        value = lead.get(key)
                        if value is None:
                            row[key] = ""
                        elif isinstance(value, (dict, list)):
                            row[key] = json.dumps(value)
                        elif isinstance(value, datetime):
                            row[key] = value.isoformat()
                        else:
                            row[key] = str(value)
                    writer.writerow(row)
            
            logger.info(f"Saved {len(leads)} leads to CSV file: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save leads to CSV: {e}")
            return False
    
    def load_leads(self, file_path: str) -> List[Dict[str, Any]]:
        """Load leads from CSV file."""
        try:
            if not Path(file_path).exists():
                logger.warning(f"CSV file not found: {file_path}")
                return []
            
            leads = []
            with open(file_path, 'r', encoding=self.encoding) as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # Convert empty strings back to None
                    processed_row = {}
                    for key, value in row.items():
                        if value == "":
                            processed_row[key] = None
                        else:
                            # Try to parse JSON values
                            try:
                                if value.startswith('{') or value.startswith('['):
                                    processed_row[key] = json.loads(value)
                                else:
                                    processed_row[key] = value
                            except (json.JSONDecodeError, ValueError):
                                processed_row[key] = value
                    
                    leads.append(processed_row)
            
            logger.info(f"Loaded {len(leads)} leads from CSV file: {file_path}")
            return leads
            
        except Exception as e:
            logger.error(f"Failed to load leads from CSV: {e}")
            return []
    
    def append_leads(self, leads: List[Dict[str, Any]], file_path: str) -> bool:
        """Append leads to existing CSV file."""
        try:
            if not Path(file_path).exists():
                return self.save_leads(leads, file_path)
            
            # Load existing headers
            with open(file_path, 'r', encoding=self.encoding) as f:
                reader = csv.reader(f)
                headers = next(reader)
            
            # Append new leads
            with open(file_path, 'a', newline='', encoding=self.encoding) as f:
                writer = csv.DictWriter(f, fieldnames=headers)
                
                for lead in leads:
                    row = {}
                    for header in headers:
                        value = lead.get(header)
                        if value is None:
                            row[header] = ""
                        elif isinstance(value, (dict, list)):
                            row[header] = json.dumps(value)
                        elif isinstance(value, datetime):
                            row[header] = value.isoformat()
                        else:
                            row[header] = str(value)
                    writer.writerow(row)
            
            logger.info(f"Appended {len(leads)} leads to CSV file: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to append leads to CSV: {e}")
            return False


class ParquetStorage(BaseStorage):
    """Parquet-based storage for leads."""
    
    def save_leads(self, leads: List[Dict[str, Any]], file_path: str) -> bool:
        """Save leads to Parquet file."""
        try:
            self._ensure_directory(file_path)
            
            if not leads:
                # Create empty DataFrame with expected schema
                df = pd.DataFrame(columns=[
                    'first_name', 'last_name', 'email', 'zip_code', 
                    'company', 'job_title', 'enrichment_status'
                ])
            else:
                df = pd.DataFrame(leads)
            
            df.to_parquet(file_path, index=False)
            logger.info(f"Saved {len(leads)} leads to Parquet file: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save leads to Parquet: {e}")
            return False
    
    def load_leads(self, file_path: str) -> List[Dict[str, Any]]:
        """Load leads from Parquet file."""
        try:
            if not Path(file_path).exists():
                logger.warning(f"Parquet file not found: {file_path}")
                return []
            
            df = pd.read_parquet(file_path)
            leads = df.to_dict('records')
            
            logger.info(f"Loaded {len(leads)} leads from Parquet file: {file_path}")
            return leads
            
        except Exception as e:
            logger.error(f"Failed to load leads from Parquet: {e}")
            return []
    
    def append_leads(self, leads: List[Dict[str, Any]], file_path: str) -> bool:
        """Append leads to existing Parquet file."""
        try:
            if not Path(file_path).exists():
                return self.save_leads(leads, file_path)
            
            # Load existing data
            existing_df = pd.read_parquet(file_path)
            new_df = pd.DataFrame(leads)
            
            # Combine and save
            combined_df = pd.concat([existing_df, new_df], ignore_index=True)
            combined_df.to_parquet(file_path, index=False)
            
            logger.info(f"Appended {len(leads)} leads to Parquet file: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to append leads to Parquet: {e}")
            return False


def get_storage_class(format_type: StorageFormat) -> type:
    """Get storage class by format type."""
    storage_classes = {
        StorageFormat.JSON: JSONStorage,
        StorageFormat.CSV: CSVStorage,
        StorageFormat.PARQUET: ParquetStorage
    }
    return storage_classes.get(format_type, JSONStorage)
