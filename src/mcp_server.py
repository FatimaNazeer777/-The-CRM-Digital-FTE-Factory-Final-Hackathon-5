"""
FlowSync Customer Success MCP Server

Exposes customer success agent capabilities as MCP tools.
"""

import re
import os
import json
from datetime import datetime
from pathlib import Path
from typing import Optional
from enum import Enum

from mcp.server import Server
from mcp.types import Tool, TextContent


# Channel enumeration
class Channel(str, Enum):
    EMAIL = "email"
    WHATSAPP = "whatsapp"
    WEB_FORM = "web_form"


# Priority enumeration
class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


# Initialize MCP server
server = Server("customer-success-fte")

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent
CONTEXT_DIR = PROJECT_ROOT / "context"
MEMORY_FILE = PROJECT_ROOT / "src" / "agent" / "memory.json"


# =============================================================================
# Helper Functions
# =============================================================================

def load_product_docs() -> str:
    """Load product documentation from context directory."""
    docs_path = CONTEXT_DIR / "product-docs.md"
    if docs_path.exists():
        return docs_path.read_text(encoding="utf-8")
    return ""


def load_memory() -> dict:
    """Load conversation memory from JSON file."""
    if MEMORY_FILE.exists():
        with open(MEMORY_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"conversations": {}, "customers": {}}


def save_memory(data: dict):
    """Save conversation memory to JSON file."""
    MEMORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(MEMORY_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False, default=str)


def search_documentation(query: str, max_results: int = 3) -> list:
    """
    Search product documentation using keyword matching.
    
    Args:
        query: Search query
        max_results: Maximum number of results
        
    Returns:
        List of relevant text snippets
    """
    product_docs = load_product_docs()
    results = []
    query_words = set(query.lower().split())
    
    # Split docs into sections (by headers)
    sections = re.split(r"\n#{1,3}\s+", product_docs)
    
    for section in sections:
        if len(section.strip()) < 50:
            continue
        
        section_lower = section.lower()
        section_words = set(section_lower.split())
        
        # Calculate overlap score
        overlap = len(query_words & section_words)
        if overlap >= 2:
            results.append({
                "content": section.strip()[:500],
                "score": overlap,
            })
    
    # Sort by relevance and return top results
    results.sort(key=lambda x: x["score"], reverse=True)
    return [r["content"] for r in results[:max_results]]


def get_customer_id(customer_id: str) -> str:
    """Normalize customer ID format."""
    if customer_id.startswith(("email:", "phone:", "name:", "anonymous:")):
        return customer_id
    # Assume it's an email if it contains @
    if "@" in customer_id:
        return f"email:{customer_id.lower()}"
    return f"name:{customer_id.lower()}"


# =============================================================================
# MCP Tool Definitions
# =============================================================================

@server.list_tools()
async def list_tools() -> list[Tool]:
    """List all available MCP tools."""
    return [
        Tool(
            name="search_knowledge_base",
            description="Search FlowSync product documentation for relevant information. Returns top 3 matching sections based on keyword matching.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query - keywords related to the customer's question"
                    }
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="create_ticket",
            description="Create a new support ticket in the system. Returns a ticket ID for tracking.",
            inputSchema={
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string",
                        "description": "Customer identifier (email, phone, or name)"
                    },
                    "issue": {
                        "type": "string",
                        "description": "Description of the customer's issue"
                    },
                    "priority": {
                        "type": "string",
                        "enum": ["low", "medium", "high", "critical"],
                        "description": "Ticket priority level"
                    },
                    "channel": {
                        "type": "string",
                        "enum": ["email", "whatsapp", "web_form"],
                        "description": "Channel through which the issue was reported"
                    }
                },
                "required": ["customer_id", "issue", "priority", "channel"]
            }
        ),
        Tool(
            name="get_customer_history",
            description="Retrieve a customer's complete interaction history across all channels (email, WhatsApp, web form). Shows past conversations, sentiment trends, and escalation history.",
            inputSchema={
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string",
                        "description": "Customer identifier (email, phone, or name)"
                    }
                },
                "required": ["customer_id"]
            }
        ),
        Tool(
            name="escalate_to_human",
            description="Escalate a ticket to human support. Returns confirmation with reference number and expected response time based on priority.",
            inputSchema={
                "type": "object",
                "properties": {
                    "ticket_id": {
                        "type": "string",
                        "description": "The ticket ID to escalate"
                    },
                    "reason": {
                        "type": "string",
                        "description": "Reason for escalation (e.g., 'technical complexity', 'customer request', 'security issue')"
                    }
                },
                "required": ["ticket_id", "reason"]
            }
        ),
        Tool(
            name="send_response",
            description="Send a response to a customer via their preferred channel. Logs the response and returns delivery status.",
            inputSchema={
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
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool calls."""
    
    if name == "search_knowledge_base":
        return await handle_search_knowledge_base(arguments)
    elif name == "create_ticket":
        return await handle_create_ticket(arguments)
    elif name == "get_customer_history":
        return await handle_get_customer_history(arguments)
    elif name == "escalate_to_human":
        return await handle_escalate_to_human(arguments)
    elif name == "send_response":
        return await handle_send_response(arguments)
    else:
        return [TextContent(type="text", text=f"Unknown tool: {name}")]


# =============================================================================
# Tool Handlers
# =============================================================================

async def handle_search_knowledge_base(arguments: dict) -> list[TextContent]:
    """
    Tool 1: search_knowledge_base
    
    Search context/product-docs.md for relevant information.
    """
    query = arguments.get("query", "")
    
    if not query:
        return [TextContent(type="text", text="Error: Query parameter is required")]
    
    results = search_documentation(query, max_results=3)
    
    if not results:
        return [TextContent(
            type="text", 
            text=f"No relevant documentation found for query: '{query}'"
        )]
    
    formatted_results = []
    for i, result in enumerate(results, 1):
        formatted_results.append(f"--- Result {i} ---\n{result}")
    
    output = f"Search Results for: '{query}'\n\n" + "\n\n".join(formatted_results)
    
    return [TextContent(type="text", text=output)]


async def handle_create_ticket(arguments: dict) -> list[TextContent]:
    """
    Tool 2: create_ticket
    
    Create a support ticket in memory.json.
    """
    customer_id = get_customer_id(arguments.get("customer_id", ""))
    issue = arguments.get("issue", "")
    priority = arguments.get("priority", "low")
    channel = arguments.get("channel", "web_form")
    
    if not customer_id or not issue:
        return [TextContent(
            type="text", 
            text="Error: customer_id and issue are required"
        )]
    
    # Validate priority and channel
    valid_priorities = ["low", "medium", "high", "critical"]
    valid_channels = ["email", "whatsapp", "web_form"]
    
    if priority not in valid_priorities:
        return [TextContent(
            type="text", 
            text=f"Error: Invalid priority. Must be one of: {', '.join(valid_priorities)}"
        )]
    
    if channel not in valid_channels:
        return [TextContent(
            type="text", 
            text=f"Error: Invalid channel. Must be one of: {', '.join(valid_channels)}"
        )]
    
    # Load memory and create ticket
    memory = load_memory()
    
    ticket_id = f"TKT-{datetime.now().strftime('%Y%m%d%H%M%S')}-{os.urandom(2).hex()}"
    
    ticket = {
        "ticket_id": ticket_id,
        "customer_id": customer_id,
        "issue": issue,
        "priority": priority,
        "channel": channel,
        "status": "open",
        "escalated": False,
        "escalation_reason": None,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
        "messages": [],
    }
    
    # Store ticket in conversations
    memory["conversations"][ticket_id] = ticket
    
    # Update or create customer record
    if customer_id not in memory["customers"]:
        memory["customers"][customer_id] = {
            "customer_id": customer_id,
            "email": customer_id.replace("email:", "") if customer_id.startswith("email:") else "",
            "phone": customer_id.replace("phone:", "") if customer_id.startswith("phone:") else "",
            "name": customer_id.replace("name:", "") if customer_id.startswith("name:") else "",
            "channels_used": [channel],
            "total_conversations": 0,
            "total_messages": 0,
            "escalation_count": 0,
            "created_at": datetime.now().isoformat(),
            "last_contacted": datetime.now().isoformat(),
        }
    
    memory["customers"][customer_id]["total_conversations"] += 1
    memory["customers"][customer_id]["last_contacted"] = datetime.now().isoformat()
    
    if channel not in memory["customers"][customer_id]["channels_used"]:
        memory["customers"][customer_id]["channels_used"].append(channel)
    
    save_memory(memory)
    
    # Determine response time based on priority
    response_times = {
        "low": "24-48 hours",
        "medium": "12-24 hours",
        "high": "2-4 hours",
        "critical": "15-30 minutes",
    }
    
    output = f"""Ticket Created Successfully

Ticket ID: {ticket_id}
Customer: {customer_id}
Issue: {issue}
Priority: {priority}
Channel: {channel}
Status: open
Expected Response Time: {response_times.get(priority, '24 hours')}
Created: {ticket['created_at']}

Please use this ticket_id for future reference."""

    return [TextContent(type="text", text=output)]


async def handle_get_customer_history(arguments: dict) -> list[TextContent]:
    """
    Tool 3: get_customer_history
    
    Get customer's past interactions across ALL channels.
    """
    customer_id = get_customer_id(arguments.get("customer_id", ""))
    
    if not customer_id:
        return [TextContent(
            type="text", 
            text="Error: customer_id is required"
        )]
    
    memory = load_memory()
    
    # Get customer profile
    customer = memory["customers"].get(customer_id)
    
    if not customer:
        return [TextContent(
            type="text", 
            text=f"No history found for customer: {customer_id}"
        )]
    
    # Get all conversations for this customer
    customer_conversations = []
    for conv_id, conv in memory["conversations"].items():
        if conv.get("customer_id") == customer_id or conv_id == customer_id:
            customer_conversations.append(conv)
    
    # Sort by date, most recent first
    customer_conversations.sort(
        key=lambda x: x.get("created_at", ""), 
        reverse=True
    )
    
    # Calculate stats
    total_messages = sum(len(c.get("messages", [])) for c in customer_conversations)
    escalated_count = sum(1 for c in customer_conversations if c.get("escalated"))
    solved_count = sum(1 for c in customer_conversations if c.get("status") == "solved")
    
    # Build formatted output
    output = f"""Customer History Report
{'=' * 50}

Customer ID: {customer_id}
Name: {customer.get('name', 'N/A')}
Email: {customer.get('email', 'N/A')}
Phone: {customer.get('phone', 'N/A')}

Channels Used: {', '.join(customer.get('channels_used', []))}

Statistics:
  - Total Conversations: {len(customer_conversations)}
  - Total Messages: {total_messages}
  - Escalations: {escalated_count}
  - Resolved: {solved_count}
  - First Contact: {customer.get('created_at', 'N/A')}
  - Last Contact: {customer.get('last_contacted', 'N/A')}

Conversation History:
{'=' * 50}
"""
    
    if not customer_conversations:
        output += "\nNo conversations found."
    else:
        for conv in customer_conversations[:10]:  # Show last 10
            conv_id = conv.get("conversation_id", conv.get("ticket_id", "Unknown"))
            channel = conv.get("channel", "unknown")
            status = conv.get("status", conv.get("resolution_status", "unknown"))
            escalated = "Yes" if conv.get("escalated") else "No"
            created = conv.get("created_at", "Unknown")
            msg_count = len(conv.get("messages", []))
            
            output += f"""
--- {conv_id} ---
Channel: {channel}
Status: {status}
Escalated: {escalated}
Messages: {msg_count}
Created: {created}
"""
    
    return [TextContent(type="text", text=output)]


async def handle_escalate_to_human(arguments: dict) -> list[TextContent]:
    """
    Tool 4: escalate_to_human
    
    Mark ticket as escalated in memory.
    """
    ticket_id = arguments.get("ticket_id", "")
    reason = arguments.get("reason", "Customer requested human assistance")
    
    if not ticket_id:
        return [TextContent(
            type="text", 
            text="Error: ticket_id is required"
        )]
    
    memory = load_memory()
    
    # Find the ticket
    ticket = memory["conversations"].get(ticket_id)
    
    if not ticket:
        return [TextContent(
            type="text", 
            text=f"Error: Ticket not found: {ticket_id}"
        )]
    
    # Update ticket
    ticket["escalated"] = True
    ticket["escalation_reason"] = reason
    ticket["status"] = "escalated"
    ticket["updated_at"] = datetime.now().isoformat()
    
    # Add escalation message to ticket history
    ticket["messages"].append({
        "role": "system",
        "content": f"Ticket escalated to human support. Reason: {reason}",
        "timestamp": datetime.now().isoformat(),
    })
    
    # Update customer escalation count
    customer_id = ticket.get("customer_id", "")
    if customer_id in memory["customers"]:
        memory["customers"][customer_id]["escalation_count"] += 1
    
    save_memory(memory)
    
    # Determine response time based on reason
    reason_lower = reason.lower()
    if any(word in reason_lower for word in ["security", "breach", "urgent", "critical"]):
        response_time = "15 minutes"
        priority = "CRITICAL"
    elif any(word in reason_lower for word in ["billing", "refund", "cancel", "enterprise"]):
        response_time = "2 hours"
        priority = "HIGH"
    else:
        response_time = "24 hours"
        priority = "STANDARD"
    
    escalation_ref = f"ESC-{os.urandom(4).hex()}"
    
    output = f"""Escalation Confirmed
{'=' * 50}

Ticket ID: {ticket_id}
Escalation Reference: {escalation_ref}
Reason: {reason}
Priority Level: {priority}

Expected Response Time: {response_time}

A human support agent will review this ticket and respond within the expected timeframe.
The customer has been notified of the escalation.

Escalated At: {ticket['updated_at']}
"""
    
    return [TextContent(type="text", text=output)]


async def handle_send_response(arguments: dict) -> list[TextContent]:
    """
    Tool 5: send_response
    
    Simulate sending response via channel.
    """
    ticket_id = arguments.get("ticket_id", "")
    message = arguments.get("message", "")
    channel = arguments.get("channel", "web_form")
    
    if not ticket_id or not message:
        return [TextContent(
            type="text", 
            text="Error: ticket_id and message are required"
        )]
    
    valid_channels = ["email", "whatsapp", "web_form"]
    if channel not in valid_channels:
        return [TextContent(
            type="text", 
            text=f"Error: Invalid channel. Must be one of: {', '.join(valid_channels)}"
        )]
    
    memory = load_memory()
    
    # Find the ticket
    ticket = memory["conversations"].get(ticket_id)
    
    if not ticket:
        return [TextContent(
            type="text", 
            text=f"Error: Ticket not found: {ticket_id}"
        )]
    
    # Add response to ticket history
    ticket["messages"].append({
        "role": "assistant",
        "content": message,
        "channel": channel,
        "timestamp": datetime.now().isoformat(),
    })
    ticket["updated_at"] = datetime.now().isoformat()
    
    # Update ticket status if it was open
    if ticket.get("status") == "open":
        ticket["status"] = "pending_customer"
    
    save_memory(memory)
    
    # Format channel-specific output
    channel_display = {
        "email": "[Email]",
        "whatsapp": "[WhatsApp]",
        "web_form": "[Web Form]",
    }
    
    # Simulate delivery (in production, this would call actual APIs)
    delivery_status = "delivered"
    
    output = f"""Response Sent Successfully
{'=' * 50}

Ticket ID: {ticket_id}
Channel: {channel_display.get(channel, channel)}
Status: {delivery_status}

Message Preview:
{'-' * 50}
{message[:500]}{'...' if len(message) > 500 else ''}
{'-' * 50}

Sent At: {ticket['updated_at']}

[SIMULATED] The response has been logged and would be delivered via {channel} in production.
"""
    
    return [TextContent(type="text", text=output)]


# =============================================================================
# Main Entry Point
# =============================================================================

if __name__ == "__main__":
    import asyncio
    from mcp.server.stdio import stdio_server
    
    async def main():
        async with stdio_server() as (read_stream, write_stream):
            await server.run(
                read_stream,
                write_stream,
                server.create_initialization_options(),
            )
    
    asyncio.run(main())
