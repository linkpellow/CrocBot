# 🔑 Environment Setup Guide

This guide explains how to configure CrokBot's environment variables for different deployment scenarios.

## Quick Start

### 1. Interactive Setup (Recommended)

Run the interactive setup script to configure your environment:

```bash
python3 scripts/setup_environment.py
```

This script will:
- Guide you through all configuration options
- Create a `.env` file with your settings
- Update `.gitignore` to exclude sensitive files
- Provide production warnings and best practices

### 2. Manual Setup

Copy the example file and customize it:

```bash
cp .env.example .env
# Edit .env with your actual values
```

## Environment Variables Overview

### Basic Configuration

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `CROKBOT_ENVIRONMENT` | Environment (development/staging/production) | development | Yes |
| `CROKBOT_DEBUG` | Enable debug mode | true | No |
| `CROKBOT_SECRET_KEY` | Secret key for security | dev-secret-key | **Yes** in production |

### Database (PostgreSQL)

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `PGHOST` | Database host | localhost | Yes |
| `PGPORT` | Database port | 5432 | No |
| `PGUSER` | Database username | crokbot | Yes |
| `PGPASSWORD` | Database password | - | **Yes** |
| `PGDATABASE` | Database name | crokbot | Yes |
| `PGSSLMODE` | SSL mode | require | No |

### Redis

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `REDIS_HOST` | Redis host | localhost | Yes |
| `REDIS_PORT` | Redis port | 6379 | No |
| `REDIS_PASSWORD` | Redis password | - | No |
| `REDIS_USERNAME` | Redis username | - | No |
| `REDIS_DB` | Redis database number | 0 | No |

### Celery

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `CELERY_BROKER_URL` | Message broker URL | redis://localhost:6379/0 | Yes |
| `CELERY_RESULT_BACKEND` | Result backend URL | redis://localhost:6379/0 | Yes |
| `CELERY_TIMEZONE` | Worker timezone | UTC | No |
| `CELERY_WORKER_CONCURRENCY` | Number of worker processes | 4 | No |

### FastAPI / Uvicorn

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `UVICORN_HOST` | API host binding | 0.0.0.0 | No |
| `UVICORN_PORT` | API port | 8000 | No |
| `UVICORN_RELOAD` | Enable auto-reload | true | No |
| `LOG_LEVEL` | Logging level | INFO | No |

### OpenSearch

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `OPENSEARCH_HOST` | OpenSearch host | localhost | Yes |
| `OPENSEARCH_PORT` | OpenSearch port | 9200 | No |
| `OPENSEARCH_USERNAME` | OpenSearch username | admin | Yes |
| `OPENSEARCH_PASSWORD` | OpenSearch password | admin | **Yes** |

### Machine Learning

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `ML_MODEL_CACHE_DIR` | Model cache directory | ./models | No |
| `ML_EMBEDDING_MODEL` | Embedding model | sentence-transformers/all-MiniLM-L6-v2 | No |
| `ML_CONFIDENCE_THRESHOLD` | Confidence threshold | 0.7 | No |
| `CUDA_VISIBLE_DEVICES` | GPU device IDs | 0 | No |
| `HF_HUB_TOKEN` | HuggingFace token | - | No |

### Export & Scheduler

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `EXPORT_DIRECTORY` | Export file directory | ./exports | No |
| `SCHEDULER_DB_PATH` | Scheduler database path | ./freshness_scheduler.db | No |
| `FRESHNESS_EMAIL_MAX_AGE` | Email data max age (days) | 7 | No |
| `FRESHNESS_PHONE_MAX_AGE` | Phone data max age (days) | 14 | No |

## Configuration Examples

### Development Environment

```bash
# .env
CROKBOT_ENVIRONMENT=development
CROKBOT_DEBUG=true
CROKBOT_SECRET_KEY=dev-secret-key-change-in-production

# Database
PGHOST=localhost
PGPORT=5432
PGUSER=crokbot
PGPASSWORD=dev_password
PGDATABASE=crokbot_dev
PGSSLMODE=prefer

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_DB=0

# Celery
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
CELERY_TIMEZONE=UTC
CELERY_WORKER_CONCURRENCY=2

# FastAPI
UVICORN_HOST=127.0.0.1
UVICORN_PORT=8000
UVICORN_RELOAD=true
LOG_LEVEL=DEBUG

# OpenSearch
OPENSEARCH_HOST=localhost
OPENSEARCH_PORT=9200
OPENSEARCH_USERNAME=admin
OPENSEARCH_PASSWORD=admin
OPENSEARCH_USE_SSL=false
OPENSEARCH_VERIFY_CERTS=false

# ML
ML_MODEL_CACHE_DIR=./models
ML_EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
ML_CONFIDENCE_THRESHOLD=0.7
CUDA_VISIBLE_DEVICES=

# Export & Scheduler
EXPORT_DIRECTORY=./exports
SCHEDULER_DB_PATH=./freshness_scheduler.db
FRESHNESS_EMAIL_MAX_AGE=7
FRESHNESS_PHONE_MAX_AGE=14
```

### Production Environment

```bash
# .env
CROKBOT_ENVIRONMENT=production
CROKBOT_DEBUG=false
CROKBOT_SECRET_KEY=your-super-strong-secret-key-here

# Database
PGHOST=your-db-host.com
PGPORT=5432
PGUSER=crokbot_prod
PGPASSWORD=your-strong-db-password
PGDATABASE=crokbot_prod
PGSSLMODE=require

# Redis
REDIS_HOST=your-redis-host.com
REDIS_PORT=6379
REDIS_PASSWORD=your-strong-redis-password
REDIS_DB=0

# Celery
CELERY_BROKER_URL=redis://:your-strong-redis-password@your-redis-host.com:6379/0
CELERY_RESULT_BACKEND=redis://:your-strong-redis-password@your-redis-host.com:6379/0
CELERY_TIMEZONE=UTC
CELERY_WORKER_CONCURRENCY=8

# FastAPI
UVICORN_HOST=0.0.0.0
UVICORN_PORT=8000
UVICORN_RELOAD=false
LOG_LEVEL=WARNING

# OpenSearch
OPENSEARCH_HOST=your-opensearch-host.com
OPENSEARCH_PORT=9200
OPENSEARCH_USERNAME=admin
OPENSEARCH_PASSWORD=your-strong-opensearch-password
OPENSEARCH_USE_SSL=true
OPENSEARCH_VERIFY_CERTS=true

# ML
ML_MODEL_CACHE_DIR=/opt/crokbot/models
ML_EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
ML_CONFIDENCE_THRESHOLD=0.8
CUDA_VISIBLE_DEVICES=0,1

# Export & Scheduler
EXPORT_DIRECTORY=/opt/crokbot/exports
SCHEDULER_DB_PATH=/opt/crokbot/scheduler.db
FRESHNESS_EMAIL_MAX_AGE=3
FRESHNESS_PHONE_MAX_AGE=7
```

### Docker Environment

```bash
# .env
CROKBOT_ENVIRONMENT=development
CROKBOT_DEBUG=true

# Database (Docker service name)
PGHOST=postgres
PGPORT=5432
PGUSER=crokbot
PGPASSWORD=crokbot_password
PGDATABASE=crokbot
PGSSLMODE=prefer

# Redis (Docker service name)
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_DB=0

# Celery
CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/0

# FastAPI
UVICORN_HOST=0.0.0.0
UVICORN_PORT=8000
UVICORN_RELOAD=true

# OpenSearch (Docker service name)
OPENSEARCH_HOST=opensearch
OPENSEARCH_PORT=9200
OPENSEARCH_USERNAME=admin
OPENSEARCH_PASSWORD=admin
OPENSEARCH_USE_SSL=false
OPENSEARCH_VERIFY_CERTS=false
```

## Security Best Practices

### 1. Secret Management

- **Never commit `.env` files** to version control
- Use strong, unique passwords for all services
- Rotate secrets regularly in production
- Consider using a secrets management service (AWS Secrets Manager, HashiCorp Vault)

### 2. Production Security

```bash
# Required production settings
CROKBOT_DEBUG=false
CROKBOT_SECRET_KEY=<strong-random-key>
PGSSLMODE=require
OPENSEARCH_USE_SSL=true
OPENSEARCH_VERIFY_CERTS=true
```

### 3. Network Security

- Use firewalls to restrict access to database ports
- Enable SSL/TLS for all external connections
- Use VPN or private networks for database access
- Implement proper authentication for all services

## Environment-Specific Configurations

### Development

- Enable debug mode and auto-reload
- Use localhost for all services
- Disable SSL verification for local development
- Use lower worker concurrency

### Staging

- Disable debug mode
- Use production-like settings
- Enable SSL for external services
- Test with production data volumes

### Production

- Disable all development features
- Use strong authentication
- Enable SSL/TLS everywhere
- Use appropriate resource limits
- Implement monitoring and alerting

## Troubleshooting

### Common Issues

1. **Database Connection Failed**
   - Check `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD`
   - Verify database is running and accessible
   - Check firewall settings

2. **Redis Connection Failed**
   - Check `REDIS_HOST`, `REDIS_PORT`, `REDIS_PASSWORD`
   - Verify Redis is running
   - Check authentication settings

3. **OpenSearch Connection Failed**
   - Check `OPENSEARCH_HOST`, `OPENSEARCH_PORT`
   - Verify OpenSearch is running
   - Check SSL settings

4. **Permission Denied**
   - Check file permissions for export and model directories
   - Verify user has access to all required paths
   - Check Docker volume permissions

### Validation

Use the configuration validation function:

```python
from packages.config import validate_current_config

warnings = validate_current_config()
for warning in warnings:
    print(f"⚠️  {warning}")
```

## Next Steps

1. **Run the setup script**: `python3 scripts/setup_environment.py`
2. **Review your `.env` file** and adjust values as needed
3. **Start services**: `task up`
4. **Verify configuration**: Check API health endpoint
5. **Test functionality**: Run demo scripts

## Support

If you encounter issues:

1. Check the [troubleshooting section](#troubleshooting)
2. Review the [operations runbook](../runbook.md)
3. Check service logs for error messages
4. Verify all required services are running

---

**Remember**: Never commit your `.env` file to version control. It contains sensitive information that should remain private.

