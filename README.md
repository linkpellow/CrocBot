# CrokBot - AI-Powered Lead Data Enrichment System

An intelligent SaaS platform that automatically enriches Sales Navigator-style leads with high accuracy and freshness, while maintaining compliance with legal and ethical guidelines.

## 🚀 Features

- **Lead Enrichment Pipeline**: Scrape, validate, and enrich lead data with confidence scores
- **24/7 Automation**: Resilient, self-healing workflows with Celery
- **ML-Powered Confidence**: Entity resolution and field-level confidence scoring
- **Compliance First**: GDPR/CCPA compliant with audit trails and data deletion
- **Multi-Format Export**: Generate email_only, phone_only, and email_phone CSV exports

## 🏗️ Architecture

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   FastAPI   │    │   Celery    │    │  Playwright │
│   (API)     │◄──►│  (Worker)   │◄──►│ (Scraper)   │
└─────────────┘    └─────────────┘    └─────────────┘
       │                   │                   │
       ▼                   ▼                   ▼
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│ PostgreSQL  │    │    Redis    │    │ OpenSearch  │
│  (Leads)    │    │   (Queue)   │    │ (Evidence)  │
└─────────────┘    └─────────────┘    └─────────────┘
```

## 🛠️ Tech Stack

- **Backend**: FastAPI, Python 3.11+
- **Task Queue**: Celery + Redis
- **Database**: PostgreSQL 15 + TimescaleDB
- **Search**: OpenSearch 2.11
- **Scraping**: Playwright with stealth capabilities
- **ML**: Sentence-transformers, LightGBM, ONNX
- **Monitoring**: Prometheus metrics, structured logging

## 📁 Project Structure

```
CrokBot/
├── apps/                    # Application services
│   ├── api/                # FastAPI application
│   ├── worker/             # Celery worker
│   └── scraper/            # Playwright scrapers
├── packages/                # Shared packages
│   ├── common/             # Schemas, models, utilities
│   ├── ml/                 # ML models and scoring
│   └── validation/         # Data validation
├── tests/                   # Test suites
├── docs/                    # Documentation
├── scripts/                 # Utility scripts
├── docker-compose.dev.yml   # Development environment
└── Taskfile.yml            # Development tasks
```

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose
- Task (optional, for development commands)

### Development Setup

1. **Start all services:**
   ```bash
   task up
   ```

2. **Check service health:**
   ```bash
   task status
   ```

3. **View logs:**
   ```bash
   task logs
   ```

4. **Stop services:**
   ```bash
   task down
   ```

### Available Commands

```bash
# Infrastructure
task up          # Start all services
task down        # Stop all services
task restart     # Restart all services

# Development
task api         # Start only API service
task worker      # Start only worker service
task shell-api   # Shell into API container
task shell-db    # Database shell

# Testing
task test        # Run all tests
task test-unit   # Unit tests only
task test-e2e    # End-to-end tests

# Code Quality
task fmt         # Format code
task lint        # Lint code

# Monitoring
task status      # Check service health
task metrics     # Show Prometheus metrics
```

## 🔧 Development

### Service Ports

- **API**: http://localhost:8000
- **OpenSearch**: http://localhost:9200
- **OpenSearch Dashboards**: http://localhost:5601
- **Flower (Celery Monitor)**: http://localhost:5555
- **PostgreSQL**: localhost:5432
- **Redis**: localhost:6379

### Environment Variables

Key environment variables are configured in `docker-compose.dev.yml`:

- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `OPENSEARCH_URL`: OpenSearch endpoint
- `ENVIRONMENT`: Set to 'development'

## 📊 Data Flow

1. **Input**: CSV with basic lead data (name, email, zip)
2. **Scraping**: Playwright scrapers gather evidence from public sources
3. **Validation**: Email/phone validation with DNS checks and DNC suppression
4. **Enrichment**: ML-powered entity resolution and confidence scoring
5. **Export**: Three CSV formats with enriched, validated data

## 🔒 Compliance Features

- **Data Sources**: Public data only, respecting robots.txt and ToS
- **Privacy**: GDPR/CCPA compliant with erase/rectify endpoints
- **Audit**: Complete audit trails for all data operations
- **Suppression**: DNC list enforcement and opt-out management

## 🧪 Testing

```bash
# Run all tests
task test

# Run specific test suites
task test-unit      # Unit tests
task test-integration  # Integration tests
task test-e2e       # End-to-end tests
```

## 📈 Monitoring

- **Health Checks**: Built-in health endpoints for all services
- **Metrics**: Prometheus metrics exposed on `/metrics`
- **Logging**: Structured logging with correlation IDs
- **Observability**: OpenSearch dashboards for data analysis

## 🤝 Contributing

1. Follow the established project structure
2. Write tests for new functionality
3. Ensure code passes linting and formatting
4. Update documentation as needed

## 📄 License

[License information to be added]

## 🆘 Support

For questions or issues, please refer to the project documentation or create an issue in the repository.
