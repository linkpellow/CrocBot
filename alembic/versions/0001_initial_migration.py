"""Initial migration - create all tables

Revision ID: 0001
Revises: 
Create Date: 2025-01-02 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '0001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create leads table
    op.create_table('leads',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('metadata', postgresql.JSONB, nullable=False),
        sa.Column('first_name', sa.String(length=100), nullable=False),
        sa.Column('last_name', sa.String(length=100), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=True),
        sa.Column('zip_code', sa.String(length=20), nullable=True),
        sa.Column('company', sa.String(length=255), nullable=True),
        sa.Column('job_title', sa.String(length=255), nullable=True),
        sa.Column('enrichment_status', sa.String(length=50), nullable=False),
        sa.Column('last_enriched_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_leads_names_fts', 'leads', ['first_name', 'last_name'], unique=False, postgresql_using='gin')
    op.create_index('idx_leads_email_zip', 'leads', ['email', 'zip_code'], unique=False)
    op.create_index('idx_leads_company', 'leads', ['company'], unique=False)
    op.create_index('idx_leads_enrichment_status', 'leads', ['enrichment_status'], unique=False)
    op.create_index('idx_leads_updated', 'leads', ['updated_at'], unique=False)
    op.create_index('idx_leads_first_name', 'leads', ['first_name'], unique=False)
    op.create_index('idx_leads_last_name', 'leads', ['last_name'], unique=False)
    op.create_index('idx_leads_email', 'leads', ['email'], unique=False)
    op.create_index('idx_leads_zip_code', 'leads', ['zip_code'], unique=False)

    # Create contacts table
    op.create_table('contacts',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('metadata', postgresql.JSONB, nullable=False),
        sa.Column('lead_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('source_evidence_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('contact_type', sa.String(length=20), nullable=False),
        sa.Column('value', sa.String(length=255), nullable=False),
        sa.Column('normalized_value', sa.String(length=255), nullable=True),
        sa.Column('validation_status', sa.String(length=50), nullable=False),
        sa.Column('confidence_score', sa.Numeric(precision=3, scale=2), nullable=False),
        sa.Column('mx_status', sa.String(length=50), nullable=True),
        sa.Column('smtp_status', sa.String(length=50), nullable=True),
        sa.Column('disposable_flag', sa.Boolean(), nullable=True),
        sa.Column('e164', sa.String(length=20), nullable=True),
        sa.Column('line_type', sa.String(length=50), nullable=True),
        sa.Column('carrier', sa.String(length=100), nullable=True),
        sa.Column('dnc_flag', sa.Boolean(), nullable=True),
        sa.ForeignKeyConstraint(['lead_id'], ['leads.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['source_evidence_id'], ['evidences.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_contacts_lead_type', 'contacts', ['lead_id', 'contact_type'], unique=False)
    op.create_index('idx_contacts_value', 'contacts', ['value'], unique=False)
    op.create_index('idx_contacts_validation', 'contacts', ['validation_status'], unique=False)
    op.create_index('idx_contacts_confidence', 'contacts', ['confidence_score'], unique=False)
    op.create_index('idx_contacts_email_specific', 'contacts', ['mx_status', 'smtp_status'], unique=False)
    op.create_index('idx_contacts_phone_specific', 'contacts', ['e164', 'line_type', 'carrier'], unique=False)
    op.create_index('idx_contacts_lead_id', 'contacts', ['lead_id'], unique=False)
    op.create_index('idx_contacts_contact_type', 'contacts', ['contact_type'], unique=False)
    op.create_index('idx_contacts_source_evidence_id', 'contacts', ['source_evidence_id'], unique=False)

    # Create evidences table
    op.create_table('evidences',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('metadata', postgresql.JSONB, nullable=False),
        sa.Column('lead_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('source', sa.String(length=100), nullable=False),
        sa.Column('url', sa.Text(), nullable=True),
        sa.Column('captured_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('parsed_fields', postgresql.JSONB, nullable=False),
        sa.Column('raw_snippet_hash', sa.String(length=64), nullable=True),
        sa.Column('confidence_score', sa.Numeric(precision=3, scale=2), nullable=True),
        sa.ForeignKeyConstraint(['lead_id'], ['leads.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_evidences_lead_source', 'evidences', ['lead_id', 'source'], unique=False)
    op.create_index('idx_evidences_source', 'evidences', ['source'], unique=False)
    op.create_index('idx_evidences_captured', 'evidences', ['captured_at'], unique=False)
    op.create_index('idx_evidences_hash', 'evidences', ['raw_snippet_hash'], unique=False)
    op.create_index('idx_evidences_confidence', 'evidences', ['confidence_score'], unique=False)
    op.create_index('idx_evidences_parsed_fields', 'evidences', ['parsed_fields'], unique=False, postgresql_using='gin')
    op.create_index('idx_evidences_lead_id', 'evidences', ['lead_id'], unique=False)

    # Create jobs table
    op.create_table('jobs',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('metadata', postgresql.JSONB, nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('total_leads', sa.Integer(), nullable=False),
        sa.Column('processed_leads', sa.Integer(), nullable=False),
        sa.Column('failed_leads', sa.Integer(), nullable=False),
        sa.Column('successful_leads', sa.Integer(), nullable=False),
        sa.Column('priority', sa.Integer(), nullable=False),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('estimated_completion', sa.DateTime(timezone=True), nullable=True),
        sa.Column('progress_percentage', sa.Numeric(precision=5, scale=2), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_jobs_status', 'jobs', ['status'], unique=False)
    op.create_index('idx_jobs_priority', 'jobs', ['priority'], unique=False)
    op.create_index('idx_jobs_progress', 'jobs', ['progress_percentage'], unique=False)
    op.create_index('idx_jobs_created', 'jobs', ['created_at'], unique=False)
    op.create_index('idx_jobs_updated', 'jobs', ['updated_at'], unique=False)
    op.create_index('idx_jobs_priority_created', 'jobs', ['priority', 'created_at'], unique=False)
    op.create_index('idx_jobs_name', 'jobs', ['name'], unique=False)

    # Create tasks table
    op.create_table('tasks',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('metadata', postgresql.JSONB, nullable=False),
        sa.Column('job_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('lead_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('task_type', sa.String(length=50), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('priority', sa.Integer(), nullable=False),
        sa.Column('attempts', sa.Integer(), nullable=False),
        sa.Column('max_attempts', sa.Integer(), nullable=False),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('scheduled_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('retry_after', sa.DateTime(timezone=True), nullable=True),
        sa.Column('result', postgresql.JSONB, nullable=True),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(['job_id'], ['jobs.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['lead_id'], ['leads.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_tasks_job_id', 'tasks', ['job_id'], unique=False)
    op.create_index('idx_tasks_lead_id', 'tasks', ['lead_id'], unique=False)
    op.create_index('idx_tasks_type', 'tasks', ['task_type'], unique=False)
    op.create_index('idx_tasks_status', 'tasks', ['status'], unique=False)
    op.create_index('idx_tasks_priority', 'tasks', ['priority'], unique=False)
    op.create_index('idx_tasks_scheduled', 'tasks', ['scheduled_at'], unique=False)
    op.create_index('idx_tasks_retry', 'tasks', ['retry_after'], unique=False)
    op.create_index('idx_tasks_priority_created', 'tasks', ['priority', 'created_at'], unique=False)
    op.create_index('idx_tasks_job_status', 'tasks', ['job_id', 'status'], unique=False)

    # Create exports table
    op.create_table('exports',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('metadata', postgresql.JSONB, nullable=False),
        sa.Column('job_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('export_type', sa.String(length=50), nullable=False),
        sa.Column('format', sa.String(length=20), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('file_path', sa.Text(), nullable=True),
        sa.Column('file_size', sa.Integer(), nullable=True),
        sa.Column('row_count', sa.Integer(), nullable=True),
        sa.Column('column_count', sa.Integer(), nullable=True),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('download_url', sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(['job_id'], ['jobs.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_exports_job_id', 'exports', ['job_id'], unique=False)
    op.create_index('idx_exports_type', 'exports', ['export_type'], unique=False)
    op.create_index('idx_exports_format', 'exports', ['format'], unique=False)
    op.create_index('idx_exports_status', 'exports', ['status'], unique=False)
    op.create_index('idx_exports_expires', 'exports', ['expires_at'], unique=False)
    op.create_index('idx_exports_created', 'exports', ['created_at'], unique=False)

    # Create export_templates table
    op.create_table('export_templates',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('metadata', postgresql.JSONB, nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('export_type', sa.String(length=50), nullable=False),
        sa.Column('format', sa.String(length=20), nullable=False),
        sa.Column('columns', postgresql.JSONB, nullable=False),
        sa.Column('filters', postgresql.JSONB, nullable=False),
        sa.Column('sort_by', sa.String(length=100), nullable=True),
        sa.Column('sort_order', sa.String(length=10), nullable=False),
        sa.Column('is_default', sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_export_templates_name', 'export_templates', ['name'], unique=False)
    op.create_index('idx_export_templates_type', 'export_templates', ['export_type'], unique=False)
    op.create_index('idx_export_templates_default', 'export_templates', ['is_default'], unique=False)
    op.create_index('idx_export_templates_columns', 'export_templates', ['columns'], unique=False, postgresql_using='gin')

    # Create dnc_suppression table
    op.create_table('dnc_suppression',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('metadata', postgresql.JSONB, nullable=False),
        sa.Column('phone_number', sa.String(length=20), nullable=False),
        sa.Column('email_address', sa.String(length=255), nullable=True),
        sa.Column('suppression_type', sa.String(length=50), nullable=False),
        sa.Column('source', sa.String(length=100), nullable=True),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_dnc_phone', 'dnc_suppression', ['phone_number'], unique=False)
    op.create_index('idx_dnc_email', 'dnc_suppression', ['email_address'], unique=False)
    op.create_index('idx_dnc_type', 'dnc_suppression', ['suppression_type'], unique=False)
    op.create_index('idx_dnc_source', 'dnc_suppression', ['source'], unique=False)
    op.create_index('idx_dnc_expires', 'dnc_suppression', ['expires_at'], unique=False)
    op.create_index('idx_dnc_phone_type', 'dnc_suppression', ['phone_number', 'suppression_type'], unique=False)
    op.create_index('idx_dnc_email_type', 'dnc_suppression', ['email_address', 'suppression_type'], unique=False)

    # Create data_access_log table
    op.create_table('data_access_log',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('metadata', postgresql.JSONB, nullable=False),
        sa.Column('user_id', sa.String(length=100), nullable=True),
        sa.Column('session_id', sa.String(length=100), nullable=True),
        sa.Column('action', sa.String(length=100), nullable=False),
        sa.Column('resource_type', sa.String(length=100), nullable=True),
        sa.Column('resource_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('ip_address', sa.String(length=45), nullable=True),
        sa.Column('user_agent', sa.Text(), nullable=True),
        sa.Column('request_method', sa.String(length=10), nullable=True),
        sa.Column('request_path', sa.Text(), nullable=True),
        sa.Column('request_params', postgresql.JSONB, nullable=True),
        sa.Column('response_status', sa.Integer(), nullable=True),
        sa.Column('response_size', sa.Integer(), nullable=True),
        sa.Column('processing_time_ms', sa.Integer(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_audit_user', 'data_access_log', ['user_id'], unique=False)
    op.create_index('idx_audit_action', 'data_access_log', ['action'], unique=False)
    op.create_index('idx_audit_resource', 'data_access_log', ['resource_type', 'resource_id'], unique=False)
    op.create_index('idx_audit_timestamp', 'data_access_log', ['created_at'], unique=False)
    op.create_index('idx_audit_ip', 'data_access_log', ['ip_address'], unique=False)
    op.create_index('idx_audit_session', 'data_access_log', ['session_id'], unique=False)
    op.create_index('idx_audit_request_path', 'data_access_log', ['request_path'], unique=False)

    # Create privacy_requests table
    op.create_table('privacy_requests',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('metadata', postgresql.JSONB, nullable=False),
        sa.Column('request_type', sa.String(length=50), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('requester_email', sa.String(length=255), nullable=False),
        sa.Column('requester_name', sa.String(length=255), nullable=True),
        sa.Column('verification_token', sa.String(length=255), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('data_subject_identifiers', postgresql.JSONB, nullable=True),
        sa.Column('submitted_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('processed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('result_summary', sa.Text(), nullable=True),
        sa.Column('affected_records_count', sa.Integer(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_privacy_type', 'privacy_requests', ['request_type'], unique=False)
    op.create_index('idx_privacy_status', 'privacy_requests', ['status'], unique=False)
    op.create_index('idx_privacy_requester', 'privacy_requests', ['requester_email'], unique=False)
    op.create_index('idx_privacy_submitted', 'privacy_requests', ['submitted_at'], unique=False)
    op.create_index('idx_privacy_processed', 'privacy_requests', ['processed_at'], unique=False)
    op.create_index('idx_privacy_verification', 'privacy_requests', ['verification_token'], unique=False)


def downgrade() -> None:
    # Drop tables in reverse order
    op.drop_table('privacy_requests')
    op.drop_table('data_access_log')
    op.drop_table('dnc_suppression')
    op.drop_table('export_templates')
    op.drop_table('exports')
    op.drop_table('tasks')
    op.drop_table('jobs')
    op.drop_table('evidences')
    op.drop_table('contacts')
    op.drop_table('leads')
