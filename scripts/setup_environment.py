#!/usr/bin/env python3
"""
Environment setup script for CrokBot.
This script helps you configure your environment variables.
"""

import os
import sys
from pathlib import Path
import getpass

def print_header():
    """Print script header."""
    print("🔑 CrokBot Environment Setup")
    print("=" * 50)
    print("This script will help you configure your environment variables.")
    print("You can run this script multiple times to update your configuration.")
    print()

def get_input(prompt: str, default: str = "", password: bool = False) -> str:
    """Get user input with optional default value."""
    if password:
        if default:
            print(f"{prompt} (press Enter to keep current value): ", end="")
            value = getpass.getpass("")
            return value if value else default
        else:
            return getpass.getpass(f"{prompt}: ")
    else:
        if default:
            value = input(f"{prompt} [{default}]: ").strip()
            return value if value else default
        else:
            return input(f"{prompt}: ").strip()

def get_boolean_input(prompt: str, default: bool = True) -> bool:
    """Get boolean input from user."""
    default_str = "Y/n" if default else "y/N"
    while True:
        value = input(f"{prompt} [{default_str}]: ").strip().lower()
        if not value:
            return default
        if value in ["y", "yes", "true", "1"]:
            return True
        if value in ["n", "no", "false", "0"]:
            return False
        print("Please enter y/yes or n/no")

def get_integer_input(prompt: str, default: int) -> int:
    """Get integer input from user."""
    while True:
        value = input(f"{prompt} [{default}]: ").strip()
        if not value:
            return default
        try:
            return int(value)
        except ValueError:
            print("Please enter a valid integer")

def setup_basic_config():
    """Setup basic configuration."""
    print("📋 Basic Configuration")
    print("-" * 30)
    
    config = {}
    
    # Environment
    config["CROKBOT_ENVIRONMENT"] = get_input(
        "Environment (development/staging/production)",
        "development"
    )
    
    # Debug mode
    config["CROKBOT_DEBUG"] = str(get_boolean_input(
        "Enable debug mode",
        config["CROKBOT_ENVIRONMENT"] == "development"
    )).lower()
    
    # Secret key
    if config["CROKBOT_ENVIRONMENT"] == "production":
        config["CROKBOT_SECRET_KEY"] = get_input(
            "Secret key (generate a strong random key)",
            "",
            password=True
        )
    else:
        config["CROKBOT_SECRET_KEY"] = "dev-secret-key-change-in-production"
    
    return config

def setup_database_config():
    """Setup database configuration."""
    print("\n🗄️  Database Configuration")
    print("-" * 30)
    
    config = {}
    
    config["PGHOST"] = get_input("PostgreSQL host", "localhost")
    config["PGPORT"] = str(get_integer_input("PostgreSQL port", 5432))
    config["PGUSER"] = get_input("PostgreSQL username", "crokbot")
    config["PGPASSWORD"] = get_input("PostgreSQL password", "", password=True)
    config["PGDATABASE"] = get_input("PostgreSQL database", "crokbot")
    config["PGSSLMODE"] = get_input("PostgreSQL SSL mode (require/prefer/disable)", "require")
    
    return config

def setup_redis_config():
    """Setup Redis configuration."""
    print("\n🔴 Redis Configuration")
    print("-" * 30)
    
    config = {}
    
    config["REDIS_HOST"] = get_input("Redis host", "localhost")
    config["REDIS_PORT"] = str(get_integer_input("Redis port", 6379))
    
    use_password = get_boolean_input("Does Redis require authentication?", False)
    if use_password:
        config["REDIS_PASSWORD"] = get_input("Redis password", "", password=True)
        config["REDIS_USERNAME"] = get_input("Redis username (optional)", "")
    else:
        config["REDIS_PASSWORD"] = ""
        config["REDIS_USERNAME"] = ""
    
    config["REDIS_DB"] = str(get_integer_input("Redis database number", 0))
    
    return config

def setup_celery_config():
    """Setup Celery configuration."""
    print("\n🐪 Celery Configuration")
    print("-" * 30)
    
    config = {}
    
    # Build Redis URL
    redis_host = os.getenv("REDIS_HOST", "localhost")
    redis_port = os.getenv("REDIS_PORT", "6379")
    redis_password = os.getenv("REDIS_PASSWORD", "")
    redis_db = os.getenv("REDIS_DB", "0")
    
    if redis_password:
        redis_url = f"redis://:{redis_password}@{redis_host}:{redis_port}/{redis_db}"
    else:
        redis_url = f"redis://{redis_host}:{redis_port}/{redis_db}"
    
    config["CELERY_BROKER_URL"] = get_input("Celery broker URL", redis_url)
    config["CELERY_RESULT_BACKEND"] = get_input("Celery result backend", redis_url)
    config["CELERY_TIMEZONE"] = get_input("Celery timezone", "UTC")
    config["CELERY_WORKER_CONCURRENCY"] = str(get_integer_input("Worker concurrency", 4))
    
    return config

def setup_fastapi_config():
    """Setup FastAPI configuration."""
    print("\n🚀 FastAPI Configuration")
    print("-" * 30)
    
    config = {}
    
    config["UVICORN_HOST"] = get_input("Uvicorn host", "0.0.0.0")
    config["UVICORN_PORT"] = str(get_integer_input("Uvicorn port", 8000))
    config["UVICORN_RELOAD"] = str(get_boolean_input("Enable auto-reload", True)).lower()
    config["LOG_LEVEL"] = get_input("Log level (DEBUG/INFO/WARNING/ERROR)", "INFO")
    
    return config

def setup_opensearch_config():
    """Setup OpenSearch configuration."""
    print("\n🔍 OpenSearch Configuration")
    print("-" * 30)
    
    config = {}
    
    config["OPENSEARCH_HOST"] = get_input("OpenSearch host", "localhost")
    config["OPENSEARCH_PORT"] = str(get_integer_input("OpenSearch port", 9200))
    config["OPENSEARCH_USERNAME"] = get_input("OpenSearch username", "admin")
    config["OPENSEARCH_PASSWORD"] = get_input("OpenSearch password", "", password=True)
    
    use_ssl = get_boolean_input("Use SSL for OpenSearch?", False)
    config["OPENSEARCH_USE_SSL"] = str(use_ssl).lower()
    config["OPENSEARCH_VERIFY_CERTS"] = str(not use_ssl).lower()
    
    return config

def setup_ml_config():
    """Setup machine learning configuration."""
    print("\n🤖 Machine Learning Configuration")
    print("-" * 30)
    
    config = {}
    
    config["ML_MODEL_CACHE_DIR"] = get_input("Model cache directory", "./models")
    config["ML_EMBEDDING_MODEL"] = get_input("Embedding model", "sentence-transformers/all-MiniLM-L6-v2")
    config["ML_CONFIDENCE_THRESHOLD"] = str(float(get_input("Confidence threshold", "0.7")))
    
    use_gpu = get_boolean_input("Use GPU acceleration?", False)
    if use_gpu:
        config["CUDA_VISIBLE_DEVICES"] = get_input("CUDA device IDs", "0")
    else:
        config["CUDA_VISIBLE_DEVICES"] = ""
    
    config["OMP_NUM_THREADS"] = str(get_integer_input("OpenMP threads", 4))
    config["MKL_NUM_THREADS"] = str(get_integer_input("MKL threads", 4))
    
    # HuggingFace token
    use_hf = get_boolean_input("Do you have a HuggingFace token?", False)
    if use_hf:
        config["HF_HUB_TOKEN"] = get_input("HuggingFace token", "", password=True)
    else:
        config["HF_HUB_TOKEN"] = ""
    
    return config

def setup_export_config():
    """Setup export configuration."""
    print("\n📤 Export Configuration")
    print("-" * 30)
    
    config = {}
    
    config["EXPORT_DIRECTORY"] = get_input("Export directory", "./exports")
    config["EXPORT_MAX_FILE_SIZE_MB"] = str(get_integer_input("Max file size (MB)", 100))
    config["EXPORT_ENABLE_COMPRESSION"] = str(get_boolean_input("Enable compression", False)).lower()
    
    return config

def setup_scheduler_config():
    """Setup scheduler configuration."""
    print("\n🔄 Scheduler Configuration")
    print("-" * 30)
    
    config = {}
    
    config["SCHEDULER_DB_PATH"] = get_input("Scheduler database path", "./freshness_scheduler.db")
    config["SCHEDULER_MAX_JOBS"] = str(get_integer_input("Max scheduler jobs", 1000))
    config["SCHEDULER_CLEANUP_INTERVAL_HOURS"] = str(get_integer_input("Cleanup interval (hours)", 24))
    
    # Freshness rules
    config["FRESHNESS_EMAIL_MAX_AGE"] = str(get_integer_input("Email max age (days)", 7))
    config["FRESHNESS_PHONE_MAX_AGE"] = str(get_integer_input("Phone max age (days)", 14))
    config["FRESHNESS_COMPANY_MAX_AGE"] = str(get_integer_input("Company max age (days)", 30))
    
    return config

def write_env_file(config: dict, file_path: str):
    """Write configuration to .env file."""
    print(f"\n💾 Writing configuration to {file_path}")
    
    # Read existing .env.example if it exists
    example_path = Path(".env.example")
    if example_path.exists():
        with open(example_path, 'r') as f:
            example_content = f.read()
    else:
        example_content = ""
    
    # Write new .env file
    with open(file_path, 'w') as f:
        f.write("# 🔑 CrokBot Environment Configuration\n")
        f.write(f"# Generated on: {os.popen('date').read().strip()}\n")
        f.write("# Environment: " + config.get("CROKBOT_ENVIRONMENT", "development") + "\n")
        f.write("# \n")
        f.write("# IMPORTANT: Never commit this file to version control!\n")
        f.write("# Add .env to your .gitignore file\n")
        f.write("# \n\n")
        
        # Write basic configuration
        f.write("#####################\n")
        f.write("# BASIC CONFIGURATION\n")
        f.write("#####################\n")
        for key, value in config.items():
            if key.startswith(("CROKBOT_", "API_", "RATE_LIMIT_")):
                f.write(f"{key}={value}\n")
        f.write("\n")
        
        # Write database configuration
        f.write("#####################\n")
        f.write("# DATABASE\n")
        f.write("#####################\n")
        for key, value in config.items():
            if key.startswith("PG"):
                f.write(f"{key}={value}\n")
        f.write("\n")
        
        # Write Redis configuration
        f.write("#####################\n")
        f.write("# REDIS\n")
        f.write("#####################\n")
        for key, value in config.items():
            if key.startswith("REDIS"):
                f.write(f"{key}={value}\n")
        f.write("\n")
        
        # Write Celery configuration
        f.write("#####################\n")
        f.write("# CELERY\n")
        f.write("#####################\n")
        for key, value in config.items():
            if key.startswith("CELERY"):
                f.write(f"{key}={value}\n")
        f.write("\n")
        
        # Write FastAPI configuration
        f.write("#####################\n")
        f.write("# FASTAPI / UVICORN\n")
        f.write("#####################\n")
        for key, value in config.items():
            if key.startswith(("UVICORN", "LOG_LEVEL")):
                f.write(f"{key}={value}\n")
        f.write("\n")
        
        # Write OpenSearch configuration
        f.write("#####################\n")
        f.write("# OPENSEARCH\n")
        f.write("#####################\n")
        for key, value in config.items():
            if key.startswith("OPENSEARCH"):
                f.write(f"{key}={value}\n")
        f.write("\n")
        
        # Write ML configuration
        f.write("#####################\n")
        f.write("# MACHINE LEARNING\n")
        f.write("#####################\n")
        for key, value in config.items():
            if key.startswith(("ML_", "CUDA_", "OMP_", "MKL_", "HF_")):
                f.write(f"{key}={value}\n")
        f.write("\n")
        
        # Write export configuration
        f.write("#####################\n")
        f.write("# EXPORT\n")
        f.write("#####################\n")
        for key, value in config.items():
            if key.startswith("EXPORT"):
                f.write(f"{key}={value}\n")
        f.write("\n")
        
        # Write scheduler configuration
        f.write("#####################\n")
        f.write("# SCHEDULER\n")
        f.write("#####################\n")
        for key, value in config.items():
            if key.startswith("SCHEDULER") or key.startswith("FRESHNESS"):
                f.write(f"{key}={value}\n")
        f.write("\n")
        
        # Write remaining configuration from example
        if example_content:
            f.write("#####################\n")
            f.write("# ADDITIONAL CONFIGURATION\n")
            f.write("#####################\n")
            f.write("# Uncomment and configure as needed:\n")
            f.write("# \n")
            
            # Extract additional configs from example
            lines = example_content.split('\n')
            in_additional = False
            for line in lines:
                if "SCRAPING & VALIDATION" in line:
                    in_additional = True
                if in_additional and line.strip() and not line.startswith('#'):
                    f.write(f"# {line}\n")
                elif in_additional and line.startswith('#'):
                    f.write(f"{line}\n")
    
    print(f"✅ Configuration written to {file_path}")

def create_gitignore_entry():
    """Create .gitignore entry if it doesn't exist."""
    gitignore_path = Path(".gitignore")
    
    if not gitignore_path.exists():
        with open(gitignore_path, 'w') as f:
            f.write("# CrokBot .gitignore\n")
            f.write("# \n")
            f.write("# Environment files\n")
            f.write(".env\n")
            f.write(".env.local\n")
            f.write(".env.*.local\n")
            f.write("# \n")
            f.write("# Python\n")
            f.write("__pycache__/\n")
            f.write("*.py[cod]\n")
            f.write("*.so\n")
            f.write("# \n")
            f.write("# Logs\n")
            f.write("logs/\n")
            f.write("*.log\n")
            f.write("# \n")
            f.write("# Exports\n")
            f.write("exports/\n")
            f.write("# \n")
            f.write("# Models\n")
            f.write("models/\n")
            f.write("# \n")
            f.write("# Scheduler\n")
            f.write("*.db\n")
            f.write("freshness_scheduler.db\n")
        print("✅ Created .gitignore file")
    else:
        # Check if .env is already in .gitignore
        with open(gitignore_path, 'r') as f:
            content = f.read()
        
        if ".env" not in content:
            with open(gitignore_path, 'a') as f:
                f.write("\n# Environment files\n")
                f.write(".env\n")
                f.write(".env.local\n")
                f.write(".env.*.local\n")
            print("✅ Added .env to .gitignore")

def main():
    """Main function."""
    print_header()
    
    # Check if .env already exists
    env_path = Path(".env")
    if env_path.exists():
        overwrite = get_boolean_input(
            f"File {env_path} already exists. Overwrite it?",
            False
        )
        if not overwrite:
            print("Setup cancelled.")
            return
    
    try:
        # Collect configuration
        config = {}
        config.update(setup_basic_config())
        config.update(setup_database_config())
        config.update(setup_redis_config())
        config.update(setup_celery_config())
        config.update(setup_fastapi_config())
        config.update(setup_opensearch_config())
        config.update(setup_ml_config())
        config.update(setup_export_config())
        config.update(setup_scheduler_config())
        
        # Write configuration
        write_env_file(config, ".env")
        
        # Create .gitignore entry
        create_gitignore_entry()
        
        print("\n🎉 Environment setup completed successfully!")
        print("\n📋 Next steps:")
        print("1. Review your .env file")
        print("2. Update any values that need adjustment")
        print("3. Start your services with: task up")
        print("4. Check the API health: curl http://localhost:8000/health")
        
        if config.get("CROKBOT_ENVIRONMENT") == "production":
            print("\n⚠️  PRODUCTION WARNINGS:")
            print("- Change the default secret key")
            print("- Use strong passwords for databases")
            print("- Enable SSL/TLS for all connections")
            print("- Review security settings")
        
    except KeyboardInterrupt:
        print("\n\n❌ Setup cancelled by user.")
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
