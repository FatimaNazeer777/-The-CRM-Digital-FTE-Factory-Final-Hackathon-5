"""
FlowSync WhatsApp Channel Handler

Handles incoming/outgoing messages via WhatsApp Business API (Twilio).
Processes Twilio webhooks and sends WhatsApp messages.
"""

import os
import re
from datetime import datetime
from typing import Optional, Dict, Any, Tuple
from dotenv import load_dotenv

load_dotenv()


class WhatsAppHandler:
    """
    Handler for WhatsApp channel integration via Twilio.
    
    Processes Twilio WhatsApp webhooks and sends messages.
    """
    
    # WhatsApp/Twilio character limits
    MAX_MESSAGE_LENGTH = 1600  # Twilio limit
    AGENT_RESPONSE_LIMIT = 300  # Our agent's limit for WhatsApp
    
    def __init__(self):
        """
        Initialize WhatsApp handler.
        
        Loads Twilio credentials from environment variables.
        """
        self.account_sid = os.getenv("TWILIO_ACCOUNT_SID", "")
        self.auth_token = os.getenv("TWILIO_AUTH_TOKEN", "")
        self.whatsapp_number = os.getenv("TWILIO_WHATSAPP_NUMBER", "")
        self._client = None
        
        # Try to initialize Twilio client if credentials available
        if self.account_sid and self.auth_token:
            self._init_client()
    
    def _init_client(self):
        """Initialize Twilio WhatsApp API client."""
        try:
            from twilio.rest import Client
            self._client = Client(self.account_sid, self.auth_token)
        except Exception as e:
            print(f"Twilio client initialization failed: {e}")
            self._client = None
    
    @property
    def client(self):
        """Get Twilio client, initializing if needed."""
        if self._client is None and self.account_sid:
            self._init_client()
        return self._client
    
    async def process_webhook(self, webhook_data: dict) -> dict:
        """
        Parse Twilio WhatsApp webhook.
        
        Args:
            webhook_data: Raw webhook payload from Twilio
            
        Returns:
            Normalized message dict with:
            - channel: "whatsapp"
            - customer_phone: sender's phone number
            - customer_name: extracted from phone or profile
            - message: message body text
            - message_sid: Twilio message SID
            - timestamp: ISO timestamp
        """
        # Extract from Twilio webhook format
        from_number = webhook_data.get("From", "")
        body = webhook_data.get("Body", "")
        message_sid = webhook_data.get("MessageSid", "")
        timestamp = webhook_data.get("Timestamp", "")
        
        # Clean phone number (remove whatsapp: prefix if present)
        if from_number.startswith("whatsapp:"):
            from_number = from_number.replace("whatsapp:", "")
        
        # Parse timestamp
        if timestamp:
            try:
                # Twilio format: "2024-01-15 10:30:00+0000"
                dt = datetime.strptime(timestamp[:19], "%Y-%m-%d %H:%M:%S")
                timestamp = dt.isoformat()
            except ValueError:
                timestamp = datetime.now().isoformat()
        else:
            timestamp = datetime.now().isoformat()
        
        # Extract customer name (phone number as fallback)
        customer_name = self._extract_customer_name(from_number, webhook_data)
        
        return {
            "channel": "whatsapp",
            "customer_phone": from_number,
            "customer_name": customer_name,
            "message": body,
            "message_sid": message_sid,
            "timestamp": timestamp,
        }
    
    def _extract_customer_name(self, phone: str, webhook_data: dict) -> str:
        """Extract customer name from webhook data."""
        # Try to get from profile (if available)
        profile_name = webhook_data.get("ProfileName", "")
        if profile_name:
            return profile_name
        
        # Fallback: use phone number formatted nicely
        clean_phone = re.sub(r"[^\d]", "", phone)
        if len(clean_phone) >= 10:
            # Format as +XX XXX-XXX-XXXX
            return f"Customer {clean_phone[-4:]}"
        return "Valued Customer"
    
    async def send_message(self, to_number: str, message: str) -> dict:
        """
        Send WhatsApp message via Twilio.
        
        Args:
            to_number: Recipient phone number (with country code)
            message: Message text (will be truncated to 1600 chars)
            
        Returns:
            Dict with status and message_sid:
            {"status": "sent", "message_sid": str}
        """
        # Enforce Twilio's 1600 char limit
        if len(message) > self.MAX_MESSAGE_LENGTH:
            # Split at sentence boundary
            message = self._split_message(message)
        
        # Format phone number for WhatsApp
        if not to_number.startswith("whatsapp:"):
            to_number = f"whatsapp:{to_number}"
        
        if not self.client:
            # Mock send for testing without API
            return {
                "status": "mock_sent",
                "message_sid": f"SM{datetime.now().strftime('%Y%m%d%H%M%S')}",
                "to": to_number,
                "message_preview": message[:50] + "..." if len(message) > 50 else message,
            }
        
        try:
            twilio_message = self.client.messages.create(
                from_=f"whatsapp:{self.whatsapp_number}",
                body=message,
                to=to_number,
            )
            
            return {
                "status": "sent",
                "message_sid": twilio_message.sid,
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
            }
    
    def _split_message(self, message: str) -> str:
        """
        Split message at sentence boundary if too long.
        
        Args:
            message: Original message text
            
        Returns:
            Truncated message at sentence boundary
        """
        # Try to split at last sentence boundary before limit
        truncated = message[:self.MAX_MESSAGE_LENGTH - 3]
        
        # Find last sentence ending
        for punct in [". ", "! ", "? "]:
            last_punct = truncated.rfind(punct)
            if last_punct > self.MAX_MESSAGE_LENGTH // 2:
                return truncated[:last_punct + 1] + "..."
        
        # If no sentence boundary, just truncate
        return truncated + "..."
    
    def validate_webhook(self, request_data: dict, 
                         signature: str, url: str) -> bool:
        """
        Validate Twilio webhook signature.
        
        Args:
            request_data: Raw webhook request data
            signature: X-Twilio-Signature header
            url: Full webhook URL
            
        Returns:
            True if valid, False otherwise
        """
        if not self.auth_token:
            # Can't validate without auth token, allow in dev
            return True
        
        try:
            from twilio.request_validator import RequestValidator
            validator = RequestValidator(self.auth_token)
            return validator.validate(url, request_data, signature)
        except Exception:
            return False
    
    def format_for_whatsapp(self, message: str) -> str:
        """
        Format message for WhatsApp channel.
        
        Enforces 300 character limit for our agent responses.
        Truncates gracefully at sentence boundary.
        Removes HTML and markdown.
        
        Args:
            message: Raw message text
            
        Returns:
            Formatted message under 300 chars
        """
        # Remove HTML tags
        text = re.sub(r"<[^>]+>", "", message)
        
        # Remove markdown
        text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)  # Bold
        text = re.sub(r"\*([^*]+)\*", r"\1", text)  # Italic
        text = re.sub(r"_([^_]+)_", r"\1", text)  # Underline
        text = re.sub(r"```([^`]+)```", r"\1", text)  # Code block
        text = re.sub(r"`([^`]+)`", r"\1", text)  # Inline code
        text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)  # Links
        
        # Normalize whitespace
        text = re.sub(r"\s+", " ", text).strip()
        
        # Truncate to agent limit (300 chars)
        if len(text) <= self.AGENT_RESPONSE_LIMIT:
            return text
        
        # Find good break point
        truncated = text[:self.AGENT_RESPONSE_LIMIT - 3]
        
        # Try to break at sentence
        for punct in [". ", "! ", "? "]:
            last_punct = truncated.rfind(punct)
            if last_punct > self.AGENT_RESPONSE_LIMIT // 2:
                return truncated[:last_punct + 1]
        
        # Try to break at space
        last_space = truncated.rfind(" ")
        if last_space > self.AGENT_RESPONSE_LIMIT // 2:
            return truncated[:last_space] + "..."
        
        return truncated + "..."


# =============================================================================
# Testing Utilities
# =============================================================================

def create_mock_whatsapp_webhook(
    from_number: str = "+15551234567",
    body: str = "Test message",
    message_sid: str = None,
) -> dict:
    """
    Create a fake Twilio WhatsApp webhook payload for testing.
    
    Args:
        from_number: Sender's phone number
        body: Message body text
        message_sid: Optional Twilio message SID
        
    Returns:
        Fake webhook payload matching Twilio format
    """
    if message_sid is None:
        message_sid = f"SM{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
    
    return {
        "From": f"whatsapp:{from_number}",
        "To": f"whatsapp:+15559876543",
        "Body": body,
        "MessageSid": message_sid,
        "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S+0000"),
        "ProfileName": "",
        "MessageType": "text",
    }


# =============================================================================
# Direct Testing
# =============================================================================

if __name__ == "__main__":
    import asyncio
    import json
    
    async def test_whatsapp_handler():
        """Test WhatsApp handler with mock data."""
        handler = WhatsAppHandler()
        
        # Create mock webhook
        webhook = create_mock_whatsapp_webhook(
            from_number="+15551234567",
            body="Hey how do I add team members to my workspace?",
        )
        
        print("=== Testing WhatsApp Webhook Processing ===")
        print(f"Input webhook: {json.dumps(webhook, indent=2)}")
        
        # Process webhook
        result = await handler.process_webhook(webhook)
        
        print("\n=== Normalized Output ===")
        for key, value in result.items():
            print(f"  {key}: {value}")
        
        # Test send message
        print("\n=== Testing Send Message ===")
        send_result = await handler.send_message(
            to_number="+15551234567",
            message="Hi! To add team members: go to Settings > Team > Invite Members. You can send invites via email or share a link.",
        )
        print(f"Send result: {send_result}")
        
        # Test format for WhatsApp
        print("\n=== Testing Format for WhatsApp ===")
        long_message = """Dear Customer,

Thank you for contacting FlowSync Support. I understand you're reaching out about adding team members.

Here are the steps:
1. Go to Settings
2. Click on Team
3. Click Invite Members
4. Enter email addresses
5. Click Send Invites

Best regards,
FlowSync Support Team"""
        
        formatted = handler.format_for_whatsapp(long_message)
        print(f"Original length: {len(long_message)}")
        print(f"Formatted length: {len(formatted)}")
        print(f"Formatted: {formatted}")
        
        # Test validation
        print("\n=== Testing Webhook Validation ===")
        is_valid = handler.validate_webhook(
            webhook,
            signature="test_signature",
            url="https://flowsync.io/webhooks/whatsapp"
        )
        print(f"Validation result (no auth token): {is_valid}")
    
    asyncio.run(test_whatsapp_handler())
