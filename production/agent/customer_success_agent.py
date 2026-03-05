"""
FlowSync Production Customer Success Agent

Main agent class using OpenAI Agents SDK with Gemini API.
Handles customer messages across email, WhatsApp, and web form channels.
"""

import asyncio
import json
import os
import sys
from datetime import datetime
from typing import Dict, Any, Optional

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))))

# Import Gemini client from project config
from config import gemini_client, GEMINI_MODEL

# Import local modules
from production.agent.prompts import CUSTOMER_SUCCESS_SYSTEM_PROMPT
from production.agent.formatters import format_for_channel
from production.agent.tools import (
    search_knowledge_base,
    create_ticket,
    get_customer_history,
    escalate_to_human,
    send_response,
)


# =============================================================================
# Production Customer Success Agent
# =============================================================================

class ProductionCustomerSuccessAgent:
    """
    Production Customer Success Agent for FlowSync.
    
    Handles customer inquiries across email, WhatsApp, and web form channels.
    Uses Gemini AI via OpenAI-compatible endpoint with function calling.
    """
    
    def __init__(self):
        """Initialize the production agent."""
        self.agent_name = "FlowSync Customer Success Agent"
        self.model = GEMINI_MODEL
        self.client = gemini_client
        
        # Define tools for function calling
        self.tools = self._define_tools()
        
        # Track metrics
        self.metrics = {
            "messages_processed": 0,
            "escalations": 0,
            "avg_response_time_ms": 0,
        }
    
    def _define_tools(self) -> list:
        """
        Define tools for OpenAI function calling.
        
        Returns:
            List of tool definitions in OpenAI format
        """
        return [
            {
                "type": "function",
                "function": {
                    "name": "search_knowledge_base",
                    "description": "Search FlowSync product documentation for relevant information. Use when customer asks how-to questions or needs product information.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "Search query - keywords from customer's question"
                            }
                        },
                        "required": ["query"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "create_ticket",
                    "description": "Create a new support ticket to track the customer interaction. Always call this first when processing a new message.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "customer_id": {
                                "type": "string",
                                "description": "Customer identifier (email or phone)"
                            },
                            "issue": {
                                "type": "string",
                                "description": "Brief description of the customer's issue"
                            },
                            "priority": {
                                "type": "string",
                                "enum": ["low", "medium", "high", "critical"],
                                "description": "Issue priority level"
                            },
                            "channel": {
                                "type": "string",
                                "enum": ["email", "whatsapp", "web_form"],
                                "description": "Channel the message came from"
                            }
                        },
                        "required": ["customer_id", "issue", "priority", "channel"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_customer_history",
                    "description": "Get the customer's past interactions and conversation history. Use to personalize responses for returning customers.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "customer_id": {
                                "type": "string",
                                "description": "Customer identifier"
                            }
                        },
                        "required": ["customer_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "escalate_to_human",
                    "description": "Escalate the ticket to human support. Use when customer is angry, requests human help, or issue requires specialist knowledge.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "ticket_id": {
                                "type": "string",
                                "description": "The ticket ID to escalate"
                            },
                            "reason": {
                                "type": "string",
                                "description": "Reason for escalation (e.g., 'angry customer', 'billing issue', 'security concern')"
                            }
                        },
                        "required": ["ticket_id", "reason"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "send_response",
                    "description": "Send a response to the customer via their channel. Call this after generating the response content.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "ticket_id": {
                                "type": "string",
                                "description": "The ticket ID to respond to"
                            },
                            "message": {
                                "type": "string",
                                "description": "The response message to send"
                            },
                            "channel": {
                                "type": "string",
                                "enum": ["email", "whatsapp", "web_form"],
                                "description": "Channel to send the response through"
                            }
                        },
                        "required": ["ticket_id", "message", "channel"]
                    }
                }
            },
        ]
    
    def _analyze_sentiment(self, text: str) -> str:
        """
        Analyze sentiment of customer message.
        
        Args:
            text: Message text
            
        Returns:
            Sentiment: positive, neutral, concerned, frustrated, or angry
        """
        text_lower = text.lower()
        
        # Check for angry indicators
        angry_patterns = [
            "unacceptable", "useless", "terrible", "horrible",
            "worst", "hate", "!!!", "ridiculous", "incompetent"
        ]
        if any(p in text_lower for p in angry_patterns):
            return "angry"
        
        # Check for frustrated indicators
        frustrated_patterns = [
            "frustrated", "annoyed", "irritated", "again", "still not",
            "third time", "never works", "broken", "useless"
        ]
        if any(p in text_lower for p in frustrated_patterns):
            return "frustrated"
        
        # Check for concerned indicators
        concerned_patterns = [
            "worried", "concerned", "issue", "problem", "help",
            "not working", "can't", "unable to"
        ]
        if any(p in text_lower for p in concerned_patterns):
            return "concerned"
        
        # Check for positive indicators
        positive_patterns = [
            "great", "awesome", "excellent", "thank", "love",
            "appreciate", "happy", "pleased", "wonderful"
        ]
        if any(p in text_lower for p in positive_patterns):
            return "positive"
        
        return "neutral"
    
    def _should_escalate(self, message: dict, sentiment: str) -> tuple:
        """
        Determine if escalation is needed.
        
        Args:
            message: Customer message dict
            sentiment: Analyzed sentiment
            
        Returns:
            Tuple of (should_escalate: bool, reason: str)
        """
        text_lower = message.get("message", "").lower()
        subject_lower = message.get("subject", "").lower()
        full_text = f"{text_lower} {subject_lower}"
        
        # Critical escalations
        critical_patterns = [
            "security breach", "data breach", "unauthorized access",
            "legal", "lawsuit", "attorney", "sue",
            "service down", "outage", "platform down"
        ]
        for pattern in critical_patterns:
            if pattern in full_text:
                return True, f"Critical issue: {pattern}"
        
        # Churn risk
        churn_patterns = [
            "cancel", "churn", "switching to", "competitor",
            "asana", "monday", "disappointed", "unacceptable"
        ]
        for pattern in churn_patterns:
            if pattern in full_text:
                return True, f"Churn risk: {pattern}"
        
        # Sentiment-based escalation
        if sentiment in ["angry", "frustrated"]:
            return True, f"Negative sentiment: {sentiment}"
        
        # Explicit human request
        if any(p in full_text for p in [
            "speak to human", "talk to person", "real person",
            "human agent", "manager", "supervisor"
        ]):
            return True, "Customer requested human"
        
        return False, ""
    
    async def _call_llm(self, messages: list, tools: list = None) -> dict:
        """
        Call the LLM with optional tool calling.
        
        Args:
            messages: List of message dicts with role and content
            tools: Optional list of tool definitions
            
        Returns:
            Response dict with content and any tool calls
        """
        try:
            # Build API call
            api_params = {
                "model": self.model,
                "messages": messages,
                "max_tokens": 500,
                "temperature": 0.7,
            }
            
            if tools:
                api_params["tools"] = tools
                api_params["tool_choice"] = "auto"
            
            response = await self.client.chat.completions.create(**api_params)
            
            message = response.choices[0].message
            
            result = {
                "content": message.content or "",
                "tool_calls": [],
            }
            
            # Parse tool calls if present
            if hasattr(message, "tool_calls") and message.tool_calls:
                for tc in message.tool_calls:
                    result["tool_calls"].append({
                        "id": tc.id,
                        "name": tc.function.name,
                        "arguments": json.loads(tc.function.arguments),
                    })
            
            return result
            
        except Exception as e:
            print(f"LLM call error: {e}")
            return {
                "content": f"I apologize, but I'm experiencing technical difficulties. Your message has been logged and a team member will respond shortly. Ticket reference will be provided via {messages[-1].get('channel', 'your channel')}.",
                "tool_calls": [],
            }
    
    async def process_message(self, message: dict) -> dict:
        """
        Process a customer message and generate response.
        
        Args:
            message: Message dict with:
                - channel: email, whatsapp, or web_form
                - customer_email: Customer email (or empty for WhatsApp)
                - customer_name: Customer name
                - subject: Message subject
                - message: Message content
                
        Returns:
            Result dict with:
                - response: Formatted response text
                - channel: Channel used
                - escalated: Whether escalated
                - escalation_reason: Reason if escalated
                - sentiment: Detected sentiment
                - ticket_id: Generated ticket ID
        """
        start_time = datetime.now()
        
        # Extract message details
        channel = message.get("channel", "web_form")
        customer_email = message.get("customer_email", "")
        customer_name = message.get("customer_name", "Valued Customer")
        subject = message.get("subject", "")
        message_content = message.get("message", "")
        
        # Create customer ID
        customer_id = f"email:{customer_email}" if customer_email else f"unknown:{customer_name}"
        
        # Analyze sentiment
        sentiment = self._analyze_sentiment(message_content)
        
        # Check for escalation
        should_escalate, escalation_reason = self._should_escalate(message, sentiment)
        
        # Create ticket
        priority = "critical" if "urgent" in message_content.lower() else \
                   "high" if should_escalate else "medium"
        
        ticket_result = await create_ticket(
            customer_id=customer_id,
            issue=f"{subject}: {message_content[:200]}",
            priority=priority,
            channel=channel
        )
        
        # Extract ticket ID from result
        ticket_id = ticket_result.replace("Ticket created: ", "").split(" ")[0]
        
        # If escalation needed, handle it
        if should_escalate:
            escalation_result = await escalate_to_human(ticket_id, escalation_reason)
            
            # Format escalation response for channel
            response_result = await send_response(ticket_id, escalation_result, channel)
            
            formatted = format_for_channel(
                escalation_result, channel, customer_name, ticket_id, is_escalation=True
            )
            
            self.metrics["messages_processed"] += 1
            self.metrics["escalations"] += 1
            
            return {
                "response": formatted["formatted_response"],
                "channel": channel,
                "escalated": True,
                "escalation_reason": escalation_reason,
                "sentiment": sentiment,
                "ticket_id": ticket_id,
                "processing_time_ms": (datetime.now() - start_time).total_seconds() * 1000,
            }
        
        # Get customer history for context
        history = await get_customer_history(customer_id)
        
        # Search knowledge base
        kb_query = f"{subject} {message_content}"
        kb_result = await search_knowledge_base(kb_query)
        
        # Build conversation for LLM
        system_message = {
            "role": "system",
            "content": CUSTOMER_SUCCESS_SYSTEM_PROMPT
        }
        
        user_message = {
            "role": "user",
            "content": f"""Customer: {customer_name}
Channel: {channel}
Subject: {subject}
Message: {message_content}

Customer History:
{history}

Knowledge Base Results:
{kb_result}

Please provide a helpful response following the channel guidelines in the system prompt."""
        }
        
        # Call LLM
        llm_result = await self._call_llm(
            messages=[system_message, user_message],
            tools=None  # Tools already executed manually
        )
        
        response_content = llm_result["content"]
        
        # Format response for channel
        formatted = format_for_channel(
            response_content, channel, customer_name, ticket_id
        )
        
        # Send response
        await send_response(ticket_id, formatted["formatted_response"], channel)
        
        # Update metrics
        self.metrics["messages_processed"] += 1
        processing_time = (datetime.now() - start_time).total_seconds() * 1000
        self.metrics["avg_response_time_ms"] = (
            self.metrics["avg_response_time_ms"] * (self.metrics["messages_processed"] - 1) + 
            processing_time
        ) / self.metrics["messages_processed"]
        
        return {
            "response": formatted["formatted_response"],
            "channel": channel,
            "escalated": False,
            "escalation_reason": None,
            "sentiment": sentiment,
            "ticket_id": ticket_id,
            "processing_time_ms": processing_time,
        }
    
    def process_message_sync(self, message: dict) -> dict:
        """
        Synchronous wrapper for process_message.
        
        Args:
            message: Message dict
            
        Returns:
            Result dict
        """
        return asyncio.run(self.process_message(message))
    
    def get_metrics(self) -> dict:
        """
        Get agent performance metrics.
        
        Returns:
            Metrics dict
        """
        return self.metrics.copy()


# =============================================================================
# Convenience Function
# =============================================================================

def process_customer_message(message: dict) -> dict:
    """
    Process a customer message using the production agent.
    
    Args:
        message: Dict with channel, customer_email, customer_name, 
                 subject, and message
        
    Returns:
        Result dict with response, channel, escalated, etc.
    """
    agent = ProductionCustomerSuccessAgent()
    return agent.process_message_sync(message)


# =============================================================================
# Direct Testing
# =============================================================================

if __name__ == "__main__":
    # Quick test
    test_message = {
        "channel": "email",
        "customer_email": "test@example.com",
        "customer_name": "Test User",
        "subject": "Help with password reset",
        "message": "I forgot my password and can't log in. Can you help?",
    }
    
    print("Testing Production Customer Success Agent...")
    result = process_customer_message(test_message)
    
    print(f"\nChannel: {result['channel']}")
    print(f"Escalated: {result['escalated']}")
    print(f"Sentiment: {result['sentiment']}")
    print(f"Ticket ID: {result['ticket_id']}")
    print(f"Response preview: {result['response'][:200]}...")
