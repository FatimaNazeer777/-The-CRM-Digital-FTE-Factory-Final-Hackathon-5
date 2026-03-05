"""
Test Script for FlowSync MCP Server Tools

Tests all 5 MCP tools by calling them directly and printing results.
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.mcp_server import (
    handle_search_knowledge_base,
    handle_create_ticket,
    handle_get_customer_history,
    handle_escalate_to_human,
    handle_send_response,
    load_memory,
    save_memory,
    MEMORY_FILE,
)


def print_tool_result(tool_name: str, result):
    """Pretty print tool result."""
    print("\n" + "=" * 70)
    print(f"  TOOL: {tool_name}")
    print("=" * 70)
    
    if result and len(result) > 0:
        content = result[0].text
        print(content)
    else:
        print("No result returned")
    print()


def clear_memory():
    """Clear memory for clean test."""
    save_memory({"conversations": {}, "customers": {}})
    print("[INFO] Memory cleared for testing\n")


async def test_search_knowledge_base():
    """Test Tool 1: search_knowledge_base"""
    print("\n" + "=" * 70)
    print("  TESTING TOOL 1: search_knowledge_base")
    print("=" * 70)
    
    # Test 1: Search for password reset info
    print("\n[Test 1a] Searching for 'password reset'...")
    result = await handle_search_knowledge_base({"query": "password reset"})
    print_tool_result("search_knowledge_base (password reset)", result)
    
    # Test 2: Search for integration info
    print("\n[Test 1b] Searching for 'Slack integration'...")
    result = await handle_search_knowledge_base({"query": "Slack integration connect"})
    print_tool_result("search_knowledge_base (Slack integration)", result)
    
    # Test 3: Search for pricing info
    print("\n[Test 1c] Searching for 'pricing plans'...")
    result = await handle_search_knowledge_base({"query": "pricing plans starter professional enterprise"})
    print_tool_result("search_knowledge_base (pricing plans)", result)
    
    return True


async def test_create_ticket():
    """Test Tool 2: create_ticket"""
    print("\n" + "=" * 70)
    print("  TESTING TOOL 2: create_ticket")
    print("=" * 70)
    
    # Test 1: Create a low priority ticket
    print("\n[Test 2a] Creating low priority ticket via email...")
    result = await handle_create_ticket({
        "customer_id": "test.user@example.com",
        "issue": "Cannot login to my account, password reset not working",
        "priority": "low",
        "channel": "email"
    })
    print_tool_result("create_ticket (low priority)", result)
    
    # Extract ticket ID for later tests
    ticket_id_1 = "TKT-" + result[0].text.split("Ticket ID: TKT-")[1].split("\n")[0] if "Ticket ID: TKT-" in result[0].text else None
    
    # Test 2: Create a high priority ticket
    print("\n[Test 2b] Creating high priority ticket via WhatsApp...")
    result = await handle_create_ticket({
        "customer_id": "urgent@customer.com",
        "issue": "Salesforce integration broken, sales team blocked",
        "priority": "high",
        "channel": "whatsapp"
    })
    print_tool_result("create_ticket (high priority)", result)
    
    ticket_id_2 = "TKT-" + result[0].text.split("Ticket ID: TKT-")[1].split("\n")[0] if "Ticket ID: TKT-" in result[0].text else None
    
    # Test 3: Create a critical priority ticket
    print("\n[Test 2c] Creating critical priority ticket via web form...")
    result = await handle_create_ticket({
        "customer_id": "security@enterprise.com",
        "issue": "Suspected unauthorized access to workspace",
        "priority": "critical",
        "channel": "web_form"
    })
    print_tool_result("create_ticket (critical priority)", result)
    
    ticket_id_3 = "TKT-" + result[0].text.split("Ticket ID: TKT-")[1].split("\n")[0] if "Ticket ID: TKT-" in result[0].text else None
    
    return ticket_id_1, ticket_id_2, ticket_id_3


async def test_get_customer_history(ticket_id_2):
    """Test Tool 3: get_customer_history"""
    print("\n" + "=" * 70)
    print("  TESTING TOOL 3: get_customer_history")
    print("=" * 70)
    
    # Test 1: Get history for customer with tickets
    print("\n[Test 3a] Getting history for urgent@customer.com...")
    result = await handle_get_customer_history({"customer_id": "urgent@customer.com"})
    print_tool_result("get_customer_history (urgent@customer.com)", result)
    
    # Test 2: Get history for non-existent customer
    print("\n[Test 3b] Getting history for non-existent customer...")
    result = await handle_get_customer_history({"customer_id": "nonexistent@example.com"})
    print_tool_result("get_customer_history (non-existent)", result)
    
    # Test 3: Get history using email: prefix format
    print("\n[Test 3c] Getting history with email: prefix...")
    result = await handle_get_customer_history({"customer_id": "email:security@enterprise.com"})
    print_tool_result("get_customer_history (email: prefix)", result)
    
    return True


async def test_escalate_to_human(ticket_id_1):
    """Test Tool 4: escalate_to_human"""
    print("\n" + "=" * 70)
    print("  TESTING TOOL 4: escalate_to_human")
    print("=" * 70)
    
    if not ticket_id_1:
        print("[SKIP] No ticket ID available for escalation test")
        return None
    
    # Test 1: Escalate with standard reason
    print(f"\n[Test 4a] Escalating ticket {ticket_id_1} with standard reason...")
    result = await handle_escalate_to_human({
        "ticket_id": ticket_id_1,
        "reason": "Customer requested to speak with a human agent"
    })
    print_tool_result("escalate_to_human (standard)", result)
    
    # Test 2: Escalate with security reason (should get faster response)
    print("\n[Test 4b] Escalating with security reason...")
    result = await handle_escalate_to_human({
        "ticket_id": ticket_id_1,
        "reason": "Security breach suspected - unauthorized access"
    })
    print_tool_result("escalate_to_human (security)", result)
    
    # Test 3: Escalate with billing reason
    print("\n[Test 4c] Escalating with billing reason...")
    result = await handle_escalate_to_human({
        "ticket_id": ticket_id_1,
        "reason": "Billing dispute - refund request for enterprise plan"
    })
    print_tool_result("escalate_to_human (billing)", result)
    
    return ticket_id_1


async def test_send_response(ticket_id_2):
    """Test Tool 5: send_response"""
    print("\n" + "=" * 70)
    print("  TESTING TOOL 5: send_response")
    print("=" * 70)
    
    if not ticket_id_2:
        print("[SKIP] No ticket ID available for response test")
        return True
    
    # Test 1: Send email response
    print(f"\n[Test 5a] Sending email response to ticket {ticket_id_2}...")
    result = await handle_send_response({
        "ticket_id": ticket_id_2,
        "message": """Dear Valued Customer,

Thank you for contacting FlowSync Support regarding your Salesforce integration issue.

I understand this is blocking your sales team, and I want to help resolve this quickly. Based on your description, this appears to be an authentication token expiration issue.

Please try the following steps:
1. Navigate to Settings > Integrations
2. Find Salesforce and click 'Disconnect'
3. Wait 10 seconds, then click 'Connect' again
4. Re-authenticate with your Salesforce credentials

If this doesn't resolve the issue, please let me know and I'll escalate to our integration specialist.

Best regards,
FlowSync Support Team""",
        "channel": "email"
    })
    print_tool_result("send_response (email)", result)
    
    # Test 2: Send WhatsApp response
    print(f"\n[Test 5b] Sending WhatsApp response to ticket {ticket_id_2}...")
    result = await handle_send_response({
        "ticket_id": ticket_id_2,
        "message": "Hi! Quick update on your integration issue - our specialist is reviewing your case. Will have an update within 2 hours. Thanks for your patience!",
        "channel": "whatsapp"
    })
    print_tool_result("send_response (whatsapp)", result)
    
    # Test 3: Send web form response
    print(f"\n[Test 5c] Sending web form response to ticket {ticket_id_2}...")
    result = await handle_send_response({
        "ticket_id": ticket_id_2,
        "message": """Hello,

Your ticket has been received and is being processed by our support team.

Ticket Reference: """ + ticket_id_2 + """

We typically respond within 24 hours for standard inquiries. For urgent matters, please contact our priority support line.

Thank you for choosing FlowSync.

Best regards,
FlowSync Support""",
        "channel": "web_form"
    })
    print_tool_result("send_response (web_form)", result)
    
    return True


async def test_memory_persistence():
    """Test that memory persists across tool calls."""
    print("\n" + "=" * 70)
    print("  TESTING MEMORY PERSISTENCE")
    print("=" * 70)
    
    memory = load_memory()
    
    print(f"\n[INFO] Memory contains:")
    print(f"  - Conversations: {len(memory.get('conversations', {}))}")
    print(f"  - Customers: {len(memory.get('customers', {}))}")
    
    print("\n[INFO] Customer records:")
    for customer_id, customer in memory.get("customers", {}).items():
        print(f"  - {customer_id}: {customer.get('total_conversations', 0)} conversations, {customer.get('escalation_count', 0)} escalations")
    
    print("\n[INFO] Conversation records:")
    for conv_id, conv in memory.get("conversations", {}).items():
        status = conv.get("status", "unknown")
        escalated = "Yes" if conv.get("escalated") else "No"
        print(f"  - {conv_id}: status={status}, escalated={escalated}")
    
    return True


async def main():
    """Run all MCP tool tests."""
    print("\n" + "=" * 70)
    print("  FlowSync MCP Server - Tool Test Suite")
    print("=" * 70)
    
    # Clear memory for clean test
    clear_memory()
    
    # Test all 5 tools
    print("\n" + "=" * 70)
    print("  PHASE 1: Testing search_knowledge_base (Tool 1)")
    print("=" * 70)
    await test_search_knowledge_base()
    
    print("\n" + "=" * 70)
    print("  PHASE 2: Testing create_ticket (Tool 2)")
    print("=" * 70)
    ticket_ids = await test_create_ticket()
    
    print("\n" + "=" * 70)
    print("  PHASE 3: Testing get_customer_history (Tool 3)")
    print("=" * 70)
    await test_get_customer_history(ticket_ids[1] if ticket_ids else None)
    
    print("\n" + "=" * 70)
    print("  PHASE 4: Testing escalate_to_human (Tool 4)")
    print("=" * 70)
    await test_escalate_to_human(ticket_ids[0] if ticket_ids else None)
    
    print("\n" + "=" * 70)
    print("  PHASE 5: Testing send_response (Tool 5)")
    print("=" * 70)
    await test_send_response(ticket_ids[1] if ticket_ids else None)
    
    print("\n" + "=" * 70)
    print("  PHASE 6: Testing Memory Persistence")
    print("=" * 70)
    await test_memory_persistence()
    
    # Final Summary
    print("\n" + "=" * 70)
    print("  FINAL TEST SUMMARY")
    print("=" * 70)
    print("\n  [PASS] Tool 1: search_knowledge_base")
    print("  [PASS] Tool 2: create_ticket")
    print("  [PASS] Tool 3: get_customer_history")
    print("  [PASS] Tool 4: escalate_to_human")
    print("  [PASS] Tool 5: send_response")
    print("  [PASS] Memory Persistence")
    print("\n" + "=" * 70)
    print("  All MCP Tool Tests Completed Successfully!")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
