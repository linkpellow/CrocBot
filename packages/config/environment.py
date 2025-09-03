"""
Environment configuration loader for CrokBot.
"""

import os
from typing import Optional, List, Dict, Any
from pathlib import Path
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class DatabaseConfig:
    """Database configuration."""
    host: str
    port: int
    user: str
    password: str
    database: str
    ssl_mode: str
    pool_size: int
    max_overflow: int
    
    @property
    def connection_string(self) -> str:
        """Get database connection string."""
        return f"postgresql://{self.user}:{self.password}@{self.host}:{self.port}/{self.database}"
    
    @property
    def async_connection_string(self) -> str:
        """Get async database connection string."""
        return f"postgresql+asyncpg://{self.user}:{self.password}@{self.host}:{self.port}/{self.database}"


@dataclass
class RedisConfig:
    """Redis configuration."""
    host: str
    port: int
    password: Optional[str]
    username: Optional[str]
    database: int
    tls_url: Optional[str]
    
    @property
    def connection_string(self) -> str:
        """Get Redis connection string."""
        if self.tls_url:
            return self.tls_url
        
        auth_part = ""
        if self.username and self.password:
            auth_part = f"{self.username}:{self.password}@"
        elif self.password:
            auth_part = f":{self.password}@"
        
        return f"redis://{auth_part}{self.host}:{self.port}/{self.database}"


@dataclass
class CeleryConfig:
    """Celery configuration."""
    broker_url: str
    result_backend: str
    timezone: str
    worker_concurrency: int
    default_queue: str
    batch_queue: str
    scraping_queue: str
    validation_queue: str
    export_queue: str


@dataclass
class FastAPIConfig:
    """FastAPI configuration."""
    host: str
    port: int
    reload: bool
    log_level: str
    api_version: str
    api_prefix: str
    api_title: str
    api_description: str


@dataclass
class OpenSearchConfig:
    """OpenSearch configuration."""
    host: str
    port: int
    username: str
    password: str
    use_ssl: bool
    verify_certs: bool
    java_opts: str


@dataclass
class ScrapingConfig:
    """Scraping configuration."""
    timeout_seconds: int
    max_retries: int
    delay_between_requests: float
    proxy_enabled: bool
    proxy_list: List[str]
    proxy_rotation_interval: int
    proxy_health_check_interval: int
    stealth_enabled: bool
    stealth_user_agent_rotation: bool
    stealth_viewport_spoofing: bool
    stealth_timezone_spoofing: bool


@dataclass
class ValidationConfig:
    """Validation configuration."""
    email_enable_mx_check: bool
    email_enable_smtp_check: bool
    email_enable_disposable_check: bool
    phone_enable_carrier_check: bool
    phone_enable_dnc_check: bool


@dataclass
class MLConfig:
    """Machine learning configuration."""
    model_cache_dir: str
    embedding_model: str
    confidence_threshold: float
    cuda_visible_devices: str
    omp_num_threads: int
    mkl_num_threads: int
    torch_home: str
    hf_home: str
    hf_datasets_cache: str
    transformers_cache: str
    hf_hub_token: Optional[str]


@dataclass
class ObservabilityConfig:
    """Observability configuration."""
    log_format: str
    log_level: str
    log_correlation_enabled: bool
    log_performance_enabled: bool
    log_audit_enabled: bool
    metrics_enabled: bool
    metrics_collection_interval: int
    metrics_prometheus_endpoint: str
    health_check_enabled: bool
    health_check_interval: int
    alerting_enabled: bool


@dataclass
class ComplianceConfig:
    """Compliance configuration."""
    gdpr_enabled: bool
    ccpa_enabled: bool
    dnc_enabled: bool
    data_retention_leads: int
    data_retention_evidences: int
    data_retention_exports: int
    data_retention_logs: int


@dataclass
class ExportConfig:
    """Export configuration."""
    directory: str
    max_file_size_mb: int
    enable_compression: bool


@dataclass
class SchedulerConfig:
    """Scheduler configuration."""
    db_path: str
    max_jobs: int
    cleanup_interval_hours: int
    freshness_email_max_age: int
    freshness_phone_max_age: int
    freshness_company_max_age: int
    freshness_social_max_age: int
    freshness_website_max_age: int


@dataclass
class CrokBotConfig:
    """Main CrokBot configuration."""
    environment: str
    debug: bool
    secret_key: str
    rate_limit_requests: int
    rate_limit_window: int
    
    # Sub-configurations
    database: DatabaseConfig
    redis: RedisConfig
    celery: CeleryConfig
    fastapi: FastAPIConfig
    opensearch: OpenSearchConfig
    scraping: ScrapingConfig
    validation: ValidationConfig
    ml: MLConfig
    observability: ObservabilityConfig
    compliance: ComplianceConfig
    export: ExportConfig
    scheduler: SchedulerConfig


class EnvironmentLoader:
    """Load configuration from environment variables."""
    
    @staticmethod
    def load_config() -> CrokBotConfig:
        """Load configuration from environment variables."""
        logger.info("Loading CrokBot configuration from environment variables")
        
        # Load sub-configurations
        database_config = EnvironmentLoader._load_database_config()
        redis_config = EnvironmentLoader._load_redis_config()
        celery_config = EnvironmentLoader._load_celery_config()
        fastapi_config = EnvironmentLoader._load_fastapi_config()
        opensearch_config = EnvironmentLoader._load_opensearch_config()
        scraping_config = EnvironmentLoader._load_scraping_config()
        validation_config = EnvironmentLoader._load_validation_config()
        ml_config = EnvironmentLoader._load_ml_config()
        observability_config = EnvironmentLoader._load_observability_config()
        compliance_config = EnvironmentLoader._load_compliance_config()
        export_config = EnvironmentLoader._load_export_config()
        scheduler_config = EnvironmentLoader._load_scheduler_config()
        
        # Load main configuration
        config = CrokBotConfig(
            environment=os.getenv("CROKBOT_ENVIRONMENT", "development"),
            debug=os.getenv("CROKBOT_DEBUG", "true").lower() == "true",
            secret_key=os.getenv("CROKBOT_SECRET_KEY", "dev-secret-key-change-in-production"),
            rate_limit_requests=int(os.getenv("RATE_LIMIT_REQUESTS", "100")),
            rate_limit_window=int(os.getenv("RATE_LIMIT_WINDOW", "3600")),
            
            # Sub-configurations
            database=database_config,
            redis=redis_config,
            celery=celery_config,
            fastapi=fastapi_config,
            opensearch=opensearch_config,
            scraping=scraping_config,
            validation=validation_config,
            ml=ml_config,
            observability=observability_config,
            compliance=compliance_config,
            export=export_config,
            scheduler=scheduler_config
        )
        
        logger.info(f"Configuration loaded for environment: {config.environment}")
        return config
    
    @staticmethod
    def _load_database_config() -> DatabaseConfig:
        """Load database configuration."""
        return DatabaseConfig(
            host=os.getenv("PGHOST", "localhost"),
            port=int(os.getenv("PGPORT", "5432")),
            user=os.getenv("PGUSER", "crokbot"),
            password=os.getenv("PGPASSWORD", "crokbot_password"),
            database=os.getenv("PGDATABASE", "crokbot"),
            ssl_mode=os.getenv("PGSSLMODE", "require"),
            pool_size=int(os.getenv("PG_POOL_SIZE", "10")),
            max_overflow=int(os.getenv("PG_MAX_OVERFLOW", "20"))
        )
    
    @staticmethod
    def _load_redis_config() -> RedisConfig:
        """Load Redis configuration."""
        return RedisConfig(
            host=os.getenv("REDIS_HOST", "localhost"),
            port=int(os.getenv("REDIS_PORT", "6379")),
            password=os.getenv("REDIS_PASSWORD"),
            username=os.getenv("REDIS_USERNAME"),
            database=int(os.getenv("REDIS_DB", "0")),
            tls_url=os.getenv("REDIS_TLS_URL")
        )
    
    @staticmethod
    def _load_celery_config() -> CeleryConfig:
        """Load Celery configuration."""
        return CeleryConfig(
            broker_url=os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0"),
            result_backend=os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0"),
            timezone=os.getenv("CELERY_TIMEZONE", "UTC"),
            worker_concurrency=int(os.getenv("CELERY_WORKER_CONCURRENCY", "4")),
            default_queue=os.getenv("CELERY_DEFAULT_QUEUE", "default"),
            batch_queue=os.getenv("CELERY_BATCH_QUEUE", "batch"),
            scraping_queue=os.getenv("CELERY_SCRAPING_QUEUE", "scraping"),
            validation_queue=os.getenv("CELERY_VALIDATION_QUEUE", "validation"),
            export_queue=os.getenv("CELERY_EXPORT_QUEUE", "export")
        )
    
    @staticmethod
    def _load_fastapi_config() -> FastAPIConfig:
        """Load FastAPI configuration."""
        return FastAPIConfig(
            host=os.getenv("UVICORN_HOST", "0.0.0.0"),
            port=int(os.getenv("UVICORN_PORT", "8000")),
            reload=os.getenv("UVICORN_RELOAD", "true").lower() == "true",
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            api_version=os.getenv("API_VERSION", "v1"),
            api_prefix=os.getenv("API_PREFIX", "/api/v1"),
            api_title=os.getenv("API_TITLE", "CrokBot API"),
            api_description=os.getenv("API_DESCRIPTION", "AI-Powered Lead Data Enrichment System")
        )
    
    @staticmethod
    def _load_opensearch_config() -> OpenSearchConfig:
        """Load OpenSearch configuration."""
        return OpenSearchConfig(
            host=os.getenv("OPENSEARCH_HOST", "localhost"),
            port=int(os.getenv("OPENSEARCH_PORT", "9200")),
            username=os.getenv("OPENSEARCH_USERNAME", "admin"),
            password=os.getenv("OPENSEARCH_PASSWORD", "admin"),
            use_ssl=os.getenv("OPENSEARCH_USE_SSL", "false").lower() == "true",
            verify_certs=os.getenv("OPENSEARCH_VERIFY_CERTS", "false").lower() == "true",
            java_opts=os.getenv("OPENSEARCH_JAVA_OPTS", "-Xms512m -Xmx512m")
        )
    
    @staticmethod
    def _load_scraping_config() -> ScrapingConfig:
        """Load scraping configuration."""
        proxy_list_str = os.getenv("PROXY_LIST", "")
        proxy_list = [p.strip() for p in proxy_list_str.split(",") if p.strip()]
        
        return ScrapingConfig(
            timeout_seconds=int(os.getenv("SCRAPER_TIMEOUT_SECONDS", "30")),
            max_retries=int(os.getenv("SCRAPER_MAX_RETRIES", "3")),
            delay_between_requests=float(os.getenv("SCRAPER_DELAY_BETWEEN_REQUESTS", "1.0")),
            proxy_enabled=os.getenv("PROXY_ENABLED", "false").lower() == "true",
            proxy_list=proxy_list,
            proxy_rotation_interval=int(os.getenv("PROXY_ROTATION_INTERVAL", "100")),
            proxy_health_check_interval=int(os.getenv("PROXY_HEALTH_CHECK_INTERVAL", "300")),
            stealth_enabled=os.getenv("STEALTH_ENABLED", "true").lower() == "true",
            stealth_user_agent_rotation=os.getenv("STEALTH_USER_AGENT_ROTATION", "true").lower() == "true",
            stealth_viewport_spoofing=os.getenv("STEALTH_VIEWPORT_SPOOFING", "true").lower() == "true",
            stealth_timezone_spoofing=os.getenv("STEALTH_TIMEZONE_SPOOFING", "true").lower() == "true"
        )
    
    @staticmethod
    def _load_validation_config() -> ValidationConfig:
        """Load validation configuration."""
        return ValidationConfig(
            email_enable_mx_check=os.getenv("VALIDATION_EMAIL_ENABLE_MX_CHECK", "true").lower() == "true",
            email_enable_smtp_check=os.getenv("VALIDATION_EMAIL_ENABLE_SMTP_CHECK", "true").lower() == "true",
            email_enable_disposable_check=os.getenv("VALIDATION_EMAIL_ENABLE_DISPOSABLE_CHECK", "true").lower() == "true",
            phone_enable_carrier_check=os.getenv("VALIDATION_PHONE_ENABLE_CARRIER_CHECK", "true").lower() == "true",
            phone_enable_dnc_check=os.getenv("VALIDATION_PHONE_ENABLE_DNC_CHECK", "true").lower() == "true"
        )
    
    @staticmethod
    def _load_ml_config() -> MLConfig:
        """Load machine learning configuration."""
        return MLConfig(
            model_cache_dir=os.getenv("ML_MODEL_CACHE_DIR", "./models"),
            embedding_model=os.getenv("ML_EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"),
            confidence_threshold=float(os.getenv("ML_CONFIDENCE_THRESHOLD", "0.7")),
            cuda_visible_devices=os.getenv("CUDA_VISIBLE_DEVICES", "0"),
            omp_num_threads=int(os.getenv("OMP_NUM_THREADS", "4")),
            mkl_num_threads=int(os.getenv("MKL_NUM_THREADS", "4")),
            torch_home=os.getenv("TORCH_HOME", "~/.cache/torch"),
            hf_home=os.getenv("HF_HOME", "~/.cache/huggingface"),
            hf_datasets_cache=os.getenv("HF_DATASETS_CACHE", "~/.cache/huggingface/datasets"),
            transformers_cache=os.getenv("TRANSFORMERS_CACHE", "~/.cache/huggingface/transformers"),
            hf_hub_token=os.getenv("HF_HUB_TOKEN")
        )
    
    @staticmethod
    def _load_observability_config() -> ObservabilityConfig:
        """Load observability configuration."""
        return ObservabilityConfig(
            log_format=os.getenv("LOG_FORMAT", "json"),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            log_correlation_enabled=os.getenv("LOG_CORRELATION_ENABLED", "true").lower() == "true",
            log_performance_enabled=os.getenv("LOG_PERFORMANCE_ENABLED", "true").lower() == "true",
            log_audit_enabled=os.getenv("LOG_AUDIT_ENABLED", "true").lower() == "true",
            metrics_enabled=os.getenv("METRICS_ENABLED", "true").lower() == "true",
            metrics_collection_interval=int(os.getenv("METRICS_COLLECTION_INTERVAL", "60")),
            metrics_prometheus_endpoint=os.getenv("METRICS_PROMETHEUS_ENDPOINT", "/metrics"),
            health_check_enabled=os.getenv("HEALTH_CHECK_ENABLED", "true").lower() == "true",
            health_check_interval=int(os.getenv("HEALTH_CHECK_INTERVAL", "30")),
            alerting_enabled=os.getenv("ALERTING_ENABLED", "false").lower() == "true"
        )
    
    @staticmethod
    def _load_compliance_config() -> ComplianceConfig:
        """Load compliance configuration."""
        return ComplianceConfig(
            gdpr_enabled=os.getenv("COMPLIANCE_GDPR_ENABLED", "true").lower() == "true",
            ccpa_enabled=os.getenv("COMPLIANCE_CCPA_ENABLED", "true").lower() == "true",
            dnc_enabled=os.getenv("COMPLIANCE_DNC_ENABLED", "true").lower() == "true",
            data_retention_leads=int(os.getenv("DATA_RETENTION_LEADS", "365")),
            data_retention_evidences=int(os.getenv("DATA_RETENTION_EVIDENCES", "90")),
            data_retention_exports=int(os.getenv("DATA_RETENTION_EXPORTS", "30")),
            data_retention_logs=int(os.getenv("DATA_RETENTION_LOGS", "90"))
        )
    
    @staticmethod
    def _load_export_config() -> ExportConfig:
        """Load export configuration."""
        return ExportConfig(
            directory=os.getenv("EXPORT_DIRECTORY", "./exports"),
            max_file_size_mb=int(os.getenv("EXPORT_MAX_FILE_SIZE_MB", "100")),
            enable_compression=os.getenv("EXPORT_ENABLE_COMPRESSION", "false").lower() == "true"
        )
    
    @staticmethod
    def _load_scheduler_config() -> SchedulerConfig:
        """Load scheduler configuration."""
        return SchedulerConfig(
            db_path=os.getenv("SCHEDULER_DB_PATH", "./freshness_scheduler.db"),
            max_jobs=int(os.getenv("SCHEDULER_MAX_JOBS", "1000")),
            cleanup_interval_hours=int(os.getenv("SCHEDULER_CLEANUP_INTERVAL_HOURS", "24")),
            freshness_email_max_age=int(os.getenv("FRESHNESS_EMAIL_MAX_AGE", "7")),
            freshness_phone_max_age=int(os.getenv("FRESHNESS_PHONE_MAX_AGE", "14")),
            freshness_company_max_age=int(os.getenv("FRESHNESS_COMPANY_MAX_AGE", "30")),
            freshness_social_max_age=int(os.getenv("FRESHNESS_SOCIAL_MAX_AGE", "21")),
            freshness_website_max_age=int(os.getenv("FRESHNESS_WEBSITE_MAX_AGE", "45"))
        )
    
    @staticmethod
    def load_from_file(file_path: str) -> CrokBotConfig:
        """Load configuration from a .env file."""
        if not os.path.exists(file_path):
            logger.warning(f"Environment file not found: {file_path}")
            return EnvironmentLoader.load_config()
        
        logger.info(f"Loading configuration from file: {file_path}")
        
        # Load environment variables from file
        with open(file_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key.strip()] = value.strip()
        
        return EnvironmentLoader.load_config()
    
    @staticmethod
    def validate_config(config: CrokBotConfig) -> List[str]:
        """Validate configuration and return list of warnings."""
        warnings = []
        
        # Check for development settings in production
        if config.environment == "production":
            if config.debug:
                warnings.append("DEBUG mode is enabled in production")
            if config.secret_key == "dev-secret-key-change-in-production":
                warnings.append("Default secret key is being used in production")
            if config.fastapi.reload:
                warnings.append("Auto-reload is enabled in production")
        
        # Check for weak passwords
        if config.database.password in ["crokbot_password", "password", "changeme"]:
            warnings.append("Weak database password detected")
        
        if config.redis.password in ["changeme", "password"]:
            warnings.append("Weak Redis password detected")
        
        # Check for default ports
        if config.database.port == 5432:
            warnings.append("Using default PostgreSQL port")
        if config.redis.port == 6379:
            warnings.append("Using default Redis port")
        
        # Check for localhost in production
        if config.environment == "production":
            if config.database.host == "localhost":
                warnings.append("Database host is localhost in production")
            if config.redis.host == "localhost":
                warnings.append("Redis host is localhost in production")
        
        return warnings


# Global configuration instance
_config: Optional[CrokBotConfig] = None


def get_config() -> CrokBotConfig:
    """Get the global configuration instance."""
    global _config
    if _config is None:
        _config = EnvironmentLoader.load_config()
    return _config


def reload_config() -> CrokBotConfig:
    """Reload configuration from environment variables."""
    global _config
    _config = EnvironmentLoader.load_config()
    return _config


def load_config_from_file(file_path: str) -> CrokBotConfig:
    """Load configuration from a .env file."""
    global _config
    _config = EnvironmentLoader.load_from_file(file_path)
    return _config


def validate_current_config() -> List[str]:
    """Validate the current configuration."""
    config = get_config()
    return EnvironmentLoader.validate_config(config)
