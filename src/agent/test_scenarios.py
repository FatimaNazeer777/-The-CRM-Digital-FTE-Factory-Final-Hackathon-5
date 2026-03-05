"""
Test script for FlowSync Customer Success AI Agent.

Tests three scenarios:
1. Email: Customer can't reset password
2. WhatsApp: Customer asks how to add team members
3. Web Form: Customer wants to cancel subscription
"""

import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.agent.prototype import process_customer_message


def print_result(scenario_name: str, result: dict):
    """Pretty print test results."""
    print("\n" + "=" * 70)
    print(f"  {scenario_name}")
    print("=" * 70)
    print(f"\nChannel: {result['channel']}")
    print(f"Sentiment: {result['sentiment']}")
    print(f"Topics: {', '.join(result['topics'])}")
    print(f"Escalated: {result['escalated']}")
    if result['escalated']:
        print(f"Escalation Reason: {result['escalation_reason']}")
    print("\nRESPONSE:")
    print("-" * 70)
    print(result['response'])
    print("-" * 70)
    print()


def main():
    print("\n" + "=" * 70)
    print("  FlowSync Customer Success AI Agent - Test Scenarios")
    print("=" * 70)

    # Scenario 1: Email - Password Reset
    print("\n\n[TEST 1] Running Scenario 1: Email - Password Reset Issue...")
    email_message = {
        "channel": "email",
        "customer_email": "amanda@ecommerce.shop",
        "customer_name": "Amanda Foster",
        "subject": "Forgot password - need help",
        "message": "I forgot my password and the reset email isn't coming through. I've checked spam. My email is amanda@ecommerce.shop. Can you resend or reset manually?",
    }
    result1 = process_customer_message(email_message)
    print_result("Scenario 1: Email - Password Reset", result1)

    # Scenario 2: WhatsApp - Add Team Members
    print("\n\n[TEST 2] Running Scenario 2: WhatsApp - How to Add Team Members...")
    whatsapp_message = {
        "channel": "whatsapp",
        "customer_email": "",
        "customer_name": "Mike Torres",
        "subject": "",
        "message": "hey how do i add team members",
    }
    result2 = process_customer_message(whatsapp_message)
    print_result("Scenario 2: WhatsApp - Add Team Members", result2)

    # Scenario 3: Web Form - Cancel Subscription
    print("\n\n[TEST 3] Running Scenario 3: Web Form - Cancel Subscription...")
    webform_message = {
        "channel": "web_form",
        "customer_email": "carol@photography.studio",
        "customer_name": "Carol Allen",
        "subject": "Cancel subscription",
        "message": "Unfortunately we need to cancel our subscription. Business is slowing down. How do I do this? Can I keep access until end of billing period?",
    }
    result3 = process_customer_message(webform_message)
    print_result("Scenario 3: Web Form - Cancel Subscription", result3)

    # Summary
    print("\n" + "=" * 70)
    print("  Test Summary")
    print("=" * 70)
    
    scenarios = [
        ("Email - Password Reset", result1),
        ("WhatsApp - Add Team Members", result2),
        ("Web Form - Cancel Subscription", result3),
    ]
    
    for name, result in scenarios:
        status = "[ESCALATED]" if result['escalated'] else "[AI HANDLED]"
        print(f"  {name}: {status} (sentiment: {result['sentiment']})")
    
    print("\n" + "=" * 70)
    print("  All tests completed!")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
