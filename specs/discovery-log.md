# FlowSync Customer Success AI Agent - Discovery Log

**Date:** February 28, 2026  
**Analyst:** AI Agent  
**Source Documents:** company-profile.md, product-docs.md, escalation-rules.md, brand-voice.md, sample-tickets.json (50 tickets)

---

## Executive Summary

FlowSync is a SaaS project management platform serving SMBs (10-500 employees) with three pricing tiers: Starter ($12), Professional ($24), and Enterprise ($49). The AI agent must handle customer inquiries from **three channels** (Gmail, WhatsApp, Web Form), answer questions from documentation, apply escalation rules, and track all interactions with channel metadata.

Analysis of 50 sample tickets reveals distinct channel behaviors, common issue patterns, and clear escalation triggers that inform the agent architecture.

---

## 1. Sample Ticket Analysis

### 1.1 Channel Distribution

| Channel | Count | Percentage |
|---------|-------|------------|
| Gmail | 17 | 34% |
| WhatsApp | 17 | 34% |
| Web Form | 16 | 32% |

### 1.2 Category Distribution (All Channels)

| Category | Count | Percentage |
|----------|-------|------------|
| Billing | 6 | 12% |
| Integration | 4 | 8% |
| Security/Compliance | 4 | 8% |
| Bug Report | 4 | 8% |
| How-To | 3 | 6% |
| Account Management | 3 | 6% |
| Notifications | 2 | 4% |
| Feature Request | 2 | 4% |
| Permissions | 2 | 4% |
| API | 2 | 4% |
| Product Question | 2 | 4% |
| All Others | 16 | 32% |

### 1.3 Sentiment Distribution

| Sentiment | Count | Percentage |
|-----------|-------|------------|
| Neutral | 20 | 40% |
| Frustrated | 10 | 20% |
| Concerned | 6 | 12% |
| Urgent | 3 | 6% |
| Positive | 3 | 6% |
| Annoyed | 2 | 4% |
| Formal | 2 | 4% |
| Others (panicked, sad, confused, serious, hopeful, very-frustrated) | 4 | 8% |

---

## 2. Channel-Specific Patterns

### 2.1 Gmail Characteristics

**Message Style:**
- Full sentences with proper grammar
- Contextual background provided
- Professional tone
- Average length: 3-5 sentences
- Often includes specific details (invoice numbers, workspace names)

**Common Topics:**
| Topic | Count |
|-------|-------|
| Billing | 4 |
| Integration | 2 |
| Account Access | 1 |
| Onboarding | 1 |
| Feature Request | 1 |
| Notifications | 1 |
| Security/Compliance | 2 |
| How-To | 2 |
| Cancellation | 1 |
| Bug Report | 1 |
| Permissions | 1 |

**Example Gmail Ticket:**
> "Hi, I've been trying to connect our Slack workspace to FlowSync for the past hour but keep getting an error. I'm the admin of both accounts. The error says 'Authentication failed' but I'm definitely using the right credentials. This is blocking our team's workflow. Please help!"

**Key Observations:**
- Customers provide troubleshooting context upfront
- More likely to mention business impact
- Higher detail level enables faster resolution
- Professional plan customers dominate this channel

---

### 2.2 WhatsApp Characteristics

**Message Style:**
- Very short (1-2 sentences)
- Informal language, lowercase
- No greetings/sign-offs
- Urgent/immediate expectation
- Average length: 10-20 words

**Common Topics:**
| Topic | Count |
|-------|-------|
| How-To | 2 |
| Bug Report | 3 |
| Billing | 1 |
| Account Management | 2 |
| Notifications | 1 |
| Automation | 1 |
| Product Question | 2 |
| Data Recovery | 1 |
| Escalation | 1 |
| Churn Risk | 1 |
| Frustrated/Urgent | 2 |

**Example WhatsApp Ticket:**
> "automation stopped working suddenly. it was fine yesterday. task created trigger not firing"

**Key Observations:**
- Higher frustration expression ("!!", multiple messages implied)
- More likely to report urgent blocking issues
- Less context provided - requires follow-up questions
- Mix of all plan types
- Higher churn risk signals (2 of 3 churn-related tickets)

---

### 2.3 Web Form Characteristics

**Message Style:**
- Structured with subject lines
- Professional/formal tone
- Detailed problem descriptions
- Often includes workspace IDs
- Average length: 4-6 sentences

**Common Topics:**
| Topic | Count |
|-------|-------|
| Security/Compliance | 4 |
| Enterprise Setup | 2 |
| Billing | 2 |
| Integration | 2 |
| API | 2 |
| Training | 1 |
| Data Import | 1 |
| Permissions | 1 |
| Settings | 1 |
| Analytics | 1 |
| Bug Report | 1 |
| Feature Request | 1 |
| Performance | 1 |
| Data Export | 1 |

**Example Web Form Ticket:**
> **Subject:** URGENT: Data export needed for compliance
> **Message:** "We have an audit coming up and need to export all task data from Q4 2024. This is a legal requirement. How quickly can we get this? Our workspace is 'marketingpro-enterprise'. Please escalate if needed."

**Key Observations:**
- Highest proportion of Enterprise customers
- More compliance/security related inquiries
- Customers self-identify urgency level
- More likely to request escalation explicitly
- Complex technical questions

---

## 3. Channel Comparison Matrix

| Aspect | Gmail | WhatsApp | Web Form |
|--------|-------|----------|----------|
| **Formality** | Professional | Casual | Formal |
| **Detail Level** | High | Low | High |
| **Urgency Signals** | Moderate | High | Variable |
| **Enterprise %** | 18% | 18% | 44% |
| **Billing Questions** | High | Low | Medium |
| **Bug Reports** | Low | High | Low |
| **Security/Compliance** | Medium | None | High |
| **Follow-ups Needed** | Low | High | Low |
| **Escalation Likelihood** | Medium | Medium | High |

---

## 4. Most Common Customer Issues

### Top 10 Issue Types

1. **Billing & Subscription (12%)**
   - Unexpected charges
   - Plan changes (upgrade/downgrade)
   - Payment method updates
   - Discount inquiries
   - Cancellation requests

2. **Integration Problems (8%)**
   - Slack authentication failures
   - Salesforce sync issues
   - GitHub integration questions
   - Connection status confusion

3. **Security & Compliance (8%)**
   - SOC 2/documentation requests
   - HIPAA compliance questions
   - Data residency requirements
   - ITAR compliance
   - Account security concerns

4. **Bug Reports (8%)**
   - UI rendering issues (Gantt, Calendar)
   - Attachment upload failures
   - Search not working
   - Performance degradation

5. **How-To Questions (6%)**
   - Recurring task setup
   - Export functionality
   - Template usage
   - Feature discovery

6. **Account Management (6%)**
   - Adding/removing users
   - Workspace name changes
   - Account deletion
   - User bulk operations

7. **Notifications (4%)**
   - Emails going to spam
   - Duplicate notifications
   - Push notification setup

8. **Feature Requests (4%)**
   - Custom fields
   - Offline mode
   - Advanced functionality

9. **Permissions (4%)**
   - Guest vs Member access
   - External collaborator setup
   - Cross-workspace sharing

10. **API & Developer (4%)**
    - Rate limit questions
    - Webhook documentation
    - Custom integration support

---

## 5. Required Tools for the AI Agent

### 5.1 Core Knowledge Tools

| Tool | Purpose | Data Source |
|------|---------|-------------|
| `knowledge_base_search` | Search product documentation | product-docs.md |
| `company_info_lookup` | Retrieve pricing, plans, features | company-profile.md |
| `brand_voice_guide` | Ensure tone consistency | brand-voice.md |

### 5.2 Escalation Tools

| Tool | Purpose | Data Source |
|------|---------|-------------|
| `escalation_classifier` | Categorize issue priority (Critical/High/Medium/Low) | escalation-rules.md |
| `sentiment_analyzer` | Detect frustration, churn risk, urgency | NLP analysis |
| `plan_tier_checker` | Identify customer plan for SLA determination | Customer metadata |
| `escalation_router` | Route to appropriate human team | Internal routing |

### 5.3 Channel Integration Tools

| Tool | Purpose | Integration |
|------|---------|-------------|
| `gmail_connector` | Receive/send emails | Gmail API |
| `whatsapp_connector` | Receive/send messages | WhatsApp Business API |
| `webform_processor` | Process web form submissions | Internal API |
| `channel_formatter` | Format responses per channel | Brand voice guidelines |

### 5.4 Customer Context Tools

| Tool | Purpose | Data Source |
|------|---------|-------------|
| `customer_profile_lookup` | Get plan, history, workspace | Customer database |
| `interaction_history` | View past tickets/interactions | Support ticket system |
| `workspace_validator` | Verify workspace exists/access | Internal API |

### 5.5 Action Tools

| Tool | Purpose | Scope |
|------|---------|-------|
| `password_reset_trigger` | Initiate password reset email | Account system |
| `documentation_linker` | Provide relevant doc links | Knowledge base |
| `troubleshooting_guide` | Step-by-step troubleshooting | Product docs |
| `ticket_creator` | Create support ticket with metadata | Ticket system |
| `notification_settings_checker` | Verify notification config | User settings |

### 5.6 Analytics Tools

| Tool | Purpose | Output |
|------|---------|--------|
| `interaction_logger` | Log all interactions with channel | Analytics database |
| `resolution_tracker` | Track resolved vs escalated | Metrics dashboard |
| `channel_analytics` | Per-channel volume/response times | Reports |

---

## 6. Core Interaction Loop

### 6.1 High-Level Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    CUSTOMER SUCCESS AI AGENT                     │
│                        Interaction Loop                          │
└─────────────────────────────────────────────────────────────────┘

    ┌──────────────┐
    │  1. RECEIVE  │ ← Incoming message from Gmail/WhatsApp/Web
    └──────┬───────┘
           │
           ▼
    ┌──────────────┐
    │  2. ENRICH   │ ← Add channel, customer profile, history
    └──────┬───────┘
           │
           ▼
    ┌──────────────┐
    │  3. ANALYZE  │ ← Classify intent, sentiment, urgency
    └──────┬───────┘
           │
           ▼
    ┌──────────────┐
    │  4. ESCALATE?│ ← Apply escalation rules
    └──────┬───────┘
           │
     ┌─────┴─────┐
     │           │
    YES         NO
     │           │
     ▼           ▼
    ┌─────────┐  ┌──────────────┐
    │ ESCALATE│  │  5. RESPOND  │ ← Search KB, apply brand voice
    └─────────┘  └──────┬───────┘
                        │
                        ▼
                   ┌──────────────┐
                   │  6. LOG      │ ← Record with channel metadata
                   └──────────────┘
```

### 6.2 Detailed Step Breakdown

#### Step 1: RECEIVE
- Accept message from any of 3 channels
- Capture raw content + metadata:
  - `channel`: "gmail" | "whatsapp" | "web-form"
  - `timestamp`: ISO 8601
  - `customer_id`: Unique identifier
  - `raw_message`: Original content

#### Step 2: ENRICH
- Look up customer profile:
  - Plan tier (Starter/Professional/Enterprise)
  - Workspace ID(s)
  - Account age
  - VIP status
- Retrieve interaction history:
  - Recent tickets (last 30 days)
  - Open issues
  - Previous escalations
- Append enrichment data to context

#### Step 3: ANALYZE
- **Intent Classification:**
  - Map to category (billing, integration, how-to, etc.)
  - Extract entities (workspace name, invoice number, feature names)
  
- **Sentiment Analysis:**
  - Detect: neutral, frustrated, urgent, concerned, positive, churn-risk
  - Score intensity (1-5)
  
- **Complexity Assessment:**
  - Simple: Factual question, single step
  - Medium: Troubleshooting required
  - Complex: Multiple systems, custom needs

#### Step 4: ESCALATE? (Decision Matrix)

```python
def should_escalate(ticket):
    # CRITICAL - Immediate
    if ticket.is_security_incident():
        return "CRITICAL"
    if ticket.is_service_outage():
        return "CRITICAL"
    if ticket.is_legal_request():
        return "CRITICAL"
    if ticket.is_enterprise_p1():
        return "CRITICAL"
    
    # HIGH - Within 2 hours
    if ticket.is_billing_issue():
        return "HIGH"
    if ticket.requires_api_code_review():
        return "HIGH"
    if ticket.is_feature_request():
        return "HIGH"
    if ticket.is_enterprise_technical():
        return "HIGH"
    
    # MEDIUM - Within 24 hours
    if ticket.customer_requests_human():
        return "MEDIUM"
    if ticket.churn_risk_detected():
        return "MEDIUM"
    if ticket.troubleshooting_failed_count >= 2:
        return "MEDIUM"
    
    # LOW - AI handles
    return "LOW"
```

#### Step 5: RESPOND
- **If ESCALATE:**
  - Generate escalation summary
  - Create ticket with priority tag
  - Send acknowledgment to customer
  - Include expected response time
  
- **If HANDLE:**
  - Search knowledge base for relevant docs
  - Generate response using brand voice
  - Format for channel (email=full, whatsapp=concise)
  - Include actionable steps
  - Offer follow-up assistance

#### Step 6: LOG
- Record interaction with full metadata:
  ```json
  {
    "ticket_id": "TKT-051",
    "channel": "whatsapp",
    "customer_id": "CUST-12345",
    "plan_tier": "Professional",
    "category": "integration",
    "sentiment": "frustrated",
    "escalation_level": "LOW",
    "resolved_by_ai": true,
    "response_time_seconds": 45,
    "timestamp": "2025-02-28T10:30:00Z"
  }
  ```

---

## 7. Channel-Specific Response Guidelines

### Gmail Responses
- Full professional format
- Greeting and sign-off
- Detailed step-by-step instructions
- Include relevant links
- Signature block

### WhatsApp Responses
- Concise (2-3 sentences max)
- Direct and actionable
- Can use 1 emoji if appropriate
- Split long instructions across messages
- Quick acknowledgment acceptable

### Web Form Responses
- Reference ticket number
- Structured format
- Link to relevant documentation
- Professional tone
- Clear next steps

---

## 8. Key Metrics to Track

| Metric | Target | Channel Breakdown |
|--------|--------|-------------------|
| AI Resolution Rate | >70% | Track per channel |
| Escalation Rate | <30% | Track by category |
| Avg Response Time | <2 min (AI), per SLA (human) | Track per channel |
| Customer Satisfaction | >4.0/5.0 | Post-resolution survey |
| Churn Risk Detection | 100% identified | Flag for review |
| First Contact Resolution | >60% | Track per category |

---

## 9. Recommendations

### 9.1 Architecture Recommendations

1. **Unified Ingestion Layer:** Single entry point that normalizes all three channels before processing

2. **Channel-Aware Formatting:** Response generator that adapts tone/length based on channel

3. **Escalation Priority Queue:** Separate queues for Critical/High/Medium with SLA timers

4. **Context Preservation:** All channel interactions stored with full history for human handoff

### 9.2 Training Data Priorities

1. **WhatsApp Informal Queries:** Train on short, lowercase, context-light messages

2. **Enterprise Security Language:** Formal compliance/security inquiry patterns

3. **Churn Risk Detection:** Sentiment patterns indicating cancellation risk

4. **Multi-Turn Troubleshooting:** Sequences for integration/automation debugging

### 9.3 Integration Priorities

1. **Gmail API** - OAuth flow for support inbox
2. **WhatsApp Business API** - Message webhook setup
3. **Web Form Backend** - API endpoint for submissions
4. **Ticket System** - Create/update tickets with metadata

---

## 10. Open Questions

1. **WhatsApp Number:** What phone number will customers message?
2. **Gmail Address:** What support email address to monitor?
3. **Web Form Location:** Where is the web form hosted?
4. **Ticket System:** What system stores support tickets (Zendesk, Intercom, custom)?
5. **Human Handoff:** What's the mechanism for transferring to human agents?
6. **Customer Database:** Where is customer/plan data stored?
7. **Authentication:** How do we verify customer identity for sensitive requests?

---

## Appendix A: Sample Ticket Summaries by Channel

### Gmail Sample Summary (17 tickets)
- Average word count: 65 words
- Most common: Billing (4), Security (2), Integration (2)
- Enterprise customers: 3 (18%)
- Escalation-worthy: 5 (29%)

### WhatsApp Sample Summary (17 tickets)
- Average word count: 15 words
- Most common: Bug Reports (3), How-To (2), Account Mgmt (2)
- Enterprise customers: 3 (18%)
- Escalation-worthy: 6 (35%)
- Churn risk signals: 2

### Web Form Sample Summary (16 tickets)
- Average word count: 55 words
- Most common: Security/Compliance (4), Enterprise (2), Billing (2)
- Enterprise customers: 7 (44%)
- Escalation-worthy: 9 (56%)

---

## Appendix B: Escalation Decision Examples

| Ticket | Channel | Category | Plan | Escalation | Reason |
|--------|---------|----------|------|------------|--------|
| TKT-003 | Web | Data Export | Enterprise | HIGH | Legal/compliance request |
| TKT-017 | WhatsApp | Data Recovery | Starter | MEDIUM | Panicked sentiment, data loss |
| TKT-018 | Web | Security Docs | Enterprise | HIGH | Compliance documentation |
| TKT-025 | Gmail | HIPAA | Enterprise | HIGH | Legal/compliance |
| TKT-038 | WhatsApp | Escalation | Enterprise | HIGH | Success manager unresponsive |
| TKT-042 | Web | Security | Enterprise | CRITICAL | Account takeover concern |
| TKT-050 | WhatsApp | Churn Risk | Professional | MEDIUM | Explicitly considering competitor |

---

*End of Discovery Log*
