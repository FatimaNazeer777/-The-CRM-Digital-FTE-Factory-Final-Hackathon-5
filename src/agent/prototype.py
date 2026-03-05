"""
FlowSync Customer Success AI Agent Prototype (with Memory)

Handles customer inquiries from Gmail, WhatsApp, and Web Form channels.
Uses Gemini AI for response generation, applies escalation rules,
and maintains conversation history across interactions.
"""

import re
import os
import asyncio
from typing import Optional
from pathlib import Path
from datetime import datetime

# Import Gemini client from project root config
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import gemini_client, GEMINI_MODEL

# Import conversation memory
from .memory import ConversationMemory


# Channel formatting configurations
CHANNEL_CONFIG = {
    "email": {
        "tone": "professional",
        "max_words": 500,
        "requires_greeting": True,
        "requires_signature": True,
        "max_chars": None,
    },
    "whatsapp": {
        "tone": "casual",
        "max_words": None,
        "requires_greeting": False,
        "requires_signature": False,
        "max_chars": 300,
    },
    "web_form": {
        "tone": "semi-formal",
        "max_words": 300,
        "min_words": 100,
        "requires_greeting": True,
        "requires_signature": False,
        "max_chars": None,
    },
}

# Topic keywords for classification
TOPIC_KEYWORDS = {
    "password_reset": ["password", "reset", "login", "sign in", "log in", "access", "forgot"],
    "billing": ["billing", "charge", "payment", "invoice", "refund", "price", "cost", "upgrade", "downgrade", "cancel", "subscription"],
    "team_management": ["team", "member", "invite", "add user", "remove user", "permissions"],
    "integration": ["integration", "slack", "salesforce", "connect", "sync", "api", "webhook", "github", "jira"],
    "automation": ["automation", "automate", "trigger", "workflow", "rule"],
    "feature_request": ["feature", "request", "suggestion", "would be nice", "wish"],
    "bug_report": ["bug", "error", "broken", "not working", "crash", "issue", "problem"],
    "how_to": ["how to", "how do i", "can i", "is there a way", "steps", "guide"],
    "security": ["security", "compliance", "gdpr", "hipaa", "soc2", "data", "breach"],
    "performance": ["slow", "performance", "loading", "lag", "speed"],
    "notifications": ["notification", "email", "alert", "spam", "reminder"],
    "export_import": ["export", "import", "csv", "download", "backup"],
}

# Escalation trigger keywords
ESCALATION_KEYWORDS = {
    "critical": ["security breach", "data breach", "unauthorized access", "service down", "platform down", "legal", "lawsuit", "gdpr deletion"],
    "high": ["refund", "enterprise", "ssl", "sso", "custom integration", "api code", "migration", "contract"],
    "churn_risk": ["cancel subscription", "churn", "switching to", "switching from", "competitor", "asana", "monday.com", "disappointed", "frustrated", "unacceptable"],
}


class CustomerSuccessAgent:
    """
    FlowSync Customer Success AI Agent with conversation memory.
    
    Processes customer inquiries from multiple channels,
    generates appropriate responses, determines escalation needs,
    and maintains conversation history across interactions.
    """
    
    def __init__(self, context_dir: Optional[str] = None, memory_file: Optional[str] = None):
        """
        Initialize the agent with context files and memory.
        
        Args:
            context_dir: Path to context directory. Defaults to ../context
            memory_file: Path to memory JSON file. Defaults to memory.json
        """
        if context_dir is None:
            context_dir = str(Path(__file__).parent.parent.parent / "context")
        
        self.context_dir = Path(context_dir)
        self.product_docs = self._load_document("product-docs.md")
        self.escalation_rules = self._load_document("escalation-rules.md")
        self.brand_voice = self._load_document("brand-voice.md")
        self.company_profile = self._load_document("company-profile.md")
        
        # Initialize conversation memory
        self.memory = ConversationMemory(memory_file)
    
    def _load_document(self, filename: str) -> str:
        """Load a document from the context directory."""
        filepath = self.context_dir / filename
        if filepath.exists():
            return filepath.read_text(encoding="utf-8")
        return ""
    
    def _normalize_message(self, message: dict) -> dict:
        """
        Normalize incoming message regardless of source channel.
        
        Args:
            message: Raw message dict from any channel
            
        Returns:
            Normalized message dict with consistent structure
        """
        channel = message.get("channel", "web_form")
        
        # Normalize channel name
        channel_map = {
            "gmail": "email",
            "mail": "email",
            "whatsapp": "whatsapp",
            "wa": "whatsapp",
            "web": "web_form",
            "web_form": "web_form",
            "form": "web_form",
        }
        normalized_channel = channel_map.get(channel.lower(), channel)
        
        # Extract and clean message content
        raw_message = message.get("message", "")
        subject = message.get("subject", "")
        
        # Combine subject and message for full context
        full_content = f"{subject} {raw_message}".strip()
        
        # Normalize text (lowercase for processing, keep original for response)
        normalized_text = re.sub(r"\s+", " ", full_content.lower())
        
        # Get customer identifier (email is primary)
        customer_email = message.get("customer_email", "")
        customer_phone = message.get("customer_phone", "")
        customer_name = message.get("customer_name", "Valued Customer")
        
        return {
            "channel": normalized_channel,
            "customer_email": customer_email,
            "customer_phone": customer_phone,
            "customer_name": customer_name,
            "subject": subject,
            "original_message": raw_message,
            "full_content": full_content,
            "normalized_text": normalized_text,
            "timestamp": message.get("timestamp", datetime.now().isoformat()),
        }
    
    def _search_context(self, query: str, max_results: int = 3) -> list:
        """
        Search product documentation using keyword matching.
        
        Args:
            query: Search query (normalized text)
            max_results: Maximum number of results to return
            
        Returns:
            List of relevant text snippets
        """
        results = []
        query_words = set(query.split())
        
        # Split docs into sections (by headers)
        sections = re.split(r"\n#{1,3}\s+", self.product_docs)
        
        for section in sections:
            if len(section.strip()) < 50:  # Skip very short sections
                continue
            
            section_lower = section.lower()
            section_words = set(section_lower.split())
            
            # Calculate overlap score
            overlap = len(query_words & section_words)
            if overlap >= 2:  # At least 2 matching words
                # Extract the most relevant part
                results.append({
                    "content": section.strip()[:500],  # Limit snippet length
                    "score": overlap,
                })
        
        # Sort by relevance score and return top results
        results.sort(key=lambda x: x["score"], reverse=True)
        return [r["content"] for r in results[:max_results]]
    
    def _detect_topics(self, text: str) -> list:
        """
        Detect topics in the message using keyword matching.
        
        Args:
            text: Normalized message text
            
        Returns:
            List of detected topic strings
        """
        detected_topics = []
        
        for topic, keywords in TOPIC_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text:
                    detected_topics.append(topic)
                    break  # One match per topic is enough
        
        return detected_topics if detected_topics else ["general"]
    
    def _analyze_sentiment(self, text: str) -> str:
        """
        Analyze sentiment of the message.
        
        Args:
            text: Normalized message text
            
        Returns:
            Sentiment string: neutral, frustrated, urgent, concerned, positive
        """
        text_lower = text.lower()
        
        # Check for urgent indicators
        urgent_words = ["urgent", "asap", "immediately", "emergency", "critical", "right now"]
        if any(word in text_lower for word in urgent_words):
            return "urgent"
        
        # Check for frustration
        frustration_words = ["frustrated", "angry", "annoyed", "unacceptable", "terrible", 
                           "horrible", "useless", "waste", "hate", "!!!"]
        if any(word in text_lower for word in frustration_words):
            return "frustrated"
        
        # Check for concern
        concern_words = ["concerned", "worried", "issue", "problem", "confused", 
                        "doesn't work", "not working", "help"]
        if any(word in text_lower for word in concern_words):
            return "concerned"
        
        # Check for positive sentiment
        positive_words = ["great", "love", "awesome", "excellent", "thank", "thanks", 
                         "appreciate", "happy", "pleased"]
        if any(word in text_lower for word in positive_words):
            return "positive"
        
        return "neutral"
    
    def _check_escalation(self, text: str, detected_topics: list, sentiment: str, 
                          channel: str, sentiment_trend: Optional[dict] = None) -> tuple:
        """
        Determine if escalation is needed based on escalation rules.
        
        Args:
            text: Normalized message text
            detected_topics: List of detected topics
            sentiment: Analyzed sentiment
            channel: Message channel
            sentiment_trend: Sentiment trend analysis from memory
            
        Returns:
            Tuple of (should_escalate: bool, reason: str)
        """
        text_lower = text.lower()
        
        # Check for critical escalation triggers
        for keyword in ESCALATION_KEYWORDS["critical"]:
            if keyword in text_lower:
                return True, f"Critical issue: {keyword}"
        
        # Check for churn risk
        for keyword in ESCALATION_KEYWORDS["churn_risk"]:
            if keyword in text_lower:
                return True, f"Churn risk detected: {keyword}"
        
        # Check sentiment trend - escalate if deteriorating
        if sentiment_trend and sentiment_trend.get("escalation_recommended"):
            return True, f"Sentiment deteriorating: {sentiment_trend.get('trend')} over {sentiment_trend.get('message_count', 0)} messages"
        
        # Cancellation requests should be escalated (billing issue)
        if "billing" in detected_topics and any(word in text_lower for word in ["cancel", "downgrade"]):
            return True, "Billing: Cancellation/downgrade request requires human review"
        
        # Check for high-priority topics
        if sentiment in ["frustrated", "urgent"]:
            if any(topic in detected_topics for topic in ["billing", "security", "bug_report"]):
                return True, f"High priority: {sentiment} sentiment with {detected_topics}"
        
        # Security-related topics always escalate
        if "security" in detected_topics:
            return True, "Security/compliance inquiry requires human review"
        
        # Check for explicit escalation requests
        if any(phrase in text_lower for phrase in ["speak to human", "talk to person", 
                                                    "escalate", "manager", "supervisor"]):
            return True, "Customer requested human agent"
        
        return False, ""
    
    async def _generate_response(self, normalized_msg: dict, context_snippets: list, 
                           topics: list, sentiment: str, conversation_history: list = None) -> str:
        """
        Generate AI response using Gemini with conversation context.
        
        Args:
            normalized_msg: Normalized message dict
            context_snippets: Relevant documentation snippets
            topics: Detected topics
            sentiment: Analyzed sentiment
            conversation_history: Previous messages in conversation
            
        Returns:
            Generated response text
        """
        channel = normalized_msg["channel"]
        channel_config = CHANNEL_CONFIG.get(channel, CHANNEL_CONFIG["web_form"])
        
        # Build the prompt for Gemini
        system_prompt = """You are a helpful customer success agent for FlowSync, 
a project management SaaS platform. You help customers with their questions 
about the product, troubleshooting, billing, and features.

Follow these guidelines:
- Be friendly, professional, and empathetic
- Provide clear, actionable steps
- Use the brand voice: helpful, professional, human (not robotic)
- Reference the product documentation when relevant
- If you don't know something, acknowledge it and offer to connect them with a specialist
- If there is conversation history, use it to understand context and follow-ups
"""

        channel_instructions = {
            "email": """Format for EMAIL:
- Include a warm greeting using the customer's name
- Write in full paragraphs with proper formatting
- Include a professional sign-off
- Keep response under 500 words
- Include signature: "Best regards,\nFlowSync Support Team"
""",
            "whatsapp": """Format for WHATSAPP:
- Be concise and conversational
- Keep response under 300 characters
- Use short sentences
- No formal greeting or signature needed
""",
            "web_form": """Format for WEB FORM:
- Semi-formal tone
- Keep response between 100-300 words
- Include a brief greeting
- Structure with clear paragraphs
- No signature needed
""",
        }

        # Build conversation history context
        history_context = ""
        if conversation_history and len(conversation_history) > 0:
            history_context = "\n\nPrevious Conversation History:\n"
            for msg in conversation_history[-5:]:  # Last 5 messages
                role = msg.get("role", "user")
                content = msg.get("content", "")[:200]  # Truncate long messages
                history_context += f"- {role}: {content}\n"
        
        user_prompt = f"""
Customer Information:
- Name: {normalized_msg['customer_name']}
- Channel: {channel}
- Subject: {normalized_msg['subject']}
- Message: {normalized_msg['original_message']}
{history_context}

Relevant Product Documentation:
{chr(10).join(context_snippets) if context_snippets else "No specific documentation found."}

Detected Topics: {', '.join(topics)}
Customer Sentiment: {sentiment}

{channel_instructions.get(channel, channel_instructions['web_form'])}

Generate a helpful response that addresses the customer's inquiry. 
If the documentation contains relevant information, use it to provide accurate guidance.
If there is conversation history, acknowledge previous messages and maintain context.
If you cannot find specific information, provide general helpful guidance and offer to connect them with a specialist.
"""

        try:
            response = await gemini_client.chat.completions.create(
                model=GEMINI_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                max_tokens=500,
                temperature=0.7,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            # Fallback response if Gemini fails
            return self._generate_fallback_response(normalized_msg, topics, channel_config, conversation_history)
    
    def _generate_fallback_response(self, normalized_msg: dict, topics: list, 
                                     channel_config: dict, conversation_history: list = None) -> str:
        """Generate a fallback response when AI is unavailable."""
        name = normalized_msg["customer_name"]
        channel = normalized_msg["channel"]
        
        # Check if this is a follow-up
        is_followup = conversation_history and len(conversation_history) > 0
        
        if channel == "email":
            if is_followup:
                return f"""Dear {name},

Thank you for your follow-up. I'm continuing to help you with: {normalized_msg['subject']}

Based on our conversation, let me provide additional assistance. Our team is reviewing your inquiry and will provide a detailed response shortly.

For immediate assistance, please visit our help center at help.flowsync.io or check our documentation.

Best regards,
FlowSync Support Team"""
            else:
                return f"""Dear {name},

Thank you for contacting FlowSync Support. I understand you're reaching out about: {normalized_msg['subject']}

Our team is reviewing your inquiry and will provide a detailed response shortly. 

For immediate assistance, please visit our help center at help.flowsync.io or check our documentation.

Best regards,
FlowSync Support Team"""
        
        elif channel == "whatsapp":
            if is_followup:
                return f"Hi {name}! Thanks for following up. We're still working on this for you. Check help.flowsync.io for quick answers in the meantime!"
            else:
                return f"Hi {name}! Thanks for reaching out. We've received your message and will help you shortly. In the meantime, check help.flowsync.io for quick answers!"
        
        else:  # web_form
            if is_followup:
                return f"""Hello {name},

Thank you for your follow-up regarding: {normalized_msg['subject']}

We're continuing to assist you with this matter. Our support team will respond with an update soon.

For immediate help, visit our documentation at help.flowsync.io.

Thank you for your patience!"""
            else:
                return f"""Hello {name},

Thank you for contacting FlowSync. We've received your inquiry regarding: {normalized_msg['subject']}

Our support team is reviewing your message and will respond with a detailed answer soon. You'll receive a notification when we have an update.

For immediate help, visit our documentation at help.flowsync.io.

Thank you for your patience!"""
    
    def _format_response(self, response: str, channel: str) -> str:
        """
        Format response according to channel requirements.
        
        Args:
            response: Raw response text
            channel: Channel name
            
        Returns:
            Formatted response
        """
        config = CHANNEL_CONFIG.get(channel, CHANNEL_CONFIG["web_form"])
        
        # Trim to character limit for WhatsApp
        if config.get("max_chars") and len(response) > config["max_chars"]:
            response = response[:config["max_chars"] - 3] + "..."
        
        return response
    
    async def process_message_async(self, message: dict) -> dict:
        """
        Process a customer message and generate a response (async version).
        
        Args:
            message: Input message dict with channel and content
            
        Returns:
            Result dict with response, escalation info, and metadata
        """
        # Step 1: Normalize the message
        normalized = self._normalize_message(message)
        
        # Step 2: Get or create customer profile
        customer_id = self.memory._get_customer_id(
            normalized["customer_email"],
            normalized.get("customer_phone", ""),
            normalized["customer_name"]
        )
        
        # Initialize or update customer profile
        customer_profile = self.memory.get_or_create_customer(
            normalized["customer_email"],
            normalized.get("customer_phone", ""),
            normalized["customer_name"]
        )
        
        # Update channel tracking
        self.memory.update_customer_channels(customer_id, normalized["channel"])
        
        # Step 3: Detect topics
        topics = self._detect_topics(normalized["normalized_text"])
        
        # Step 4: Analyze sentiment
        sentiment = self._analyze_sentiment(normalized["normalized_text"])
        
        # Step 5: Search context for relevant information
        context_snippets = self._search_context(normalized["normalized_text"])
        
        # Step 6: Analyze sentiment trend
        sentiment_trend = self.memory.analyze_sentiment_trend(customer_id)
        
        # Step 7: Check if escalation is needed (including sentiment trend)
        should_escalate, escalation_reason = self._check_escalation(
            normalized["normalized_text"], topics, sentiment, 
            normalized["channel"], sentiment_trend
        )
        
        # Step 8: Get or create conversation
        existing_conversation = self.memory.get_active_conversation(customer_id)
        
        if existing_conversation:
            # Add to existing conversation
            conversation_id = existing_conversation["conversation_id"]
            conversation_history = existing_conversation.get("messages", [])
            
            # Add new message to history
            new_message = {
                "role": "user",
                "content": normalized["original_message"],
                "sentiment": sentiment,
                "topics": topics,
                "timestamp": datetime.now().isoformat(),
            }
            self.memory.add_message_to_conversation(conversation_id, new_message)
        else:
            # Create new conversation
            new_conversation = self.memory.create_conversation(
                customer_id, 
                normalized["channel"],
                {
                    "role": "user",
                    "content": normalized["original_message"],
                    "sentiment": sentiment,
                    "topics": topics,
                    "timestamp": datetime.now().isoformat(),
                }
            )
            conversation_id = new_conversation["conversation_id"]
            conversation_history = []
        
        # Step 9: Generate response
        if should_escalate:
            response = self._generate_escalation_response(normalized, escalation_reason)
            # Mark conversation as escalated
            self.memory.mark_conversation_escalated(conversation_id, escalation_reason)
        else:
            raw_response = await self._generate_response(
                normalized, context_snippets, topics, sentiment, conversation_history
            )
            response = self._format_response(raw_response, normalized["channel"])
            # Mark conversation as resolved (for simple queries)
            if sentiment in ["positive", "neutral"] and not escalation_reason:
                self.memory.mark_conversation_resolved(conversation_id)
        
        # Step 10: Add agent response to conversation history
        if not should_escalate:
            self.memory.add_message_to_conversation(conversation_id, {
                "role": "assistant",
                "content": response,
                "timestamp": datetime.now().isoformat(),
            })
        
        # Step 11: Return structured result with memory info
        return {
            "response": response,
            "channel": normalized["channel"],
            "escalated": should_escalate,
            "escalation_reason": escalation_reason if should_escalate else None,
            "sentiment": sentiment,
            "topics": topics,
            "customer_email": normalized["customer_email"],
            "customer_name": normalized["customer_name"],
            "customer_id": customer_id,
            "conversation_id": conversation_id,
            "sentiment_trend": sentiment_trend.get("trend", "insufficient_data"),
            "is_followup": existing_conversation is not None,
            "customer_summary": self.memory.get_customer_summary(customer_id),
        }
    
    def process_message(self, message: dict) -> dict:
        """
        Process a customer message and generate a response (sync wrapper).
        
        Args:
            message: Input message dict with channel and content
            
        Returns:
            Result dict with response, escalation info, and metadata
        """
        return asyncio.run(self.process_message_async(message))
    
    def _generate_escalation_response(self, normalized_msg: dict, reason: str) -> str:
        """Generate a response indicating escalation."""
        channel = normalized_msg["channel"]
        name = normalized_msg["customer_name"]
        
        if channel == "email":
            return f"""Dear {name},

Thank you for contacting FlowSync Support. I understand this is important to you.

I've escalated your inquiry to our specialist team who can better assist with this matter. You can expect a response within:
- 15 minutes for critical issues
- 2 hours for high-priority issues  
- 24 hours for standard requests

Your ticket reference: TKT-{os.urandom(4).hex()}

We appreciate your patience and will resolve this for you as quickly as possible.

Best regards,
FlowSync Support Team"""
        
        elif channel == "whatsapp":
            return f"Hi {name}, I've escalated this to our specialist team. They'll respond within 2 hours. Ticket: TKT-{os.urandom(4).hex()}. We'll get this sorted for you!"
        
        else:  # web_form
            return f"""Hello {name},

Thank you for your inquiry. I've escalated this to our specialist team for further assistance.

Expected response time: 2-24 hours depending on priority.
Ticket reference: TKT-{os.urandom(4).hex()}

We'll be in touch soon with a resolution.

Thank you for your patience."""
    
    def get_customer_history(self, customer_email: str) -> dict:
        """
        Get full conversation history for a customer.
        
        Args:
            customer_email: Customer email address
            
        Returns:
            Customer history summary
        """
        customer_id = self.memory._get_customer_id(customer_email)
        return self.memory.get_customer_summary(customer_id)
    
    def clear_memory(self):
        """Clear all conversation memory (useful for testing)."""
        self.memory.clear_memory()


# Convenience function for direct usage
def process_customer_message(message: dict) -> dict:
    """
    Process a customer message using the FlowSync AI Agent.
    
    Args:
        message: Dict with keys:
            - channel: "email", "whatsapp", or "web_form"
            - customer_email: Customer's email address
            - customer_name: Customer's name
            - subject: Message subject (optional for WhatsApp)
            - message: The customer's message content
            
    Returns:
        Dict with keys:
            - response: Formatted response text
            - channel: Normalized channel name
            - escalated: Boolean indicating if escalation is needed
            - escalation_reason: Reason for escalation (if applicable)
            - sentiment: Detected sentiment
            - topics: List of detected topics
            - is_followup: Whether this is a follow-up message
            - sentiment_trend: Sentiment trend analysis
    """
    agent = CustomerSuccessAgent()
    return agent.process_message(message)


if __name__ == "__main__":
    # Example usage
    test_message = {
        "channel": "email",
        "customer_email": "test@example.com",
        "customer_name": "Test User",
        "subject": "Help with password reset",
        "message": "I cannot reset my password. The reset email is not coming through.",
    }
    
    result = process_customer_message(test_message)
    print(f"Response: {result['response']}")
    print(f"Escalated: {result['escalated']}")
    print(f"Sentiment: {result['sentiment']}")
    print(f"Topics: {result['topics']}")
    print(f"Is Followup: {result['is_followup']}")
    print(f"Sentiment Trend: {result['sentiment_trend']}")
