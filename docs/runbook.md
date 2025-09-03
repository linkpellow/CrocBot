# CrokBot Operations Runbook

## Table of Contents
1. [System Overview](#system-overview)
2. [Emergency Procedures](#emergency-procedures)
3. [Recovery Procedures](#recovery-procedures)
4. [Compliance Workflows](#compliance-workflows)
5. [Monitoring & Alerting](#monitoring--alerting)
6. [Maintenance Procedures](#maintenance-procedures)
7. [Troubleshooting](#troubleshooting)
8. [Contact Information](#contact-information)

## System Overview

### Architecture Components
- **API Service**: FastAPI application serving REST endpoints
- **Worker Service**: Celery workers processing background tasks
- **Database**: PostgreSQL for persistent data storage
- **Cache**: Redis for session and task queue management
- **Search**: OpenSearch for evidence indexing
- **Scheduler**: Freshness scheduler for lead refresh automation
- **Export Manager**: CSV generation and file management

### Key Services
- **Lead Enrichment Pipeline**: Scrape → Validate → Resolve → Score → Persist → Export
- **Freshness Management**: Automated lead refresh scheduling
- **Export Generation**: Three CSV formats (email_only, phone_only, email_phone)
- **Compliance**: GDPR/CCPA data subject rights management

## Emergency Procedures

### Service Outage Response

#### 1. Immediate Response (0-5 minutes)
```bash
# Check service status
task status

# Check logs for errors
tail -f logs/crokbot.log | grep ERROR

# Verify database connectivity
python3 scripts/check_db_connection.py
```

#### 2. Service Recovery (5-15 minutes)
```bash
# Restart API service
task api:restart

# Restart worker service
task worker:restart

# Check service health
curl http://localhost:8000/health
```

#### 3. Escalation (15+ minutes)
- Contact on-call engineer
- Notify system administrator
- Update status page
- Begin incident documentation

### Database Emergency

#### Connection Issues
```bash
# Check PostgreSQL status
docker-compose ps postgres

# Restart database
docker-compose restart postgres

# Verify connectivity
python3 scripts/verify_db_connection.py
```

#### Data Corruption
```bash
# Stop all services
task down

# Restore from backup
docker-compose exec postgres pg_restore -U crokbot -d crokbot /backups/latest.dump

# Restart services
task up
```

## Recovery Procedures

### Service Recovery

#### API Service Recovery
```bash
# Check API logs
docker-compose logs api

# Restart API container
docker-compose restart api

# Verify API health
curl http://localhost:8000/api/v1/health

# Check metrics endpoint
curl http://localhost:8000/api/v1/metrics/
```

#### Worker Service Recovery
```bash
# Check worker logs
docker-compose logs worker

# Restart worker container
docker-compose restart worker

# Verify Celery status
docker-compose exec worker celery -A apps.worker.celery_app status

# Check task queue
docker-compose exec worker celery -A apps.worker.celery_app inspect active
```

#### Scheduler Recovery
```bash
# Check scheduler status
curl http://localhost:8000/api/v1/freshness/status

# Restart scheduler
curl -X POST http://localhost:8000/api/v1/freshness/scheduler/restart

# Verify scheduler health
curl http://localhost:8000/api/v1/freshness/status
```

### Data Recovery

#### Export File Recovery
```bash
# Check export directory
ls -la exports/

# Verify file integrity
python3 scripts/verify_exports.py

# Regenerate missing exports
python3 scripts/regenerate_exports.py --job-id <job_id>
```

#### Database Recovery
```bash
# Check database size
docker-compose exec postgres psql -U crokbot -c "SELECT pg_size_pretty(pg_database_size('crokbot'));"

# Check table health
docker-compose exec postgres psql -U crokbot -c "SELECT schemaname, tablename, n_tup_ins, n_tup_upd, n_tup_del FROM pg_stat_user_tables;"

# Rebuild indices if needed
docker-compose exec postgres psql -U crokbot -c "REINDEX DATABASE crokbot;"
```

### Performance Recovery

#### Memory Issues
```bash
# Check memory usage
docker stats

# Restart memory-intensive services
docker-compose restart worker

# Clear Redis cache
docker-compose exec redis redis-cli FLUSHALL
```

#### CPU Issues
```bash
# Check CPU usage
docker stats

# Scale worker instances
docker-compose up -d --scale worker=3

# Check for runaway processes
docker-compose exec worker ps aux | grep python
```

## Compliance Workflows

### GDPR Data Subject Rights

#### Right to Access
```bash
# Generate data export for user
python3 scripts/gdpr_access.py --user-id <user_id> --email <email>

# Verify export completeness
python3 scripts/verify_gdpr_export.py --export-id <export_id>
```

#### Right to Rectification
```bash
# Update user data
python3 scripts/gdpr_rectify.py --user-id <user_id> --field <field> --value <value>

# Verify changes
python3 scripts/verify_gdpr_changes.py --user-id <user_id>
```

#### Right to Erasure
```bash
# Initiate data erasure
python3 scripts/gdpr_erase.py --user-id <user_id> --reason <reason>

# Verify erasure completion
python3 scripts/verify_gdpr_erasure.py --user-id <user_id>

# Generate erasure report
python3 scripts/generate_erasure_report.py --user-id <user_id>
```

#### Right to Portability
```bash
# Generate portable data format
python3 scripts/gdpr_portability.py --user-id <user_id> --format json

# Verify data completeness
python3 scripts/verify_portability.py --export-id <export_id>
```

### CCPA Compliance

#### Consumer Rights Management
```bash
# Process CCPA request
python3 scripts/ccpa_request.py --request-type <type> --consumer-id <id>

# Verify request processing
python3 scripts/verify_ccpa_request.py --request-id <id>
```

#### Data Deletion Verification
```bash
# Verify CCPA deletion
python3 scripts/verify_ccpa_deletion.py --consumer-id <id>

# Generate compliance report
python3 scripts/ccpa_compliance_report.py --period <period>
```

### DNC Registry Compliance

#### DNC Check Verification
```bash
# Verify DNC checking
python3 scripts/verify_dnc_compliance.py --phone <phone>

# Update DNC registry
python3 scripts/update_dnc_registry.py --registry <registry> --file <file>
```

## Monitoring & Alerting

### Health Checks

#### Service Health
```bash
# Check all services
curl http://localhost:8000/health
curl http://localhost:8000/api/v1/health

# Check individual components
curl http://localhost:8000/api/v1/status
curl http://localhost:8000/api/v1/freshness/status
```

#### Database Health
```bash
# Check database connections
docker-compose exec postgres psql -U crokbot -c "SELECT count(*) FROM pg_stat_activity;"

# Check query performance
docker-compose exec postgres psql -U crokbot -c "SELECT query, calls, total_time, mean_time FROM pg_stat_statements ORDER BY total_time DESC LIMIT 10;"
```

#### Queue Health
```bash
# Check Celery queue status
docker-compose exec worker celery -A apps.worker.celery_app inspect active

# Check Redis status
docker-compose exec redis redis-cli info
```

### Metrics Collection

#### Prometheus Metrics
```bash
# View metrics
curl http://localhost:8000/api/v1/metrics/

# Get metrics summary
curl http://localhost:8000/api/v1/metrics/summary

# Check metrics health
curl http://localhost:8000/api/v1/metrics/health
```

#### Log Analysis
```bash
# Search for errors
grep ERROR logs/crokbot.log | tail -20

# Search for specific correlation ID
grep "correlation_id: <id>" logs/crokbot.log

# Monitor real-time logs
tail -f logs/crokbot.log | grep -E "(ERROR|WARNING|CRITICAL)"
```

### Alerting Thresholds

#### Performance Alerts
- **API Response Time**: > 5 seconds
- **Database Query Time**: > 10 seconds
- **Worker Queue Size**: > 1000 tasks
- **Memory Usage**: > 80%
- **CPU Usage**: > 90%

#### Business Alerts
- **Lead Processing Rate**: < 100 leads/hour
- **Export Generation Time**: > 30 minutes
- **Data Freshness**: > 48 hours
- **Error Rate**: > 5%

## Maintenance Procedures

### Daily Maintenance

#### Health Check
```bash
# Run daily health check
python3 scripts/daily_health_check.py

# Check disk space
df -h

# Check log rotation
ls -la logs/
```

#### Data Cleanup
```bash
# Clean old exports
python3 scripts/cleanup_exports.py --days 30

# Clean old logs
python3 scripts/cleanup_logs.py --days 7

# Clean Redis cache
docker-compose exec redis redis-cli FLUSHDB
```

### Weekly Maintenance

#### Performance Analysis
```bash
# Generate performance report
python3 scripts/weekly_performance_report.py

# Analyze slow queries
python3 scripts/analyze_slow_queries.py

# Check index usage
python3 scripts/check_index_usage.py
```

#### Security Updates
```bash
# Update dependencies
pip install -r requirements.txt --upgrade

# Check for security vulnerabilities
python3 scripts/security_scan.py

# Update SSL certificates
python3 scripts/update_ssl.py
```

### Monthly Maintenance

#### Backup Verification
```bash
# Verify backup integrity
python3 scripts/verify_backups.py

# Test restore procedures
python3 scripts/test_restore.py

# Update backup retention
python3 scripts/update_backup_retention.py
```

#### Compliance Review
```bash
# Generate compliance report
python3 scripts/monthly_compliance_report.py

# Audit data retention
python3 scripts/audit_data_retention.py

# Review access logs
python3 scripts/review_access_logs.py
```

## Troubleshooting

### Common Issues

#### High Memory Usage
```bash
# Check memory usage
docker stats

# Identify memory leaks
docker-compose exec worker python3 -m memory_profiler

# Restart memory-intensive services
docker-compose restart worker
```

#### Slow Database Queries
```bash
# Check slow queries
docker-compose exec postgres psql -U crokbot -c "SELECT query, total_time, calls FROM pg_stat_statements ORDER BY total_time DESC LIMIT 10;"

# Analyze query plans
docker-compose exec postgres psql -U crokbot -c "EXPLAIN ANALYZE <query>;"

# Rebuild indices
docker-compose exec postgres psql -U crokbot -c "REINDEX DATABASE crokbot;"
```

#### Export Generation Failures
```bash
# Check export logs
grep "export" logs/crokbot.log | tail -20

# Verify file permissions
ls -la exports/

# Check disk space
df -h exports/
```

#### Scheduler Issues
```bash
# Check scheduler status
curl http://localhost:8000/api/v1/freshness/status

# Check scheduler logs
grep "scheduler" logs/crokbot.log | tail -20

# Restart scheduler
curl -X POST http://localhost:8000/api/v1/freshness/scheduler/restart
```

### Debug Procedures

#### Enable Debug Logging
```bash
# Set debug level
export LOG_LEVEL=DEBUG

# Restart services
task restart

# Monitor debug logs
tail -f logs/crokbot.log | grep DEBUG
```

#### Correlation ID Tracing
```bash
# Find correlation ID in logs
grep "correlation_id: <id>" logs/crokbot.log

# Trace request flow
python3 scripts/trace_request.py --correlation-id <id>
```

#### Performance Profiling
```bash
# Profile API endpoints
python3 scripts/profile_api.py --endpoint <endpoint>

# Profile database queries
python3 scripts/profile_db.py --table <table>

# Profile worker tasks
python3 scripts/profile_worker.py --task <task>
```

## Contact Information

### On-Call Schedule
- **Primary**: [Primary Engineer] - [Phone] - [Email]
- **Secondary**: [Secondary Engineer] - [Phone] - [Email]
- **Escalation**: [System Administrator] - [Phone] - [Email]

### Emergency Contacts
- **Infrastructure Team**: [Phone] - [Email]
- **Security Team**: [Phone] - [Email]
- **Compliance Team**: [Phone] - [Email]

### Documentation
- **System Architecture**: `/docs/architecture.md`
- **API Documentation**: `/docs/api.md`
- **Data Models**: `/docs/data_models.md`
- **Compliance Guide**: `/docs/compliance.md`

---

**Last Updated**: 2025-01-01
**Version**: 1.0.0
**Maintained By**: CrokBot Operations Team
