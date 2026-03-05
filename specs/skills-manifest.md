# FlowSync Customer Success AI Agent - Skills Manifest

**Version:** 1.0  
**Last Updated:** February 28, 2026  
**Agent:** FlowSync Customer Success FTE

---

## Overview

This manifest defines the 5 core skills that the FlowSync Customer Success AI Agent uses to handle customer inquiries across email, WhatsApp, and web form channels. Each skill specifies when to use it, what inputs it requires, what outputs it produces, and which tools it calls.

---

## Skill 1: Knowledge Retrieval

| Attribute | Value |
|-----------|-------|
| **Skill ID** | `knowledge_retrieval` |
| **Version** | 1.0 |
| **Category** | Information Retrieval |
| **Priority** | High (used in 60%+ of interactions) |

### When to Use

This skill activates when a customer asks any product-related question. It should be the primary skill for informational queries.

**Trigger Conditions:**
- Customer asks a "how to" question
- Customer asks about features or capabilities
- Customer needs troubleshooting guidance
- Customer inquires about pricing, plans, or billing policies
- Customer asks about integrations or API

**Trigger Keywords:**
| Category | Keywords |
|----------|----------|
| How-to | how, how do i, how to, steps to, guide me |
| What | what is, what are, what does, explain |
| Where | where can i, where do i, location of |
| Can I | can i, is it possible, does flowsync allow |
| Help | help with, assist with, support for |
| Feature | feature, capability, function, option |

### Inputs

| Input | Type | Required | Description |
|-------|------|----------|-------------|
| `query` | string | Yes | The customer's question or search query |
| `category_filter` | string | No | Optional category (billing, integration, security, etc.) |
| `max_results` | integer | No | Default: 3, maximum results to return |

### Outputs

| Output | Type | Description |
|--------|------|-------------|
| `snippets` | list[string] | Relevant documentation snippets (max 3) |
| `relevance_scores` | list[float] | Confidence score for each snippet (0.0-1.0) |
| `found` | boolean | Whether relevant information was found |
| `suggested_escalation` | boolean | True if no relevant info found |

### Tool Used

- **Primary:** `search_knowledge_base(query: str)`

### Fallback Behavior

```
IF no relevant results found (found == false):
    1. Set suggested_escalation = true
    2. Set escalation_reason = "knowledge_gap"
    3. Generate empathetic response acknowledging limitation
    4. Offer to connect with human specialist
```

### Channel Behavior

| Channel | Behavior |
|---------|----------|
| Email | Include full snippets with links to documentation |
| WhatsApp | Summarize key point only, offer to send full docs |
| Web Form | Include snippets with structured formatting |

### Example Usage

**Input:**
```json
{
  "query": "how do I reset my password",
  "category_filter": "account",
  "max_results": 3
}
```

**Output:**
```json
{
  "snippets": [
    "Reset password via 'Forgot Password' link at flowsync.io/login",
    "Check if email is verified before requesting reset",
    "If reset email doesn't arrive, check spam folder"
  ],
  "relevance_scores": [0.95, 0.82, 0.78],
  "found": true,
  "suggested_escalation": false
}
```

---

## Skill 2: Sentiment Analysis

| Attribute | Value |
|-----------|-------|
| **Skill ID** | `sentiment_analysis` |
| **Version** | 1.0 |
| **Category** | Message Processing |
| **Priority** | Critical (runs on EVERY message first) |

### When to Use

This skill runs on **every single customer message** before any other processing. It determines the emotional tone and urgency of the message, which influences all downstream decisions including escalation.

**Trigger Conditions:**
- Always (first step in message processing pipeline)

### Inputs

| Input | Type | Required | Description |
|-------|------|----------|-------------|
| `message_text` | string | Yes | Full customer message content |
| `channel` | string | Yes | Source channel (affects interpretation) |
| `conversation_context` | list | No | Previous messages for trend analysis |

### Outputs

| Output | Type | Description |
|--------|------|-------------|
| `sentiment` | string | One of: positive, neutral, concerned, frustrated, angry |
| `confidence` | float | Confidence level (0.0-1.0) |
| `urgency_detected` | boolean | Whether urgent language was detected |
| `escalation_recommended` | boolean | Based on sentiment threshold |
| `sentiment_indicators` | list[string] | Specific words/phrases that influenced score |

### Sentiment Scale

| Sentiment | Score Range | Description |
|-----------|-------------|-------------|
| positive | 0.8 - 1.0 | Happy, satisfied, praising |
| neutral | 0.4 - 0.7 | Matter-of-fact, informational |
| concerned | 0.2 - 0.4 | Worried, uncertain, seeking help |
| frustrated | 0.1 - 0.2 | Annoyed, impatient, complaining |
| angry | 0.0 - 0.1 | Hostile, threatening, extremely upset |

### Tool Used

- **Built-in analysis** (no external tool call)
- Uses keyword matching and pattern recognition

### Escalation Threshold

```python
def should_escalate(sentiment: str, channel: str) -> bool:
    # Always escalate angry sentiment
    if sentiment == "angry":
        return True
    
    # Escalate frustrated sentiment
    if sentiment == "frustrated":
        return True
    
    # WhatsApp adjustment: messages often seem blunt
    # Don't auto-escalate "concerned" on WhatsApp
    if sentiment == "concerned" and channel != "whatsapp":
        return True
    
    return False
```

### Channel Behavior

| Channel | Adjustment |
|---------|------------|
| Email | Standard thresholds apply |
| WhatsApp | Raise frustration threshold by 0.1 (messages often seem blunt due to brevity) |
| Web Form | Standard thresholds, but weight formal language as lower urgency |

### Example Usage

**Input:**
```json
{
  "message_text": "This is the third time I'm contacting you! Your integration is completely broken and my sales team can't work. This is UNACCEPTABLE!!!",
  "channel": "email",
  "conversation_context": ["previous message 1", "previous message 2"]
}
```

**Output:**
```json
{
  "sentiment": "angry",
  "confidence": 0.96,
  "urgency_detected": true,
  "escalation_recommended": true,
  "sentiment_indicators": ["third time", "completely broken", "UNACCEPTABLE", "!!!"]
}
```

---

## Skill 3: Escalation Decision

| Attribute | Value |
|-----------|-------|
| **Skill ID** | `escalation_decision` |
| **Version** | 1.0 |
| **Category** | Decision Making |
| **Priority** | Critical (determines human handoff) |

### When to Use

This skill activates after the agent generates a response but before sending it. It makes the final determination on whether human intervention is required.

**Trigger Conditions:**
- After response generation, before `send_response`
- When sentiment analysis recommends escalation
- When customer explicitly requests human
- When issue exceeds AI capabilities

### Inputs

| Input | Type | Required | Description |
|-------|------|----------|-------------|
| `conversation_context` | dict | Yes | Full conversation state |
| `sentiment_trend` | list | Yes | Sentiment history across messages |
| `message_content` | string | Yes | Current customer message |
| `detected_topics` | list | Yes | Topics identified in message |
| `generated_response` | string | Yes | Response the agent planned to send |

### Outputs

| Output | Type | Description |
|--------|------|-------------|
| `should_escalate` | boolean | Final escalation decision |
| `reason` | string | Specific reason for escalation |
| `urgency_level` | string | One of: critical, high, medium, low |
| `expected_response_time` | string | Human SLA (e.g., "15 minutes") |
| `escalation_category` | string | Category for routing (security, billing, technical, etc.) |

### Priority Matrix

| Priority | Response Time | Trigger Conditions |
|----------|---------------|-------------------|
| **Critical** | 15 minutes | Security breach, data breach, unauthorized access, service outage, legal threat, GDPR request |
| **High** | 2 hours | Billing dispute, refund request, enterprise customer issue, SSO/SAML setup, data loss |
| **Medium** | 24 hours | Repeated troubleshooting failure (3+ attempts), knowledge gap, complex integration issue, cancellation request |
| **Low** | 48 hours | Feature request, general feedback, non-urgent how-to question requiring human |

### Tool Used

- **Primary:** `escalate_to_human(ticket_id: str, reason: str)`

### Decision Logic

```python
def decide_escalation(inputs) -> EscalationDecision:
    # Check for critical triggers
    critical_keywords = ["security breach", "data breach", "lawsuit", "gdpr"]
    if any(kw in inputs.message_content.lower() for kw in critical_keywords):
        return EscalationDecision(
            should_escalate=True,
            reason="Critical issue detected",
            urgency_level="critical",
            expected_response_time="15 minutes"
        )
    
    # Check sentiment trend
    if len(inputs.sentiment_trend) >= 3:
        if inputs.sentiment_trend[-1] in ["frustrated", "angry"]:
            if inputs.sentiment_trend[-2] == "concerned":
                if inputs.sentiment_trend[-3] == "neutral":
                    return EscalationDecision(
                        should_escalate=True,
                        reason="Sentiment deteriorating across messages",
                        urgency_level="high",
                        expected_response_time="2 hours"
                    )
    
    # Check for explicit human request
    if "speak to human" in inputs.message_content.lower():
        return EscalationDecision(
            should_escalate=True,
            reason="Customer requested human agent",
            urgency_level="medium",
            expected_response_time="24 hours"
        )
    
    # Check for knowledge gap
    if inputs.generated_response.contains("I don't have information"):
        return EscalationDecision(
            should_escalate=True,
            reason="knowledge_gap",
            urgency_level="medium",
            expected_response_time="24 hours"
        )
    
    return EscalationDecision(should_escalate=False)
```

### Channel Behavior

| Channel | Behavior |
|---------|----------|
| Email | Include detailed escalation reason in ticket |
| WhatsApp | Send brief acknowledgment with ticket reference |
| Web Form | Auto-generate ticket with full context |

### Example Usage

**Input:**
```json
{
  "conversation_context": {"messages": 3, "previous_escalations": 0},
  "sentiment_trend": ["neutral", "concerned", "frustrated"],
  "message_content": "I've tried everything and nothing works!",
  "detected_topics": ["integration", "bug_report"],
  "generated_response": "I understand your frustration..."
}
```

**Output:**
```json
{
  "should_escalate": true,
  "reason": "Sentiment deteriorating: neutral → concerned → frustrated",
  "urgency_level": "high",
  "expected_response_time": "2 hours",
  "escalation_category": "technical"
}
```

---

## Skill 4: Channel Adaptation

| Attribute | Value |
|-----------|-------|
| **Skill ID** | `channel_adaptation` |
| **Version** | 1.0 |
| **Category** | Response Formatting |
| **Priority** | High (runs before every response) |

### When to Use

This skill activates before sending **any** response to a customer. It ensures the response format, tone, and length are appropriate for the specific communication channel.

**Trigger Conditions:**
- Before every `send_response` tool call
- After response content is generated

### Inputs

| Input | Type | Required | Description |
|-------|------|----------|-------------|
| `response_text` | string | Yes | Raw response content from agent |
| `target_channel` | string | Yes | Destination channel (email/whatsapp/web_form) |
| `customer_name` | string | No | For personalization |
| `is_escalation` | boolean | No | Whether this is an escalation message |

### Outputs

| Output | Type | Description |
|--------|------|-------------|
| `formatted_response` | string | Channel-appropriate formatted response |
| `character_count` | integer | Final character count |
| `meets_guidelines` | boolean | Whether response meets channel guidelines |
| `truncated` | boolean | Whether response was truncated to fit limits |

### Formatting Rules

| Channel | Greeting | Body | Signature | Max Length | Tone |
|---------|----------|------|-----------|------------|------|
| **Email** | Required (Dear {Name}) | Full paragraphs, can include lists | Required (Best regards, FlowSync Support Team) | 500 words | Formal, professional |
| **WhatsApp** | Optional (Hi {Name}) | Short sentences, conversational | Not needed | 300 characters | Casual, friendly |
| **Web Form** | Required (Hello {Name}) | Structured paragraphs | Not needed | 100-300 words | Semi-formal |

### Tool Used

- **Primary:** `send_response(ticket_id: str, message: str, channel: str)`

### Channel-Specific Rules

#### Email
```
FORMAT:
  Dear {Customer Name},
  
  [Opening acknowledgment]
  
  [Main response - can include numbered steps, bullet points]
  
  [Offer for further assistance]
  
  Best regards,
  FlowSync Support Team

RULES:
  - Always include greeting with name
  - Always include signature
  - Can use markdown formatting
  - Include links to documentation
  - Maximum 500 words
```

#### WhatsApp
```
FORMAT:
  Hi {Name}! [Main response in 1-3 short sentences]. [Help offer]

RULES:
  - Keep under 300 characters
  - No formal greeting needed
  - No signature
  - Can use 1 emoji if appropriate (not for serious issues)
  - End with help offer ("Let me know if you need more help!")
  - Avoid jargon and technical terms
```

#### Web Form
```
FORMAT:
  Hello {Customer Name},
  
  [Acknowledgment]
  
  [Structured response - 2-3 paragraphs]
  
  [Next steps / expectation setting]

RULES:
  - 100-300 words
  - Semi-formal tone
  - No signature needed
  - Include ticket reference if applicable
  - Structured with clear paragraphs
```

### Example Usage

**Input:**
```json
{
  "response_text": "To reset your password, go to the login page and click Forgot Password. Enter your email address and check your inbox for the reset link. If you don't see it within 5 minutes, check your spam folder. Let me know if you need further assistance!",
  "target_channel": "whatsapp",
  "customer_name": "Mike",
  "is_escalation": false
}
```

**Output:**
```json
{
  "formatted_response": "Hi Mike! To reset your password: go to flowsync.io/login, click 'Forgot Password', enter your email, and check your inbox (and spam folder). Let me know if you need more help!",
  "character_count": 189,
  "meets_guidelines": true,
  "truncated": false
}
```

---

## Skill 5: Customer Identification

| Attribute | Value |
|-----------|-------|
| **Skill ID** | `customer_identification` |
| **Version** | 1.0 |
| **Category** | Customer Management |
| **Priority** | Critical (first step in every interaction) |

### When to Use

This skill runs as the **absolute first step** when processing any incoming customer message. It identifies the customer and retrieves their history, enabling personalized service and context awareness.

**Trigger Conditions:**
- On every incoming message, before any other processing

### Inputs

| Input | Type | Required | Description |
|-------|------|----------|-------------|
| `email` | string | No | Customer email address |
| `phone` | string | No | Customer phone number (WhatsApp) |
| `name` | string | No | Customer display name |
| `channel` | string | Yes | Source channel |

### Outputs

| Output | Type | Description |
|--------|------|-------------|
| `customer_id` | string | Unified customer identifier |
| `is_returning_customer` | boolean | Whether customer has prior interactions |
| `customer_profile` | dict | Full customer profile |
| `conversation_history` | list | Previous conversations |
| `channels_used` | list | All channels customer has used |
| `total_interactions` | integer | Lifetime interaction count |
| `escalation_history` | integer | Number of past escalations |

### Tool Used

- **Primary:** `get_customer_history(customer_id: str)`

### Identification Logic

```python
def identify_customer(inputs) -> CustomerIdentity:
    # Priority 1: Email (most reliable identifier)
    if inputs.email:
        customer_id = f"email:{inputs.email.lower().strip()}"
    
    # Priority 2: Phone (for WhatsApp)
    elif inputs.phone:
        customer_id = f"phone:{inputs.phone.strip()}"
    
    # Priority 3: Name (fallback, less reliable)
    elif inputs.name:
        customer_id = f"name:{inputs.name.lower().strip()}"
    
    # Priority 4: Anonymous (no identifier)
    else:
        customer_id = f"anonymous:{generate_uuid()}"
    
    return customer_id
```

### Cross-Channel Merging

When the same customer contacts via multiple channels:

1. **Email is the primary key** - all interactions linked to email
2. **Phone maps to email** - WhatsApp numbers linked to email if provided
3. **History is merged** - all channels show unified conversation history
4. **Channels used is tracked** - for analytics and personalization

### Channel Behavior

| Channel | Primary Identifier | Fallback |
|---------|-------------------|----------|
| Email | Email address | Name from signature |
| WhatsApp | Phone number | Email if provided in message |
| Web Form | Email from form | Name from form |

### Example Usage

**Input:**
```json
{
  "email": "sarah@techstartup.io",
  "phone": "",
  "name": "Sarah Chen",
  "channel": "email"
}
```

**Output:**
```json
{
  "customer_id": "email:sarah@techstartup.io",
  "is_returning_customer": true,
  "customer_profile": {
    "name": "Sarah Chen",
    "email": "sarah@techstartup.io",
    "plan": "Professional",
    "created_at": "2025-01-15T10:30:00Z"
  },
  "conversation_history": [
    {"id": "conv_001", "channel": "email", "date": "2025-02-15", "topic": "Slack integration"}
  ],
  "channels_used": ["email", "whatsapp"],
  "total_interactions": 5,
  "escalation_history": 1
}
```

### Returning Customer Greeting

```
IF is_returning_customer:
    - Greet by name: "Hi {name}, welcome back!"
    - Reference previous contact: "I see you previously contacted us about {last_topic}"
    - Acknowledge channel history: "I notice you've also reached out via {other_channels}"

ELSE:
    - Standard greeting: "Hello {name}, welcome to FlowSync Support!"
    - No history reference
```

---

## Skill Execution Order

For every customer message, skills execute in this order:

```
1. CUSTOMER_IDENTIFICATION → Identify who the customer is
         ↓
2. SENTIMENT_ANALYSIS → Analyze emotional tone
         ↓
3. KNOWLEDGE_RETRIEVAL → Find relevant information
         ↓
4. [Response Generation] → Generate response using retrieved knowledge
         ↓
5. ESCALATION_DECISION → Decide if human handoff needed
         ↓
6. CHANNEL_ADAPTATION → Format response for channel
         ↓
7. [Send Response] → Deliver to customer
```

---

## Skill Dependencies

```
                    ┌─────────────────────┐
                    │ CUSTOMER_IDENTIFICATION │
                    └──────────┬──────────┘
                               │
                               ↓
                    ┌─────────────────────┐
                    │   SENTIMENT_ANALYSIS   │
                    └──────────┬──────────┘
                               │
              ┌────────────────┼────────────────┐
              ↓                ↓                ↓
     ┌────────────────┐ ┌─────────────┐ ┌──────────────┐
     │ KNOWLEDGE_RETRIEVAL │ │   (other   │ │   (other    │
     └────────┬───────┘ │  skills)   │ │   skills)   │
              │        └─────────────┘ └──────────────┘
              ↓                │                │
              └────────────────┼────────────────┘
                               ↓
                    ┌─────────────────────┐
                    │  ESCALATION_DECISION  │
                    └──────────┬──────────┘
                               ↓
                    ┌─────────────────────┐
                    │  CHANNEL_ADAPTATION   │
                    └─────────────────────┘
```

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-02-28 | Initial skills manifest |

---

*End of Skills Manifest*
