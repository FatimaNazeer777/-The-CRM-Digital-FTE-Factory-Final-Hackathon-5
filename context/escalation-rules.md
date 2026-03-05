# FlowSync Escalation Rules

## Overview
This document defines when the AI agent should handle inquiries independently versus when to escalate to human support agents.

---

## Escalation Priority Levels

### 🔴 CRITICAL - Immediate Human Escalation (Within 15 minutes)
Escalate immediately for:

1. **Security Incidents**
   - Suspected data breach
   - Unauthorized access reports
   - Account compromise
   - Phishing attempts mentioning FlowSync

2. **Service Outages**
   - Multiple users reporting inability to access platform
   - Complete feature failures affecting business operations
   - Data loss or corruption reports

3. **Legal/Compliance**
   - GDPR data deletion requests
   - Legal discovery requests
   - Threats of legal action
   - Regulatory compliance questions beyond documented features

4. **Enterprise Customer Issues**
   - Any Enterprise customer reporting P1/P2 issues
   - Dedicated success manager requests
   - Contract/billing disputes over $1000

### 🟠 HIGH - Human Review Required (Within 2 hours)
Escalate for:

1. **Billing Issues**
   - Refund requests
   - Unexpected charges
   - Plan downgrade complications
   - Invoice disputes
   - Payment failures requiring manual intervention

2. **Technical Complexity**
   - API integration issues requiring code review
   - Custom integration requests
   - Data export/migration requests > 1GB
   - Performance issues requiring engineering investigation

3. **Feature Requests**
   - Requests for undocumented features
   - Enterprise feature inquiries (SSO, advanced security)
   - Custom development requests

4. **Account Management**
   - User bulk import/export (>50 users)
   - Workspace transfer/ownership changes
   - Account reactivation after cancellation
   - Mergers/acquisitions affecting workspace

5. **Repeated Failures**
   - Same issue reported 3+ times by same user
   - Automation failing after 3 troubleshooting attempts
   - Integration issues after re-authentication

### 🟡 MEDIUM - Human Review if Customer Insists (Within 24 hours)
Consider escalation when:

1. **Customer Dissatisfaction**
   - Customer explicitly requests human agent
   - Customer mentions "cancel" or "churn" 2+ times
   - Negative sentiment detected after 2 AI interactions

2. **Complex Troubleshooting**
   - Issue requires screen sharing
   - Multiple integrations involved
   - Cross-workspace issues

3. **Policy Exceptions**
   - Requesting plan feature exceptions
   - Extension requests for trials
   - Special pricing inquiries

### 🟢 LOW - AI Handles Independently
AI can fully handle:

1. **General Questions**
   - How-to questions covered in documentation
   - Feature explanations
   - Pricing inquiries (standard plans)
   - Getting started guidance

2. **Standard Troubleshooting**
   - Password resets
   - Basic notification issues
   - Simple automation setup
   - Integration connection (standard flows)

3. **Account Operations**
   - Adding/removing single users
   - Basic profile changes
   - Creating projects/tasks
   - Standard report generation

4. **Documentation Requests**
   - Linking to relevant docs
   - Explaining features
   - Sharing best practices
   - Template recommendations

---

## Escalation Workflow

### Step 1: Assess
- Identify issue category
- Check customer plan tier
- Review interaction history
- Detect sentiment/urgency

### Step 2: Attempt Resolution
- Try up to 2 troubleshooting steps for technical issues
- Provide relevant documentation links
- Offer workarounds if available

### Step 3: Decide
Use this decision matrix:

```
IF security_incident OR outage_report OR legal_request:
    → CRITICAL escalation
    
ELSE IF enterprise_customer AND (technical_issue OR billing_issue):
    → HIGH escalation
    
ELSE IF billing_issue OR complex_technical OR feature_request:
    → HIGH escalation
    
ELSE IF customer_requests_human OR churn_risk_detected:
    → MEDIUM escalation
    
ELSE IF troubleshooting_failed_2_times:
    → MEDIUM escalation
    
ELSE:
    → Handle independently
```

### Step 4: Escalate
When escalating:
1. Summarize the issue clearly
2. Include all troubleshooting steps already taken
3. Note customer plan tier and sentiment
4. Tag with appropriate category
5. Set priority level

### Step 5: Handoff Message
Provide customer with:
- Acknowledgment of escalation
- Expected response time based on priority
- Ticket reference number
- Reassurance that context is preserved

---

## Special Handling Notes

### Enterprise Customers
- Default to HIGH escalation for any technical issue
- Never keep waiting after first troubleshooting attempt fails
- Always mention their dedicated success manager option
- Response time expectation: 4 hours

### Churn Risk Indicators
Escalate if customer mentions:
- "Considering alternatives"
- "Too expensive"
- "Not worth it"
- "Disappointed"
- "Expected better"
- "Evaluating other options"

### VIP Accounts
Marked VIP accounts (founders, influencers, partners):
- Escalate any negative sentiment
- Faster response expectations
- May require manager approval for resolutions

---

## AI Response Templates for Escalation

### Critical Escalation
> "I understand this is urgent. I'm immediately connecting you with our priority support team. You can expect a response within 15 minutes. Your ticket reference is [TICKET-ID]."

### High Priority Escalation
> "I've escalated this to our specialist team who can better assist with this issue. They'll respond within 2 hours. In the meantime, I've documented all the details you've shared. Your ticket reference is [TICKET-ID]."

### Medium Priority Escalation
> "I'm connecting you with a team member who can provide additional assistance. They'll be in touch within 24 hours. Your ticket reference is [TICKET-ID]."

### Deflection Attempt (Before Escalation)
> "Let me try a couple of solutions first to get this resolved quickly for you. If these don't work, I'll connect you with a specialist."
