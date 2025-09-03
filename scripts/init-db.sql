-- CrokBot Database Initialization Script
-- This script sets up the initial database schema for development

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";
CREATE EXTENSION IF NOT EXISTS "btree_gin";

-- Create schemas
CREATE SCHEMA IF NOT EXISTS crokbot;
CREATE SCHEMA IF NOT EXISTS audit;

-- Set search path
SET search_path TO crokbot, public;

-- Create base tables
CREATE TABLE IF NOT EXISTS leads (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(255),
    zip_code VARCHAR(20),
    company VARCHAR(255),
    job_title VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    enrichment_status VARCHAR(50) DEFAULT 'pending',
    last_enriched_at TIMESTAMP WITH TIME ZONE,
    metadata JSONB DEFAULT '{}'::jsonb
);

CREATE TABLE IF NOT EXISTS jobs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    status VARCHAR(50) DEFAULT 'pending',
    total_leads INTEGER DEFAULT 0,
    processed_leads INTEGER DEFAULT 0,
    failed_leads INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    metadata JSONB DEFAULT '{}'::jsonb
);

CREATE TABLE IF NOT EXISTS tasks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    job_id UUID REFERENCES jobs(id) ON DELETE CASCADE,
    lead_id UUID REFERENCES leads(id) ON DELETE CASCADE,
    task_type VARCHAR(50) NOT NULL,
    status VARCHAR(50) DEFAULT 'pending',
    priority INTEGER DEFAULT 0,
    attempts INTEGER DEFAULT 0,
    max_attempts INTEGER DEFAULT 3,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    result JSONB,
    error_message TEXT
);

CREATE TABLE IF NOT EXISTS evidences (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    lead_id UUID REFERENCES leads(id) ON DELETE CASCADE,
    source VARCHAR(100) NOT NULL,
    url TEXT,
    captured_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    parsed_fields JSONB DEFAULT '{}'::jsonb,
    raw_snippet_hash VARCHAR(64),
    confidence_score DECIMAL(3,2),
    metadata JSONB DEFAULT '{}'::jsonb
);

CREATE TABLE IF NOT EXISTS contacts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    lead_id UUID REFERENCES leads(id) ON DELETE CASCADE,
    contact_type VARCHAR(20) NOT NULL, -- 'email' or 'phone'
    value VARCHAR(255) NOT NULL,
    normalized_value VARCHAR(255),
    validation_status VARCHAR(50) DEFAULT 'pending',
    confidence_score DECIMAL(3,2),
    source_evidence_id UUID REFERENCES evidences(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    metadata JSONB DEFAULT '{}'::jsonb
);

CREATE TABLE IF NOT EXISTS exports (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    job_id UUID REFERENCES jobs(id) ON DELETE CASCADE,
    export_type VARCHAR(50) NOT NULL, -- 'email_only', 'phone_only', 'email_phone'
    file_path TEXT,
    file_size BIGINT,
    row_count INTEGER,
    status VARCHAR(50) DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    completed_at TIMESTAMP WITH TIME ZONE,
    metadata JSONB DEFAULT '{}'::jsonb
);

CREATE TABLE IF NOT EXISTS dnc_suppression (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    phone_number VARCHAR(20) NOT NULL,
    email_address VARCHAR(255),
    suppression_type VARCHAR(50) NOT NULL, -- 'dnc', 'opt_out', 'bounce'
    source VARCHAR(100),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    expires_at TIMESTAMP WITH TIME ZONE,
    metadata JSONB DEFAULT '{}'::jsonb
);

-- Create audit table for compliance
CREATE TABLE IF NOT EXISTS audit.data_access_log (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id VARCHAR(100),
    action VARCHAR(100) NOT NULL,
    resource_type VARCHAR(100),
    resource_id UUID,
    ip_address INET,
    user_agent TEXT,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    metadata JSONB DEFAULT '{}'::jsonb
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_leads_email ON leads(email) WHERE email IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_leads_zip ON leads(zip_code) WHERE zip_code IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_leads_status ON leads(enrichment_status);
CREATE INDEX IF NOT EXISTS idx_leads_updated ON leads(updated_at);

CREATE INDEX IF NOT EXISTS idx_tasks_job_id ON tasks(job_id);
CREATE INDEX IF NOT EXISTS idx_tasks_lead_id ON tasks(lead_id);
CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status);
CREATE INDEX IF NOT EXISTS idx_tasks_priority ON tasks(priority DESC, created_at ASC);

CREATE INDEX IF NOT EXISTS idx_evidences_lead_id ON evidences(lead_id);
CREATE INDEX IF NOT EXISTS idx_evidences_source ON evidences(source);
CREATE INDEX IF NOT EXISTS idx_evidences_captured ON evidences(captured_at);

CREATE INDEX IF NOT EXISTS idx_contacts_lead_id ON contacts(lead_id);
CREATE INDEX IF NOT EXISTS idx_contacts_type ON contacts(contact_type);
CREATE INDEX IF NOT EXISTS idx_contacts_value ON contacts(value);

CREATE INDEX IF NOT EXISTS idx_exports_job_id ON exports(job_id);
CREATE INDEX IF NOT EXISTS idx_exports_type ON exports(export_type);

CREATE INDEX IF NOT EXISTS idx_dnc_phone ON dnc_suppression(phone_number);
CREATE INDEX IF NOT EXISTS idx_dnc_email ON dnc_suppression(email_address) WHERE email_address IS NOT NULL;

-- Create GIN indexes for JSONB fields
CREATE INDEX IF NOT EXISTS idx_leads_metadata_gin ON leads USING GIN (metadata);
CREATE INDEX IF NOT EXISTS idx_evidences_parsed_fields_gin ON evidences USING GIN (parsed_fields);
CREATE INDEX IF NOT EXISTS idx_contacts_metadata_gin ON contacts USING GIN (metadata);

-- Create full-text search index on lead names
CREATE INDEX IF NOT EXISTS idx_leads_names_fts ON leads USING GIN (
    to_tsvector('english', first_name || ' ' || last_name)
);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for updated_at
CREATE TRIGGER update_leads_updated_at BEFORE UPDATE ON leads
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_jobs_updated_at BEFORE UPDATE ON jobs
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_tasks_updated_at BEFORE UPDATE ON tasks
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_contacts_updated_at BEFORE UPDATE ON contacts
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Insert sample data for development
INSERT INTO leads (first_name, last_name, email, zip_code, company, job_title) VALUES
    ('John', 'Doe', 'john.doe@example.com', '10001', 'Tech Corp', 'Software Engineer'),
    ('Jane', 'Smith', 'jane.smith@example.com', '90210', 'Marketing Inc', 'Marketing Manager'),
    ('Bob', 'Johnson', 'bob.johnson@example.com', '33101', 'Sales Co', 'Sales Director')
ON CONFLICT DO NOTHING;

INSERT INTO jobs (name, status, total_leads) VALUES
    ('Sample Enrichment Job', 'completed', 3)
ON CONFLICT DO NOTHING;

-- Grant permissions
GRANT ALL PRIVILEGES ON SCHEMA crokbot TO crokbot;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA crokbot TO crokbot;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA crokbot TO crokbot;
GRANT ALL PRIVILEGES ON SCHEMA audit TO crokbot;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA audit TO crokbot;

-- Set default privileges for future objects
ALTER DEFAULT PRIVILEGES IN SCHEMA crokbot GRANT ALL ON TABLES TO crokbot;
ALTER DEFAULT PRIVILEGES IN SCHEMA crokbot GRANT ALL ON SEQUENCES TO crokbot;
ALTER DEFAULT PRIVILEGES IN SCHEMA audit GRANT ALL ON TABLES TO crokbot;
ALTER DEFAULT PRIVILEGES IN SCHEMA audit GRANT ALL ON SEQUENCES TO crokbot;
