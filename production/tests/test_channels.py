"""
FlowSync Channel Handler Tests

Tests for Gmail, WhatsApp, and Web Form channel handlers.
Uses mock data - no real API calls.
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from production.channels.gmail_handler import GmailHandler, create_mock_gmail_webhook
from production.channels.whatsapp_handler import WhatsAppHandler, create_mock_whatsapp_webhook
from production.channels.web_form_handler import (
    WebFormHandler, 
    create_mock_web_form_submission,
    create_malicious_web_form_submission,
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
# Gmail Handler Tests
# =============================================================================

async def test_gmail_handler():
    """Test Gmail handler functionality."""
    print("\n" + "=" * 70)
    print("  GMAIL HANDLER TESTS")
    print("=" * 70)
    
    handler = GmailHandler()
    
    # Test 1: Mock webhook creation
    print("\n[Test 1] Creating mock Gmail webhook...")
    webhook = create_mock_gmail_webhook(
        from_email="customer@example.com",
        from_name="John Customer",
        subject="Help with password reset",
        body="Hi, I forgot my password and can't log in. Can you help?",
    )
    
    has_required_fields = (
        "message" in webhook and
        "data" in webhook["message"] and
        "messageId" in webhook["message"]
    )
    results.record("Gmail mock webhook creation", has_required_fields)
    
    # Test 2: Webhook processing
    print("\n[Test 2] Processing Gmail webhook...")
    normalized = await handler.process_webhook(webhook)
    
    required_fields = [
        "channel", "customer_email", "customer_name", 
        "subject", "message", "message_id", "thread_id", "timestamp"
    ]
    has_all_fields = all(field in normalized for field in required_fields)
    results.record("Gmail webhook normalization", has_all_fields, 
                   f"Missing: {[f for f in required_fields if f not in normalized]}")
    
    # Verify field values
    correct_channel = normalized.get("channel") == "email"
    correct_email = normalized.get("customer_email") == "customer@example.com"
    correct_name = normalized.get("customer_name") == "John Customer"
    correct_subject = "password reset" in normalized.get("subject", "").lower()
    
    results.record("Gmail field values correct", 
                   all([correct_channel, correct_email, correct_name, correct_subject]))
    
    # Test 3: Webhook validation
    print("\n[Test 3] Validating Gmail webhook...")
    is_valid = handler.validate_webhook(webhook)
    results.record("Gmail valid webhook accepted", is_valid)
    
    invalid_webhook = {"invalid": "data"}
    is_rejected = not handler.validate_webhook(invalid_webhook)
    results.record("Gmail invalid webhook rejected", is_rejected)
    
    # Test 4: Send reply (mock)
    print("\n[Test 4] Sending mock email reply...")
    send_result = await handler.send_reply(
        to_email="customer@example.com",
        subject="Re: Help with password reset",
        body="Dear John,\n\nI can help you reset your password...\n\nBest regards,\nFlowSync Support",
        thread_id=normalized["thread_id"],
    )
    
    send_success = send_result.get("status") in ["sent", "mock_sent"]
    results.record("Gmail send reply", send_success, send_result.get("error", ""))
    
    # Test 5: Email body parsing
    print("\n[Test 5] Testing email body parsing...")
    test_payload = {
        "payload": {
            "mimeType": "text/plain",
            "body": {
                "data": "SGVsbG8gV29ybGQ="  # "Hello World" base64
            }
        }
    }
    body = handler.parse_email_body(test_payload)
    body_correct = "Hello World" in body
    results.record("Gmail body parsing", body_correct, f"Got: {body}")
    
    # Test 6: Quoted reply stripping
    print("\n[Test 6] Testing quoted reply stripping...")
    email_with_quote = """Hi, I need help.

> On Mon, Jan 15, 2024 at 10:00 AM, Support wrote:
> How can I help you?"""
    
    test_payload2 = {
        "payload": {
            "body": {"data": ""}
        }
    }
    # Manually test the strip function
    stripped = handler._strip_quoted_replies(email_with_quote)
    has_no_quote = ">" not in stripped
    results.record("Gmail quoted reply stripping", has_no_quote, f"Got: {stripped[:50]}")
    
    print(f"\nGmail Tests: {results.passed}/{results.passed + results.failed} passed so far")


# =============================================================================
# WhatsApp Handler Tests
# =============================================================================

async def test_whatsapp_handler():
    """Test WhatsApp handler functionality."""
    print("\n" + "=" * 70)
    print("  WHATSAPP HANDLER TESTS")
    print("=" * 70)
    
    handler = WhatsAppHandler()
    
    # Test 1: Mock webhook creation
    print("\n[Test 1] Creating mock WhatsApp webhook...")
    webhook = create_mock_whatsapp_webhook(
        from_number="+15551234567",
        body="Hey how do I add team members?",
    )
    
    has_required_fields = (
        "From" in webhook and
        "Body" in webhook and
        "MessageSid" in webhook
    )
    results.record("WhatsApp mock webhook creation", has_required_fields)
    
    # Test 2: Webhook processing
    print("\n[Test 2] Processing WhatsApp webhook...")
    normalized = await handler.process_webhook(webhook)
    
    required_fields = [
        "channel", "customer_phone", "customer_name",
        "message", "message_sid", "timestamp"
    ]
    has_all_fields = all(field in normalized for field in required_fields)
    results.record("WhatsApp webhook normalization", has_all_fields,
                   f"Missing: {[f for f in required_fields if f not in normalized]}")
    
    # Verify field values
    correct_channel = normalized.get("channel") == "whatsapp"
    correct_phone = "+15551234567" in normalized.get("customer_phone", "")
    correct_message = "team members" in normalized.get("message", "")
    
    results.record("WhatsApp field values correct",
                   all([correct_channel, correct_phone, correct_message]))
    
    # Test 3: Send message (mock)
    print("\n[Test 3] Sending mock WhatsApp message...")
    send_result = await handler.send_message(
        to_number="+15551234567",
        message="Hi! To add team members: Settings > Team > Invite.",
    )
    
    send_success = send_result.get("status") in ["sent", "mock_sent"]
    results.record("WhatsApp send message", send_success, send_result.get("error", ""))
    
    # Test 4: Format for WhatsApp (300 char limit)
    print("\n[Test 4] Testing WhatsApp formatting (300 char limit)...")
    long_message = """Dear Valued Customer,

Thank you for contacting FlowSync Support regarding your inquiry about adding team members to your workspace.

To add team members, please follow these steps:
1. Navigate to Settings in the left sidebar
2. Click on the Team tab
3. Click the "Invite Members" button
4. Enter email addresses (one per line)
5. Select their role (Member or Guest)
6. Click Send Invites

The invited members will receive an email with instructions to join your workspace.

Best regards,
FlowSync Support Team"""
    
    formatted = handler.format_for_whatsapp(long_message)
    within_limit = len(formatted) <= handler.AGENT_RESPONSE_LIMIT
    results.record("WhatsApp 300 char limit", within_limit,
                   f"Length: {len(formatted)} chars")
    
    # Test 5: HTML/Markdown removal
    print("\n[Test 5] Testing HTML/Markdown removal...")
    markdown_message = "**Bold text** and *italic* and `code` and [link](url)"
    cleaned = handler.format_for_whatsapp(markdown_message)
    no_markdown = "**" not in cleaned and "*italic*" not in cleaned
    results.record("WhatsApp markdown removal", no_markdown, f"Got: {cleaned}")
    
    # Test 6: Message splitting
    print("\n[Test 6] Testing message splitting (1600 char limit)...")
    very_long = "A" * 2000
    split = handler._split_message(very_long)
    within_twilio_limit = len(split) <= handler.MAX_MESSAGE_LENGTH
    results.record("WhatsApp 1600 char split", within_twilio_limit,
                   f"Length: {len(split)} chars")
    
    print(f"\nWhatsApp Tests: {results.passed}/{results.passed + results.failed} passed so far")


# =============================================================================
# Web Form Handler Tests
# =============================================================================

async def test_web_form_handler():
    """Test Web Form handler functionality."""
    print("\n" + "=" * 70)
    print("  WEB FORM HANDLER TESTS")
    print("=" * 70)
    
    handler = WebFormHandler()
    
    # Test 1: Valid submission
    print("\n[Test 1] Testing valid submission...")
    valid_submission = create_mock_web_form_submission(
        name="Jane Customer",
        email="jane@example.com",
        subject="Integration Help",
        message="Hi, I'm trying to connect Salesforce but getting an error. Can you help?",
        priority="high",
    )
    
    is_valid, errors = handler.validate_submission(valid_submission)
    results.record("Web form valid submission", is_valid, str(errors) if errors else "")
    
    # Test 2: Submission normalization
    print("\n[Test 2] Testing submission normalization...")
    normalized = await handler.process_submission(valid_submission)
    
    required_fields = [
        "channel", "customer_email", "customer_name",
        "subject", "message", "priority", "timestamp"
    ]
    has_all_fields = all(field in normalized for field in required_fields)
    results.record("Web form normalization", has_all_fields,
                   f"Missing: {[f for f in required_fields if f not in normalized]}")
    
    correct_channel = normalized.get("channel") == "web_form"
    correct_email = normalized.get("customer_email") == "jane@example.com"
    results.record("Web form field values", 
                   all([correct_channel, correct_email]))
    
    # Test 3: Invalid email
    print("\n[Test 3] Testing invalid email rejection...")
    invalid_email = create_mock_web_form_submission(email="not-an-email")
    is_valid, errors = handler.validate_submission(invalid_email)
    email_rejected = not is_valid and any("email" in e.lower() for e in errors)
    results.record("Web form invalid email rejected", email_rejected, str(errors))
    
    # Test 4: Message too short
    print("\n[Test 4] Testing short message rejection...")
    short_message = create_mock_web_form_submission(message="Too short")
    is_valid, errors = handler.validate_submission(short_message)
    short_rejected = not is_valid and any("least" in e.lower() for e in errors)
    results.record("Web form short message rejected", short_rejected, str(errors))
    
    # Test 5: Malicious content rejection
    print("\n[Test 5] Testing malicious content rejection...")
    malicious = create_malicious_web_form_submission()
    is_valid, errors = handler.validate_submission(malicious)
    malicious_rejected = not is_valid and any("invalid content" in e.lower() for e in errors)
    results.record("Web form malicious content rejected", malicious_rejected, str(errors))
    
    # Test 6: Input sanitization
    print("\n[Test 6] Testing input sanitization...")
    dirty_input = "<script>alert('xss')</script>Hello   World<script>"
    clean = handler.sanitize_input(dirty_input)
    no_script = "<script>" not in clean.lower()
    no_extra_spaces = "  " not in clean
    results.record("Web form input sanitization", 
                   all([no_script, no_extra_spaces]), f"Got: {clean}")
    
    # Test 7: Priority detection
    print("\n[Test 7] Testing priority detection from content...")
    urgent_text = "URGENT: System is down! Can't work! Emergency!"
    detected = handler.detect_priority_from_content(urgent_text, "System Down")
    is_urgent = detected == "urgent"
    results.record("Web form urgent detection", is_urgent, f"Got: {detected}")
    
    low_text = "Just wondering if you have this feature..."
    detected = handler.detect_priority_from_content(low_text, "Question")
    is_low = detected == "low"
    results.record("Web form low priority detection", is_low, f"Got: {detected}")
    
    print(f"\nWeb Form Tests: {results.passed}/{results.passed + results.failed} passed so far")


# =============================================================================
# Cross-Channel Format Tests
# =============================================================================

async def test_cross_channel_formats():
    """Test that all channels produce consistent normalized format."""
    print("\n" + "=" * 70)
    print("  CROSS-CHANNEL FORMAT TESTS")
    print("=" * 70)
    
    gmail = GmailHandler()
    whatsapp = WhatsAppHandler()
    webform = WebFormHandler()
    
    # Create equivalent messages on each channel
    gmail_webhook = create_mock_gmail_webhook(
        from_email="test@example.com",
        from_name="Test User",
        subject="Test Issue",
        body="This is a test message",
    )
    
    whatsapp_webhook = create_mock_whatsapp_webhook(
        from_number="+15551234567",
        body="This is a test message",
    )
    
    webform_submission = create_mock_web_form_submission(
        name="Test User",
        email="test@example.com",
        subject="Test Issue",
        message="This is a test message",
    )
    
    # Process all three
    gmail_result = await gmail.process_webhook(gmail_webhook)
    whatsapp_result = await whatsapp.process_webhook(whatsapp_webhook)
    webform_result = await webform.process_submission(webform_submission)
    
    # Test 1: All have channel field
    print("\n[Test 1] All channels have 'channel' field...")
    all_have_channel = all(
        "channel" in r for r in [gmail_result, whatsapp_result, webform_result]
    )
    results.record("All channels have channel field", all_have_channel)
    
    # Test 2: Channels are correctly identified
    print("\n[Test 2] Channels correctly identified...")
    correct_channels = (
        gmail_result.get("channel") == "email" and
        whatsapp_result.get("channel") == "whatsapp" and
        webform_result.get("channel") == "web_form"
    )
    results.record("Channels correctly identified", correct_channels)
    
    # Test 3: All have customer identifier
    print("\n[Test 3] All have customer identifier...")
    all_have_id = (
        "customer_email" in gmail_result and
        "customer_phone" in whatsapp_result and
        "customer_email" in webform_result
    )
    results.record("All have customer identifier", all_have_id)
    
    # Test 4: All have message content
    print("\n[Test 4] All have message content...")
    all_have_message = all(
        "message" in r for r in [gmail_result, whatsapp_result, webform_result]
    )
    results.record("All have message content", all_have_message)
    
    # Test 5: All have timestamp
    print("\n[Test 5] All have timestamp...")
    all_have_timestamp = all(
        "timestamp" in r for r in [gmail_result, whatsapp_result, webform_result]
    )
    results.record("All have timestamp", all_have_timestamp)
    
    print(f"\nCross-Channel Tests: {results.passed}/{results.passed + results.failed} passed so far")


# =============================================================================
# Main Test Runner
# =============================================================================

async def main():
    """Run all channel handler tests."""
    print("\n" + "=" * 70)
    print("  FlowSync Channel Handler Test Suite")
    print("=" * 70)
    print("\nNote: All tests use mock data - no real API calls are made.")
    
    await test_gmail_handler()
    await test_whatsapp_handler()
    await test_web_form_handler()
    await test_cross_channel_formats()
    
    # Print final summary
    results.print_summary()
    
    # Return exit code
    return 0 if results.failed == 0 else 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
