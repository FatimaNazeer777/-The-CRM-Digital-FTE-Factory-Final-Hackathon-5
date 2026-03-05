-- =============================================================================
-- FlowSync Customer Success Agent - Production Database Schema
-- PostgreSQL with pgvector extension
-- =============================================================================

-- Enable pgvector extension for embeddings (used in knowledge base search)
-- Note: Install pgvector first with: CREATE EXTENSION IF NOT EXISTS vector;
-- If not available, embedding column will be TEXT type as fallback
DO $$ 
BEGIN 
    BEGIN
        CREATE EXTENSION vector;
    EXCEPTION WHEN OTHERS THEN
        RAISE NOTICE 'pgvector not available, embedding column will use TEXT type';
    END;
END $$;

-- =============================================================================
-- TABLE 1: customers
-- Core customer profile table
-- =============================================================================
CREATE TABLE IF NOT EXISTS customers (
    customer_id VARCHAR(255) PRIMARY KEY,
    email VARCHAR(255) UNIQUE,
    phone VARCHAR(50),
    name VARCHAR(255),
    plan VARCHAR(50) DEFAULT 'starter',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    total_interactions INTEGER DEFAULT 0,
    escalation_count INTEGER DEFAULT 0,
    last_contacted TIMESTAMP
);

-- =============================================================================
-- TABLE 2: customer_identifiers
-- Cross-channel customer identification (email, phone, whatsapp_id)
-- =============================================================================
CREATE TABLE IF NOT EXISTS customer_identifiers (
    id SERIAL PRIMARY KEY,
    customer_id VARCHAR(255) REFERENCES customers(customer_id) ON DELETE CASCADE,
    identifier_type VARCHAR(50) NOT NULL, -- 'email', 'phone', 'whatsapp_id'
    identifier_value VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(identifier_type, identifier_value)
);

-- =============================================================================
-- TABLE 3: conversations
-- Conversation sessions across all channels
-- =============================================================================
CREATE TABLE IF NOT EXISTS conversations (
    conversation_id VARCHAR(255) PRIMARY KEY,
    customer_id VARCHAR(255) REFERENCES customers(customer_id) ON DELETE CASCADE,
    channel VARCHAR(50) NOT NULL, -- 'email', 'whatsapp', 'web_form'
    status VARCHAR(50) DEFAULT 'open', -- 'open', 'pending', 'closed'
    resolution_status VARCHAR(50) DEFAULT 'open', -- 'open', 'solved', 'escalated'
    escalated BOOLEAN DEFAULT FALSE,
    escalation_reason TEXT,
    sentiment_score FLOAT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    closed_at TIMESTAMP
);

-- =============================================================================
-- TABLE 4: messages
-- Individual messages within conversations
-- =============================================================================
CREATE TABLE IF NOT EXISTS messages (
    message_id SERIAL PRIMARY KEY,
    conversation_id VARCHAR(255) REFERENCES conversations(conversation_id) ON DELETE CASCADE,
    role VARCHAR(50) NOT NULL, -- 'user', 'assistant', 'system'
    content TEXT NOT NULL,
    sentiment VARCHAR(50), -- 'positive', 'neutral', 'concerned', 'frustrated', 'angry'
    topics JSONB DEFAULT '[]'::jsonb,
    channel VARCHAR(50),
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP DEFAULT NOW()
);

-- =============================================================================
-- TABLE 5: tickets
-- Support tickets with full lifecycle tracking
-- =============================================================================
CREATE TABLE IF NOT EXISTS tickets (
    ticket_id VARCHAR(255) PRIMARY KEY,
    customer_id VARCHAR(255) REFERENCES customers(customer_id) ON DELETE CASCADE,
    conversation_id VARCHAR(255) REFERENCES conversations(conversation_id) ON DELETE SET NULL,
    subject VARCHAR(500),
    issue TEXT NOT NULL,
    priority VARCHAR(50) DEFAULT 'low', -- 'low', 'medium', 'high', 'critical'
    channel VARCHAR(50) NOT NULL,
    status VARCHAR(50) DEFAULT 'open', -- 'open', 'in_progress', 'pending_customer', 'resolved', 'escalated'
    escalated BOOLEAN DEFAULT FALSE,
    escalation_reason TEXT,
    assigned_to VARCHAR(255),
    resolved_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- =============================================================================
-- TABLE 6: knowledge_base
-- Product documentation with vector embeddings for semantic search
-- =============================================================================
CREATE TABLE IF NOT EXISTS knowledge_base (
    kb_id SERIAL PRIMARY KEY,
    title VARCHAR(500) NOT NULL,
    content TEXT NOT NULL,
    category VARCHAR(100),
    tags JSONB DEFAULT '[]'::jsonb,
    embedding TEXT, -- pgvector embedding for semantic search (TEXT fallback if pgvector unavailable)
    view_count INTEGER DEFAULT 0,
    helpful_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- =============================================================================
-- TABLE 7: channel_configs
-- Channel-specific configuration for email, WhatsApp, web form
-- =============================================================================
CREATE TABLE IF NOT EXISTS channel_configs (
    config_id SERIAL PRIMARY KEY,
    channel VARCHAR(50) UNIQUE NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    max_response_length INTEGER,
    response_format VARCHAR(50),
    webhook_url VARCHAR(500),
    api_credentials JSONB DEFAULT '{}'::jsonb,
    settings JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- =============================================================================
-- TABLE 8: agent_metrics
-- Performance metrics for monitoring and analytics
-- =============================================================================
CREATE TABLE IF NOT EXISTS agent_metrics (
    metric_id SERIAL PRIMARY KEY,
    channel VARCHAR(50),
    metric_type VARCHAR(100) NOT NULL, -- 'response_time', 'resolution_rate', 'escalation_rate', 'sentiment_score'
    metric_value FLOAT NOT NULL,
    conversation_id VARCHAR(255),
    ticket_id VARCHAR(255),
    metadata JSONB DEFAULT '{}'::jsonb,
    recorded_at TIMESTAMP DEFAULT NOW()
);

-- =============================================================================
-- INDEXES
-- Optimize query performance for common access patterns
-- =============================================================================

-- Customers indexes
CREATE INDEX IF NOT EXISTS idx_customers_email ON customers(email);
CREATE INDEX IF NOT EXISTS idx_customers_phone ON customers(phone);
CREATE INDEX IF NOT EXISTS idx_customers_plan ON customers(plan);

-- Customer identifiers indexes
CREATE INDEX IF NOT EXISTS idx_customer_identifiers_customer ON customer_identifiers(customer_id);
CREATE INDEX IF NOT EXISTS idx_customer_identifiers_value ON customer_identifiers(identifier_value);

-- Conversations indexes
CREATE INDEX IF NOT EXISTS idx_conversations_customer ON conversations(customer_id);
CREATE INDEX IF NOT EXISTS idx_conversations_channel ON conversations(channel);
CREATE INDEX IF NOT EXISTS idx_conversations_status ON conversations(status);
CREATE INDEX IF NOT EXISTS idx_conversations_resolution ON conversations(resolution_status);
CREATE INDEX IF NOT EXISTS idx_conversations_created ON conversations(created_at);

-- Messages indexes
CREATE INDEX IF NOT EXISTS idx_messages_conversation ON messages(conversation_id);
CREATE INDEX IF NOT EXISTS idx_messages_created ON messages(created_at);
CREATE INDEX IF NOT EXISTS idx_messages_role ON messages(role);
CREATE INDEX IF NOT EXISTS idx_messages_sentiment ON messages(sentiment);

-- Tickets indexes
CREATE INDEX IF NOT EXISTS idx_tickets_customer ON tickets(customer_id);
CREATE INDEX IF NOT EXISTS idx_tickets_status ON tickets(status);
CREATE INDEX IF NOT EXISTS idx_tickets_priority ON tickets(priority);
CREATE INDEX IF NOT EXISTS idx_tickets_conversation ON tickets(conversation_id);
CREATE INDEX IF NOT EXISTS idx_tickets_assigned ON tickets(assigned_to);
CREATE INDEX IF NOT EXISTS idx_tickets_created ON tickets(created_at);

-- Knowledge base indexes
CREATE INDEX IF NOT EXISTS idx_knowledge_base_category ON knowledge_base(category);
CREATE INDEX IF NOT EXISTS idx_knowledge_base_tags ON knowledge_base USING GIN(tags);
-- Note: embedding index requires pgvector: 
-- CREATE INDEX IF NOT EXISTS idx_knowledge_base_embedding ON knowledge_base USING ivfflat(embedding vector_cosine_ops) WITH (lists = 100);

-- Channel configs indexes
CREATE INDEX IF NOT EXISTS idx_channel_configs_channel ON channel_configs(channel);
CREATE INDEX IF NOT EXISTS idx_channel_configs_active ON channel_configs(is_active);

-- Agent metrics indexes
CREATE INDEX IF NOT EXISTS idx_agent_metrics_type ON agent_metrics(metric_type);
CREATE INDEX IF NOT EXISTS idx_agent_metrics_recorded ON agent_metrics(recorded_at);
CREATE INDEX IF NOT EXISTS idx_agent_metrics_channel ON agent_metrics(channel);
CREATE INDEX IF NOT EXISTS idx_agent_metrics_conversation ON agent_metrics(conversation_id);
CREATE INDEX IF NOT EXISTS idx_agent_metrics_ticket ON agent_metrics(ticket_id);

-- =============================================================================
-- TRIGGERS
-- Auto-update timestamps and counters
-- =============================================================================

-- Function to auto-update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger for customers table
CREATE TRIGGER trigger_customers_updated_at
    BEFORE UPDATE ON customers
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Trigger for conversations table
CREATE TRIGGER trigger_conversations_updated_at
    BEFORE UPDATE ON conversations
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Trigger for tickets table
CREATE TRIGGER trigger_tickets_updated_at
    BEFORE UPDATE ON tickets
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Trigger for channel_configs table
CREATE TRIGGER trigger_channel_configs_updated_at
    BEFORE UPDATE ON channel_configs
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Trigger for knowledge_base table
CREATE TRIGGER trigger_knowledge_base_updated_at
    BEFORE UPDATE ON knowledge_base
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Function to increment customer interaction count
CREATE OR REPLACE FUNCTION increment_customer_interactions()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE customers 
    SET total_interactions = total_interactions + 1,
        last_contacted = NOW()
    WHERE customer_id = NEW.customer_id;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger for new conversations
CREATE TRIGGER trigger_increment_on_conversation
    AFTER INSERT ON conversations
    FOR EACH ROW
    EXECUTE FUNCTION increment_customer_interactions();

-- =============================================================================
-- DEFAULT DATA: Channel Configurations
-- Pre-populate channel configs for email, WhatsApp, web form
-- =============================================================================

INSERT INTO channel_configs (channel, is_active, max_response_length, response_format, settings)
VALUES 
    ('email', TRUE, 500, 'formal', '{
        "requires_greeting": true,
        "requires_signature": true,
        "greeting_template": "Dear {name},",
        "signature_template": "Best regards,\nFlowSync Support Team",
        "allow_html": false,
        "max_attachments": 5
    }'::jsonb),
    ('whatsapp', TRUE, 300, 'casual', '{
        "requires_greeting": false,
        "requires_signature": false,
        "greeting_template": "Hi {name}!",
        "signature_template": "",
        "allow_emoji": true,
        "max_emoji": 1
    }'::jsonb),
    ('web_form', TRUE, 300, 'semi-formal', '{
        "requires_greeting": true,
        "requires_signature": false,
        "greeting_template": "Hello {name},",
        "signature_template": "",
        "include_ticket_ref": true,
        "min_words": 100
    }'::jsonb)
ON CONFLICT (channel) DO NOTHING;

-- =============================================================================
-- DEFAULT DATA: Sample Knowledge Base Entries
-- Pre-populate with FlowSync product documentation excerpts
-- =============================================================================

INSERT INTO knowledge_base (title, content, category, tags)
VALUES 
    ('Password Reset Guide', 
     'To reset your FlowSync password: 1) Go to flowsync.io/login, 2) Click "Forgot Password", 3) Enter your email address, 4) Check your inbox for the reset link (may take 5 minutes), 5) If not in inbox, check spam folder, 6) Click the reset link and create a new password. The reset link expires after 24 hours.',
     'account',
     '["password", "reset", "login", "access", "authentication"]'::jsonb),
    
    ('Slack Integration Setup',
     'To connect Slack to FlowSync: 1) Navigate to Settings > Integrations, 2) Find Slack in the list, 3) Click "Connect", 4) Authorize FlowSync in the Slack popup, 5) Select which Slack channels to receive notifications in, 6) Configure notification preferences. You can create tasks directly from Slack messages using the /flowsync command.',
     'integrations',
     '["slack", "integration", "notifications", "connect"]'::jsonb),
    
    ('Creating Recurring Tasks',
     'To set up a recurring task: 1) Create a new task or open an existing one, 2) Click the calendar icon next to the due date, 3) Select "Repeat", 4) Choose frequency: daily, weekly, monthly, or custom, 5) For custom, specify the pattern (e.g., every 2 weeks on Monday), 6) Set an end date if needed, 7) Click Save. Recurring tasks generate new instances automatically.',
     'tasks',
     '["recurring", "repeat", "tasks", "automation", "schedule"]'::jsonb),
    
    ('Plan Comparison',
     'FlowSync offers three plans: Starter ($12/user/month) includes up to 10 users, 5 projects, basic integrations, email support. Professional ($24/user/month) includes up to 50 users, unlimited projects, advanced automations, priority support. Enterprise ($49/user/month) includes unlimited users, SSO, custom integrations, dedicated success manager, SLA.',
     'billing',
     '["pricing", "plans", "starter", "professional", "enterprise", "billing"]'::jsonb),
    
    ('Team Member Permissions',
     'FlowSync has four role types: Admin can manage all settings, billing, and members. Member can create projects, invite guests, access automations. Guest has limited access to specific projects only. Viewer can only view assigned projects. To change roles: Settings > Team > Select member > Change role. Only Admins can change roles.',
     'permissions',
     '["permissions", "roles", "admin", "member", "guest", "team"]'::jsonb)
ON CONFLICT DO NOTHING;

-- =============================================================================
-- VIEWS
-- Useful queries for common reporting needs
-- =============================================================================

-- View: Customer conversation summary
CREATE OR REPLACE VIEW customer_summary AS
SELECT 
    c.customer_id,
    c.email,
    c.name,
    c.plan,
    c.total_interactions,
    c.escalation_count,
    c.last_contacted,
    COUNT(DISTINCT conv.conversation_id) as total_conversations,
    COUNT(DISTINCT t.ticket_id) as total_tickets,
    COUNT(DISTINCT CASE WHEN t.escalated THEN t.ticket_id END) as escalated_tickets
FROM customers c
LEFT JOIN conversations conv ON c.customer_id = conv.customer_id
LEFT JOIN tickets t ON c.customer_id = t.customer_id
GROUP BY c.customer_id, c.email, c.name, c.plan, c.total_interactions, c.escalation_count, c.last_contacted;

-- View: Channel performance metrics
CREATE OR REPLACE VIEW channel_performance AS
SELECT 
    channel,
    COUNT(*) as total_conversations,
    COUNT(DISTINCT customer_id) as unique_customers,
    AVG(EXTRACT(EPOCH FROM (updated_at - created_at))) as avg_resolution_seconds,
    COUNT(CASE WHEN escalated THEN 1 END) as escalated_count,
    COUNT(CASE WHEN resolution_status = 'solved' THEN 1 END) as solved_count
FROM conversations
GROUP BY channel;

-- View: Recent escalations
CREATE OR REPLACE VIEW recent_escalations AS
SELECT 
    t.ticket_id,
    t.customer_id,
    c.email as customer_email,
    t.subject,
    t.priority,
    t.channel,
    t.escalation_reason,
    t.assigned_to,
    t.created_at
FROM tickets t
JOIN customers c ON t.customer_id = c.customer_id
WHERE t.escalated = TRUE
ORDER BY t.created_at DESC
LIMIT 100;

-- =============================================================================
-- COMMENTS
-- Document table purposes for developers
-- =============================================================================

COMMENT ON TABLE customers IS 'Core customer profiles with contact info and plan details';
COMMENT ON TABLE customer_identifiers IS 'Cross-channel customer identification mapping';
COMMENT ON TABLE conversations IS 'Conversation sessions across all communication channels';
COMMENT ON TABLE messages IS 'Individual messages within conversations with sentiment tracking';
COMMENT ON TABLE tickets IS 'Support tickets with full lifecycle and assignment tracking';
COMMENT ON TABLE knowledge_base IS 'Product documentation with vector embeddings for semantic search';
COMMENT ON TABLE channel_configs IS 'Channel-specific configuration for response formatting';
COMMENT ON TABLE agent_metrics IS 'Performance metrics for monitoring and analytics';

COMMENT ON COLUMN conversations.sentiment_score IS 'Average sentiment score across all messages in conversation (-1 to 1)';
COMMENT ON COLUMN messages.topics IS 'Array of detected topics from message content';
COMMENT ON COLUMN messages.metadata IS 'Additional message metadata (reactions, edits, etc.)';
COMMENT ON COLUMN knowledge_base.embedding IS '768-dimensional vector embedding for semantic search';

-- =============================================================================
-- SCHEMA VERSION
-- Track schema version for migration management
-- =============================================================================

CREATE TABLE IF NOT EXISTS schema_version (
    version INTEGER PRIMARY KEY,
    applied_at TIMESTAMP DEFAULT NOW(),
    description TEXT
);

INSERT INTO schema_version (version, description)
VALUES (1, 'Initial production schema with 8 tables, indexes, triggers, and default data')
ON CONFLICT (version) DO NOTHING;

-- =============================================================================
-- END OF SCHEMA
-- =============================================================================
