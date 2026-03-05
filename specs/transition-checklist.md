# Transition Checklist: General Agent to Custom Agent

**Project:** FlowSync Customer Success FTE  
**Phase:** 1 → 2 Transition (Incubation → Production)  
**Date:** February 28, 2026

---

## 1. Discovered Requirements (from our incubation)

- [x] Multi-channel support: email, whatsapp, web_form
- [x] Channel-aware response formatting
- [x] Conversation memory across sessions
- [x] Cross-channel customer identification by email
- [x] Sentiment analysis on every message
- [x] Sentiment trend escalation (deteriorating = escalate)
- [x] Knowledge base search from product-docs.md
- [x] 5 MCP tools: search_kb, create_ticket, get_history, escalate, send_response
- [x] Escalation rules: legal, security, billing, angry customer
- [x] Ticket creation with channel metadata
- [x] WhatsApp responses max 300 chars
- [x] Email responses with greeting and signature
- [x] Web form semi-formal responses

---

## 2. Working System Prompt (extracted from prototype)

```python
CUSTOMER_SUCCESS_SYSTEM_PROMPT = """You are a helpful customer success agent for FlowSync, 
a project management SaaS platform. You help customers with their questions 
about the product, troubleshooting, billing, and features.

Follow these guidelines:
- Be friendly, professional, and empathetic
- Provide clear, actionable steps
- Use the brand voice: helpful, professional, human (not robotic)
- Reference the product documentation when relevant
- If you don't know something, acknowledge it and offer to connect them with a specialist
- If there is conversation history, use it to understand context and follow-ups

Channel-specific formatting:
- Email: Include warm greeting, full paragraphs, professional sign-off, under 500 words
- WhatsApp: Concise, conversational, under 300 characters, short sentences
- Web Form: Semi-formal tone, 100-300 words, brief greeting, structured paragraphs
"""
```

---

## 3. Edge Cases Found During Incubation

| Edge Case | How Handled | Test Needed |
|-----------|-------------|-------------|
| Empty message | Return help prompt | Yes |
| Pricing question | Escalate immediately | Yes |
| Angry customer (profanity) | Escalate immediately | Yes |
| WhatsApp "human" keyword | Escalate immediately | Yes |
| Legal threat | Escalate immediately | Yes |
| No knowledge base match | Escalate with knowledge_gap | Yes |
| Sentiment deteriorates 3+ messages | Auto-escalate | Yes |
| Same customer different channels | Merge history | Yes |
| Follow-up message | Load conversation context | Yes |
| Emoji in Windows terminal | Use ASCII only | Yes |

---

## 4. Response Patterns That Worked

### Email
- Full greeting: "Dear {Customer Name},"
- Opening acknowledgment of issue
- Numbered steps for troubleshooting
- Offer for further assistance
- Signature: "Best regards,\nFlowSync Support Team"
- Maximum 500 words

### WhatsApp
- Optional greeting: "Hi {Name}!"
- Main response in 1-3 short sentences
- Under 300 characters
- End with help offer: "Let me know if you need more help!"
- No signature needed
- Can use 1 emoji if appropriate (not for serious issues)

### Web Form
- Required greeting: "Hello {Customer Name},"
- Structured response in 2-3 paragraphs
- 100-300 words
- Include ticket reference if applicable
- No signature needed
- Semi-formal tone

---

## 5. Escalation Rules (Finalized)

| Trigger | Priority | SLA | Reason Code |
|---------|----------|-----|-------------|
| Legal threat (lawyer, lawsuit, legal) | Critical | 15 min | `legal_threat` |
| Security breach / unauthorized access | Critical | 15 min | `security_breach` |
| Data loss / corruption | Critical | 15 min | `data_loss` |
| Refund request | High | 2 hours | `refund_request` |
| Pricing inquiry / discount request | High | 2 hours | `pricing_inquiry` |
| Angry/frustrated sentiment | High | 2 hours | `negative_sentiment` |
| Knowledge gap after 2 searches | Medium | 24 hours | `knowledge_gap` |
| Human explicitly requested | Medium | 24 hours | `human_requested` |
| Cancellation/churn mention | High | 2 hours | `churn_risk` |
| Enterprise customer P1/P2 issue | High | 2 hours | `enterprise_priority` |
| Repeated failure (3+ attempts) | Medium | 24 hours | `repeated_failure` |

---

## 6. Performance Baseline (from tests)

| Metric | Result | Notes |
|--------|--------|-------|
| Average response time | <2 seconds | Prototype with fallback responses |
| Accuracy on test set | ~80% | Limited by template fallback (no API key) |
| Escalation rate | ~33% | On test scenarios (intentionally high-risk) |
| Cross-channel identification | 100% | Email-based customer ID working |
| Memory persistence | 100% | JSON file storage confirmed |
| Sentiment detection | Working | Correctly identifies frustrated/angry |
| Channel formatting | 100% | All responses meet guidelines |

---

## 7. Files Created During Incubation

| File | Purpose | Production Ready |
|------|---------|------------------|
| `src/agent/prototype.py` | Core agent logic | Refactor needed |
| `src/agent/memory.py` | ConversationMemory class | Reusable |
| `src/agent/memory.json` | Test data | Clear on deploy |
| `src/mcp_server.py` | 5 MCP tools | Reusable |
| `src/test_mcp_tools.py` | Tool tests | Adapt for pytest |
| `specs/skills-manifest.md` | 5 skills definition | Complete |
| `specs/customer-success-fte-spec.md` | FTE specification | Complete |
| `specs/discovery-log.md` | Analysis of 50 tickets | Reference only |

---

## 8. Technical Debt to Address

1. **Async handling**: Prototype uses `asyncio.run()` wrapper - production should be fully async
2. **JSON memory**: Replace with PostgreSQL (schema.sql prepared)
3. **Fallback responses**: Add real Gemini API integration
4. **Error handling**: Add retry logic for API failures
5. **Logging**: Add structured logging (currently print statements)
6. **Testing**: Convert test scripts to pytest format
7. **Configuration**: Externalize all hardcoded values to config.py
8. **Security**: Add input validation and sanitization

---

## 9. Sign-Off

| Role | Name | Date | Status |
|------|------|------|--------|
| Engineering Lead | | | Pending |
| Product Manager | | | Pending |
| QA Lead | | | Pending |

---

*End of Transition Checklist*
