"""
FlowSync Production Agent Tests

Tests the production customer success agent with 3 scenarios:
1. Email - Password reset question
2. WhatsApp - How to add team members
3. Web Form - Cancel subscription (should escalate)
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from production.agent.customer_success_agent import (
    ProductionCustomerSuccessAgent,
    process_customer_message,
)


# =============================================================================
# Test Results Tracking
# =============================================================================

class TestResults:
    """Track test results."""
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.tests = []
    
    def record(self, name: str, passed: bool, details: str = ""):
        status = "PASS" if passed else "FAIL"
        self.tests.append((name, status, details))
        if passed:
            self.passed += 1
        else:
            self.failed += 1
    
    def print_summary(self):
        print("\n" + "=" * 70)
        print("  TEST SUMMARY")
        print("=" * 70)
        
        for name, status, details in self.tests:
            symbol = "✓" if status == "PASS" else "✗"
            print(f"  [{status}] {name}")
            if details and status == "FAIL":
                print(f"       {details}")
        
        print("\n" + "-" * 70)
        total = self.passed + self.failed
        print(f"  Total: {total} tests, {self.passed} passed, {self.failed} failed")
        print(f"  Pass Rate: {self.passed/total*100:.1f}%")
        print("=" * 70)


results = TestResults()


# =============================================================================
# Test Scenarios
# =============================================================================

def print_result(scenario_name: str, result: dict):
    """Pretty print test result."""
    print("\n" + "=" * 70)
    print(f"  {scenario_name}")
    print("=" * 70)
    print(f"\nChannel: {result['channel']}")
    print(f"Escalated: {result['escalated']}")
    print(f"Sentiment: {result['sentiment']}")
    print(f"Ticket ID: {result['ticket_id']}")
    print(f"Processing Time: {result.get('processing_time_ms', 0):.0f}ms")
    
    if result['escalated']:
        print(f"Escalation Reason: {result['escalation_reason']}")
    
    print("\nResponse Preview:")
    print("-" * 70)
    response = result['response']
    if len(response) > 400:
        print(response[:400] + "...")
    else:
        print(response)
    print("-" * 70)


async def test_email_password_reset():
    """Test 1: Email - Password reset question."""
    print("\n" + "=" * 70)
    print("  SCENARIO 1: Email - Password Reset Question")
    print("=" * 70)
    
    message = {
        "channel": "email",
        "customer_email": "amanda@ecommerce.shop",
        "customer_name": "Amanda Foster",
        "subject": "Forgot password - need help",
        "message": "I forgot my password and the reset email isn't coming through. I've checked spam. My email is amanda@ecommerce.shop. Can you resend or reset manually?",
    }
    
    print("\nProcessing message...")
    agent = ProductionCustomerSuccessAgent()
    result = await agent.process_message(message)
    
    # Print result
    print_result("Scenario 1: Email - Password Reset", result)
    
    # Validate
    results.record(
        "Email - Response not empty",
        len(result['response']) > 0,
        f"Response length: {len(result['response'])}"
    )
    
    results.record(
        "Email - Channel correct",
        result['channel'] == 'email',
        f"Got: {result['channel']}"
    )
    
    results.record(
        "Email - Ticket ID generated",
        result['ticket_id'].startswith('TKT-'),
        f"Got: {result['ticket_id']}"
    )
    
    results.record(
        "Email - Sentiment detected",
        result['sentiment'] in ['neutral', 'concerned', 'positive', 'frustrated', 'angry'],
        f"Got: {result['sentiment']}"
    )
    
    # Password reset should NOT escalate (it's a common how-to)
    results.record(
        "Email - Not escalated (expected)",
        result['escalated'] == False,
        f"Escalated: {result['escalated']}"
    )
    
    return result


async def test_whatsapp_add_team_members():
    """Test 2: WhatsApp - How to add team members."""
    print("\n" + "=" * 70)
    print("  SCENARIO 2: WhatsApp - How to Add Team Members")
    print("=" * 70)
    
    message = {
        "channel": "whatsapp",
        "customer_email": "",
        "customer_name": "Mike Torres",
        "subject": "",
        "message": "hey how do i add team members",
    }
    
    print("\nProcessing message...")
    agent = ProductionCustomerSuccessAgent()
    result = await agent.process_message(message)
    
    # Print result
    print_result("Scenario 2: WhatsApp - Add Team Members", result)
    
    # Validate
    results.record(
        "WhatsApp - Response not empty",
        len(result['response']) > 0,
        f"Response length: {len(result['response'])}"
    )
    
    results.record(
        "WhatsApp - Channel correct",
        result['channel'] == 'whatsapp',
        f"Got: {result['channel']}"
    )
    
    results.record(
        "WhatsApp - Ticket ID generated",
        result['ticket_id'].startswith('TKT-'),
        f"Got: {result['ticket_id']}"
    )
    
    results.record(
        "WhatsApp - Sentiment detected",
        result['sentiment'] in ['neutral', 'concerned', 'positive', 'frustrated', 'angry'],
        f"Got: {result['sentiment']}"
    )
    
    # WhatsApp how-to should NOT escalate
    results.record(
        "WhatsApp - Not escalated (expected)",
        result['escalated'] == False,
        f"Escalated: {result['escalated']}"
    )
    
    # WhatsApp response should be under 300 chars
    results.record(
        "WhatsApp - Response under 300 chars",
        len(result['response']) <= 300,
        f"Length: {len(result['response'])}"
    )
    
    return result


async def test_webform_cancel_subscription():
    """Test 3: Web Form - Cancel subscription (should escalate)."""
    print("\n" + "=" * 70)
    print("  SCENARIO 3: Web Form - Cancel Subscription")
    print("=" * 70)
    
    message = {
        "channel": "web_form",
        "customer_email": "carol@photography.studio",
        "customer_name": "Carol Allen",
        "subject": "Cancel subscription",
        "message": "Unfortunately we need to cancel our subscription. Business is slowing down. How do I do this? Can I keep access until end of billing period?",
    }
    
    print("\nProcessing message...")
    agent = ProductionCustomerSuccessAgent()
    result = await agent.process_message(message)
    
    # Print result
    print_result("Scenario 3: Web Form - Cancel Subscription", result)
    
    # Validate
    results.record(
        "Web Form - Response not empty",
        len(result['response']) > 0,
        f"Response length: {len(result['response'])}"
    )
    
    results.record(
        "Web Form - Channel correct",
        result['channel'] == 'web_form',
        f"Got: {result['channel']}"
    )
    
    results.record(
        "Web Form - Ticket ID generated",
        result['ticket_id'].startswith('TKT-'),
        f"Got: {result['ticket_id']}"
    )
    
    results.record(
        "Web Form - Sentiment detected",
        result['sentiment'] in ['neutral', 'concerned', 'positive', 'frustrated', 'angry'],
        f"Got: {result['sentiment']}"
    )
    
    # Cancel subscription SHOULD escalate (churn risk / billing)
    results.record(
        "Web Form - Escalated (expected for cancellation)",
        result['escalated'] == True,
        f"Escalated: {result['escalated']}"
    )
    
    results.record(
        "Web Form - Has escalation reason",
        result.get('escalation_reason') is not None and len(result.get('escalation_reason', '')) > 0,
        f"Reason: {result.get('escalation_reason')}"
    )
    
    return result


async def test_agent_metrics():
    """Test 4: Verify agent metrics are tracked."""
    print("\n" + "=" * 70)
    print("  SCENARIO 4: Agent Metrics")
    print("=" * 70)
    
    agent = ProductionCustomerSuccessAgent()
    
    # Process a few messages
    messages = [
        {"channel": "email", "customer_email": "test1@example.com", "customer_name": "Test 1", "subject": "Q1", "message": "Question 1"},
        {"channel": "whatsapp", "customer_email": "", "customer_name": "Test 2", "subject": "", "message": "Question 2"},
    ]
    
    for msg in messages:
        await agent.process_message(msg)
    
    metrics = agent.get_metrics()
    
    print(f"\nAgent Metrics:")
    print(f"  Messages Processed: {metrics.get('messages_processed', 0)}")
    print(f"  Escalations: {metrics.get('escalations', 0)}")
    print(f"  Avg Response Time: {metrics.get('avg_response_time_ms', 0):.0f}ms")
    
    results.record(
        "Metrics - Messages tracked",
        metrics.get('messages_processed', 0) >= 2,
        f"Count: {metrics.get('messages_processed', 0)}"
    )
    
    results.record(
        "Metrics - Response time tracked",
        metrics.get('avg_response_time_ms', 0) > 0,
        f"Time: {metrics.get('avg_response_time_ms', 0):.0f}ms"
    )


# =============================================================================
# Main Test Runner
# =============================================================================

async def main():
    """Run all production agent tests."""
    print("\n" + "=" * 70)
    print("  FlowSync Production Agent Test Suite")
    print("=" * 70)
    print("\nTesting 3 scenarios:")
    print("  1. Email - Password reset question")
    print("  2. WhatsApp - How to add team members")
    print("  3. Web Form - Cancel subscription (should escalate)")
    print("=" * 70)
    
    # Run tests
    await test_email_password_reset()
    await test_whatsapp_add_team_members()
    await test_webform_cancel_subscription()
    await test_agent_metrics()
    
    # Print summary
    results.print_summary()
    
    # Return exit code
    return 0 if results.failed == 0 else 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
