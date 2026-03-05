"""
Memory-Aware Test Scenarios for FlowSync Customer Success AI Agent.

Tests conversation memory, cross-channel tracking, and sentiment trend escalation.
"""

import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.agent.prototype import CustomerSuccessAgent


def print_result(scenario_name: str, result: dict, show_response: bool = True):
    """Pretty print test results."""
    print("\n" + "=" * 70)
    print(f"  {scenario_name}")
    print("=" * 70)
    print(f"\nChannel: {result['channel']}")
    print(f"Sentiment: {result['sentiment']}")
    print(f"Topics: {', '.join(result['topics'])}")
    print(f"Escalated: {result['escalated']}")
    print(f"Is Followup: {result['is_followup']}")
    print(f"Sentiment Trend: {result['sentiment_trend']}")
    if result['escalated']:
        print(f"Escalation Reason: {result['escalation_reason']}")
    
    if show_response:
        print("\nRESPONSE:")
        print("-" * 70)
        print(result['response'])
        print("-" * 70)
    
    if result.get('customer_summary'):
        summary = result['customer_summary']
        print(f"\nCustomer Summary:")
        print(f"  Total Conversations: {summary.get('total_conversations', 0)}")
        print(f"  Total Messages: {summary.get('total_messages', 0)}")
        print(f"  Channels Used: {', '.join(summary.get('channels_used', []))}")
        print(f"  Escalation Count: {summary.get('escalation_count', 0)}")
    print()


def test_memory_and_followup():
    """Test that agent remembers previous conversation context."""
    print("\n" + "=" * 70)
    print("  TEST SUITE: Conversation Memory & Follow-up Context")
    print("=" * 70)
    
    # Clear memory for clean test
    agent = CustomerSuccessAgent()
    agent.clear_memory()
    
    # Message 1: Initial question about integrations
    print("\n>>> Sending Message 1: Initial question about Slack integration...")
    msg1 = {
        "channel": "email",
        "customer_email": "sarah@techstartup.io",
        "customer_name": "Sarah Chen",
        "subject": "Slack integration help",
        "message": "Hi, I'm trying to connect Slack to FlowSync but getting an authentication error. How do I fix this?",
    }
    result1 = agent.process_message(msg1)
    print_result("Message 1: Initial Slack Question", result1)
    
    # Message 2: Follow-up question (should remember context)
    print("\n>>> Sending Message 2: Follow-up about Slack...")
    msg2 = {
        "channel": "email",
        "customer_email": "sarah@techstartup.io",
        "customer_name": "Sarah Chen",
        "subject": "Re: Slack integration help",
        "message": "Thanks for the help! One more thing - can I set up notifications for specific channels only?",
    }
    result2 = agent.process_message(msg2)
    print_result("Message 2: Follow-up (should remember Slack context)", result2)
    
    # Verify follow-up detection
    assert result2['is_followup'] == True, "Should detect this as a follow-up message"
    print("\n[PASS] Follow-up correctly detected!")
    
    return agent


def test_cross_channel_tracking():
    """Test that agent tracks customer across different channels."""
    print("\n" + "=" * 70)
    print("  TEST SUITE: Cross-Channel Tracking")
    print("=" * 70)
    
    # Clear memory for clean test
    agent = CustomerSuccessAgent()
    agent.clear_memory()
    
    # Message 1: Email from customer
    print("\n>>> Sending Message 1: Email from customer...")
    msg1 = {
        "channel": "email",
        "customer_email": "mike.torres@example.com",
        "customer_name": "Mike Torres",
        "subject": "Team member limits",
        "message": "How many team members can I add on the Starter plan?",
    }
    result1 = agent.process_message(msg1)
    print_result("Message 1: Email channel", result1)
    
    # Message 2: Same customer via WhatsApp (should recognize)
    print("\n>>> Sending Message 2: Same customer via WhatsApp...")
    msg2 = {
        "channel": "whatsapp",
        "customer_email": "mike.torres@example.com",
        "customer_name": "Mike Torres",
        "subject": "",
        "message": "actually can you help me add them now",
    }
    result2 = agent.process_message(msg2)
    print_result("Message 2: WhatsApp (same customer)", result2)
    
    # Message 3: Same customer via Web Form (should recognize)
    print("\n>>> Sending Message 3: Same customer via Web Form...")
    msg3 = {
        "channel": "web_form",
        "customer_email": "mike.torres@example.com",
        "customer_name": "Mike Torres",
        "subject": "Need help with team setup",
        "message": "I'm still having trouble adding team members. Can someone help?",
    }
    result3 = agent.process_message(msg3)
    print_result("Message 3: Web Form (same customer)", result3)
    
    # Verify cross-channel tracking
    summary = result3.get('customer_summary', {})
    channels = summary.get('channels_used', [])
    assert 'email' in channels, "Should track email channel"
    assert 'whatsapp' in channels, "Should track whatsapp channel"
    assert 'web_form' in channels, "Should track web_form channel"
    print(f"\n[PASS] Cross-channel tracking working! Channels: {channels}")
    
    return agent


def test_sentiment_deterioration_escalation():
    """Test that deteriorating sentiment triggers automatic escalation."""
    print("\n" + "=" * 70)
    print("  TEST SUITE: Sentiment Deterioration Escalation")
    print("=" * 70)
    
    # Clear memory for clean test
    agent = CustomerSuccessAgent()
    agent.clear_memory()
    
    # Message 1: Neutral sentiment
    print("\n>>> Sending Message 1: Neutral sentiment...")
    msg1 = {
        "channel": "email",
        "customer_email": "frustrated@customer.com",
        "customer_name": "Frustrated Customer",
        "subject": "Integration not working",
        "message": "Hi, I'm trying to set up the Salesforce integration but it's not syncing contacts.",
    }
    result1 = agent.process_message(msg1)
    print_result("Message 1: Neutral sentiment", result1, show_response=False)
    print(f"Sentiment: {result1['sentiment']}, Escalated: {result1['escalated']}")
    
    # Message 2: Concerned sentiment
    print("\n>>> Sending Message 2: Concerned sentiment...")
    msg2 = {
        "channel": "email",
        "customer_email": "frustrated@customer.com",
        "customer_name": "Frustrated Customer",
        "subject": "Re: Integration not working",
        "message": "I tried the steps you mentioned but it's still not working. This is becoming a problem for our sales team.",
    }
    result2 = agent.process_message(msg2)
    print_result("Message 2: Concerned sentiment", result2, show_response=False)
    print(f"Sentiment: {result2['sentiment']}, Escalated: {result2['escalated']}, Trend: {result2['sentiment_trend']}")
    
    # Message 3: Frustrated sentiment (should trigger escalation)
    print("\n>>> Sending Message 3: Frustrated sentiment (should escalate)...")
    msg3 = {
        "channel": "email",
        "customer_email": "frustrated@customer.com",
        "customer_name": "Frustrated Customer",
        "subject": "Re: Integration not working",
        "message": "This is really frustrating! I've tried everything and nothing works. Our sales team is blocked and I need this fixed now!!!",
    }
    result3 = agent.process_message(msg3)
    print_result("Message 3: Frustrated sentiment", result3)
    
    # Verify escalation due to sentiment deterioration
    assert result3['escalated'] == True, "Should escalate due to sentiment deterioration"
    assert 'sentiment' in result3['escalation_reason'].lower() or 'deteriorat' in result3['escalation_reason'].lower(), \
        f"Escalation reason should mention sentiment: {result3['escalation_reason']}"
    print(f"\n[PASS] Sentiment deterioration correctly triggered escalation!")
    print(f"Escalation Reason: {result3['escalation_reason']}")
    
    return agent


def test_memory_persistence():
    """Test that memory persists and can be retrieved."""
    print("\n" + "=" * 70)
    print("  TEST SUITE: Memory Persistence")
    print("=" * 70)
    
    # Create new agent instance (memory should persist from file)
    agent = CustomerSuccessAgent()
    
    # Get customer history
    history = agent.get_customer_history("frustrated@customer.com")
    
    print(f"\nCustomer History for frustrated@customer.com:")
    print(f"  Total Conversations: {history.get('total_conversations', 0)}")
    print(f"  Total Messages: {history.get('total_messages', 0)}")
    print(f"  Escalation Count: {history.get('escalation_count', 0)}")
    print(f"  Sentiment Trend: {history.get('sentiment_trend', 'unknown')}")
    print(f"  Channels Used: {', '.join(history.get('channels_used', []))}")
    
    assert history.get('total_conversations', 0) >= 1, "Should have conversation history"
    assert history.get('escalation_count', 0) >= 1, "Should have escalation recorded"
    print("\n[PASS] Memory persistence working!")
    
    return agent


def main():
    print("\n" + "=" * 70)
    print("  FlowSync Customer Success AI Agent - Memory Test Suite")
    print("=" * 70)
    
    # Run all test suites
    print("\n\n")
    agent1 = test_memory_and_followup()
    
    print("\n\n")
    agent2 = test_cross_channel_tracking()
    
    print("\n\n")
    agent3 = test_sentiment_deterioration_escalation()
    
    print("\n\n")
    agent4 = test_memory_persistence()
    
    # Final Summary
    print("\n" + "=" * 70)
    print("  FINAL TEST SUMMARY")
    print("=" * 70)
    print("\n  [PASS] Conversation Memory & Follow-up Context")
    print("  [PASS] Cross-Channel Tracking")
    print("  [PASS] Sentiment Deterioration Escalation")
    print("  [PASS] Memory Persistence")
    print("\n" + "=" * 70)
    print("  All Memory Tests Completed Successfully!")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
