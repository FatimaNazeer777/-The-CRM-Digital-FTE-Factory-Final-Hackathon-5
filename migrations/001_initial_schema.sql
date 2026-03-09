-- ============================================================================
-- FlowSync Customer Success FTE - Database Schema
-- PostgreSQL Migration Script
-- ============================================================================

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================================================
-- ENUM TYPES
-- ============================================================================

DO $$ BEGIN
    CREATE TYPE ticket_status AS ENUM (
        'open',
        'in_progress',
        'waiting_customer',
        'resolved',
        'closed',
        'escalated'
    );
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE channel_type AS ENUM (
        'webform',
        'gmail',
        'whatsapp'
    );
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE sentiment_type AS ENUM (
        'positive',
        'neutral',
        'negative',
        'urgent'
    );
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

-- ============================================================================
-- TABLE: customers
-- ============================================================================
CREATE TABLE IF NOT EXISTS customers (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    phone VARCHAR(50),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE,
    is_vip BOOLEAN DEFAULT FALSE,
    total_tickets INTEGER DEFAULT 0,
    metadata_json JSONB DEFAULT '{}'
);

CREATE INDEX IF NOT EXISTS idx_customers_email ON customers(email);
CREATE INDEX IF NOT EXISTS idx_customers_created_at ON customers(created_at);

-- ============================================================================
-- TABLE: tickets
-- ============================================================================
CREATE TABLE IF NOT EXISTS tickets (
    id SERIAL PRIMARY KEY,
    ticket_id VARCHAR(50) UNIQUE NOT NULL,
    channel channel_type NOT NULL,
    customer_id INTEGER REFERENCES customers(id) ON DELETE CASCADE,
    customer_email VARCHAR(255) NOT NULL,
    customer_name VARCHAR(255) NOT NULL,
    subject VARCHAR(500) NOT NULL,
    message TEXT NOT NULL,
    status ticket_status DEFAULT 'open',
    priority VARCHAR(20) DEFAULT 'normal',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE,
    resolved_at TIMESTAMP WITH TIME ZONE,
    assigned_to VARCHAR(255),
    thread_id VARCHAR(255),
    metadata_json JSONB DEFAULT '{}'
);

CREATE INDEX IF NOT EXISTS idx_tickets_ticket_id ON tickets(ticket_id);
CREATE INDEX IF NOT EXISTS idx_tickets_customer_id ON tickets(customer_id);
CREATE INDEX IF NOT EXISTS idx_tickets_status ON tickets(status);
CREATE INDEX IF NOT EXISTS idx_tickets_channel ON tickets(channel);
CREATE INDEX IF NOT EXISTS idx_tickets_created_at ON tickets(created_at);

-- ============================================================================
-- TABLE: responses
-- ============================================================================
CREATE TABLE IF NOT EXISTS responses (
    id SERIAL PRIMARY KEY,
    ticket_id INTEGER REFERENCES tickets(id) ON DELETE CASCADE,
    response_text TEXT NOT NULL,
    response_type VARCHAR(50) DEFAULT 'ai',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    sentiment_score FLOAT,
    metadata_json JSONB DEFAULT '{}'
);

CREATE INDEX IF NOT EXISTS idx_responses_ticket_id ON responses(ticket_id);
CREATE INDEX IF NOT EXISTS idx_responses_created_at ON responses(created_at);

-- ============================================================================
-- TABLE: channels
-- ============================================================================
CREATE TABLE IF NOT EXISTS channels (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    config JSONB DEFAULT '{}',
    webhook_url VARCHAR(500),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE
);

-- Insert default channels
INSERT INTO channels (name, is_active, config) VALUES
    ('webform', TRUE, '{}'),
    ('gmail', TRUE, '{}'),
    ('whatsapp', TRUE, '{}')
ON CONFLICT (name) DO NOTHING;

-- ============================================================================
-- TABLE: sentiment_analysis
-- ============================================================================
CREATE TABLE IF NOT EXISTS sentiment_analysis (
    id SERIAL PRIMARY KEY,
    ticket_id INTEGER UNIQUE REFERENCES tickets(id) ON DELETE CASCADE,
    sentiment sentiment_type NOT NULL,
    confidence_score FLOAT NOT NULL,
    keywords JSONB DEFAULT '[]',
    urgency_level INTEGER DEFAULT 1,
    analyzed_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    model_used VARCHAR(100)
);

CREATE INDEX IF NOT EXISTS idx_sentiment_ticket_id ON sentiment_analysis(ticket_id);
CREATE INDEX IF NOT EXISTS idx_sentiment_sentiment ON sentiment_analysis(sentiment);

-- ============================================================================
-- TABLE: escalations
-- ============================================================================
CREATE TABLE IF NOT EXISTS escalations (
    id SERIAL PRIMARY KEY,
    ticket_id INTEGER REFERENCES tickets(id) ON DELETE CASCADE,
    reason VARCHAR(500) NOT NULL,
    escalated_by VARCHAR(255) NOT NULL,
    escalated_to VARCHAR(255),
    status VARCHAR(50) DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP WITH TIME ZONE,
    notes TEXT
);

CREATE INDEX IF NOT EXISTS idx_escalations_ticket_id ON escalations(ticket_id);
CREATE INDEX IF NOT EXISTS idx_escalations_status ON escalations(status);

-- ============================================================================
-- TABLE: knowledge_base
-- ============================================================================
CREATE TABLE IF NOT EXISTS knowledge_base (
    id SERIAL PRIMARY KEY,
    title VARCHAR(500) NOT NULL,
    content TEXT NOT NULL,
    category VARCHAR(100),
    tags JSONB DEFAULT '[]',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE,
    usage_count INTEGER DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_knowledge_base_category ON knowledge_base(category);
CREATE INDEX IF NOT EXISTS idx_knowledge_base_is_active ON knowledge_base(is_active);
CREATE INDEX IF NOT EXISTS idx_knowledge_base_tags ON knowledge_base USING GIN(tags);

-- Insert sample knowledge base articles
INSERT INTO knowledge_base (title, content, category, tags) VALUES
    ('Password Reset Guide', 'To reset your password, go to the login page and click "Forgot Password". Enter your email address and we will send you a reset link.', 'Account', '["password", "login", "account"]'),
    ('Billing FAQ', 'For billing inquiries, please check your invoice in the dashboard. You can update payment methods in Settings > Billing.', 'Billing', '["billing", "payment", "invoice"]'),
    ('Getting Started', 'Welcome to FlowSync! Start by creating your first project and inviting team members.', 'General', '["onboarding", "setup", "guide"]')
ON CONFLICT DO NOTHING;

-- ============================================================================
-- TABLE: audit_logs
-- ============================================================================
CREATE TABLE IF NOT EXISTS audit_logs (
    id SERIAL PRIMARY KEY,
    action VARCHAR(100) NOT NULL,
    entity_type VARCHAR(50) NOT NULL,
    entity_id INTEGER,
    user_id VARCHAR(255),
    details JSONB DEFAULT '{}',
    ip_address VARCHAR(50),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_audit_logs_entity ON audit_logs(entity_type, entity_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_created_at ON audit_logs(created_at);
CREATE INDEX IF NOT EXISTS idx_audit_logs_action ON audit_logs(action);

-- ============================================================================
-- TABLE: session_data
-- ============================================================================
CREATE TABLE IF NOT EXISTS session_data (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(255) UNIQUE NOT NULL,
    customer_id INTEGER REFERENCES customers(id) ON DELETE SET NULL,
    channel VARCHAR(50) NOT NULL,
    context JSONB DEFAULT '{}',
    conversation_history JSONB DEFAULT '[]',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP WITH TIME ZONE,
    is_active BOOLEAN DEFAULT TRUE
);

CREATE INDEX IF NOT EXISTS idx_session_data_session_id ON session_data(session_id);
CREATE INDEX IF NOT EXISTS idx_session_data_customer_id ON session_data(customer_id);
CREATE INDEX IF NOT EXISTS idx_session_data_is_active ON session_data(is_active);

-- ============================================================================
-- TRIGGERS
-- ============================================================================

-- Update updated_at timestamp trigger
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_customers_updated_at BEFORE UPDATE ON customers
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_tickets_updated_at BEFORE UPDATE ON tickets
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_channels_updated_at BEFORE UPDATE ON channels
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_knowledge_base_updated_at BEFORE UPDATE ON knowledge_base
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- VIEWS
-- ============================================================================

-- Ticket summary view
CREATE OR REPLACE VIEW ticket_summary AS
SELECT
    t.id,
    t.ticket_id,
    t.channel,
    t.status,
    t.priority,
    t.subject,
    c.name AS customer_name,
    c.email AS customer_email,
    c.is_vip,
    t.created_at,
    t.resolved_at,
    COUNT(r.id) AS response_count,
    e.status AS escalation_status
FROM tickets t
LEFT JOIN customers c ON t.customer_id = c.id
LEFT JOIN responses r ON t.id = r.ticket_id
LEFT JOIN escalations e ON t.id = e.ticket_id
GROUP BY t.id, c.name, c.email, c.is_vip;

-- Channel statistics view
CREATE OR REPLACE VIEW channel_stats AS
SELECT
    channel,
    COUNT(*) AS total_tickets,
    COUNT(CASE WHEN status = 'open' THEN 1 END) AS open_tickets,
    COUNT(CASE WHEN status = 'resolved' THEN 1 END) AS resolved_tickets,
    COUNT(CASE WHEN status = 'escalated' THEN 1 END) AS escalated_tickets,
    AVG(EXTRACT(EPOCH FROM (resolved_at - created_at)) / 3600) AS avg_resolution_hours
FROM tickets
GROUP BY channel;

-- ============================================================================
-- INITIAL DATA
-- ============================================================================

-- Insert default channel configurations
INSERT INTO channels (name, is_active, config) VALUES
    ('webform', TRUE, '{"auto_response": true, "business_hours_only": false}'),
    ('gmail', TRUE, '{"auto_response": true, "threading": true}'),
    ('whatsapp', TRUE, '{"auto_response": true, "button_messages": true}')
ON CONFLICT (name) DO UPDATE SET
    config = EXCLUDED.config,
    updated_at = CURRENT_TIMESTAMP;

-- ============================================================================
-- END OF MIGRATION
-- ============================================================================
