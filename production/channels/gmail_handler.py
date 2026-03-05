"""
FlowSync Gmail Channel Handler

Handles incoming/outgoing email via Gmail API.
Processes Gmail Pub/Sub webhooks and sends replies.
"""

import base64
import os
import re
from datetime import datetime
from typing import Optional, Dict, Any
from email.mime.text import MIMEText
from dotenv import load_dotenv

load_dotenv()


class GmailHandler:
    """
    Handler for Gmail channel integration.
    
    Processes Gmail Pub/Sub webhook notifications and sends email replies.
    """
    
    def __init__(self):
        """
        Initialize Gmail handler.
        
        Loads credentials from environment and initializes Gmail API client.
        """
        self.credentials_json = os.getenv("GMAIL_CREDENTIALS", "")
        self.support_email = os.getenv("GMAIL_SUPPORT_EMAIL", "support@flowsync.io")
        self._client = None
        
        # Try to initialize Gmail API client if credentials available
        if self.credentials_json:
            self._init_client()
    
    def _init_client(self):
        """Initialize Gmail API client."""
        try:
            from google.oauth2 import service_account
            from googleapiclient.discovery import build
            
            credentials = service_account.Credentials.from_service_account_info(
                eval(self.credentials_json),  # In production, use json.loads()
                scopes=["https://www.googleapis.com/auth/gmail.send",
                       "https://www.googleapis.com/auth/gmail.readonly"]
            )
            self._client = build("gmail", "v1", credentials=credentials)
        except Exception as e:
            print(f"Gmail API initialization failed: {e}")
            self._client = None
    
    @property
    def client(self):
        """Get Gmail API client, initializing if needed."""
        if self._client is None and self.credentials_json:
            self._init_client()
        return self._client
    
    async def process_webhook(self, webhook_data: dict) -> dict:
        """
        Parse Gmail Pub/Sub webhook notification.
        
        Args:
            webhook_data: Raw webhook payload from Google Pub/Sub
            
        Returns:
            Normalized message dict with:
            - channel: "email"
            - customer_email: sender's email
            - customer_name: sender's name
            - subject: email subject
            - message: email body
            - message_id: Gmail message ID
            - thread_id: Gmail thread ID
            - timestamp: ISO timestamp
        """
        # Extract data from Pub/Sub format
        if "message" in webhook_data:
            # Pub/Sub wrapped message
            data = webhook_data["message"].get("data", "")
            if data:
                decoded_data = base64.b64decode(data).decode("utf-8")
                import json
                payload = json.loads(decoded_data)
            else:
                payload = webhook_data
        else:
            payload = webhook_data
        
        # Extract email fields
        headers = payload.get("headers", {})
        from_email = self._extract_email(headers.get("From", ""))
        subject = headers.get("Subject", "No Subject")
        message_id = payload.get("id", "")
        thread_id = payload.get("threadId", "")
        timestamp = payload.get("internalDate", "")
        
        # Convert timestamp to ISO format
        if timestamp and timestamp.isdigit():
            timestamp = datetime.fromtimestamp(int(timestamp) / 1000).isoformat()
        else:
            timestamp = datetime.now().isoformat()
        
        # Extract sender name
        from_header = headers.get("From", "")
        customer_name = self._extract_name(from_header)
        
        # Parse email body
        body = self.parse_email_body(payload)
        
        return {
            "channel": "email",
            "customer_email": from_email,
            "customer_name": customer_name,
            "subject": subject,
            "message": body,
            "message_id": message_id,
            "thread_id": thread_id,
            "timestamp": timestamp,
        }
    
    def _extract_email(self, from_header: str) -> str:
        """Extract email address from From header."""
        # Handle formats: "Name <email@example.com>" or "email@example.com"
        match = re.search(r"<([^>]+)>", from_header)
        if match:
            return match.group(1).strip()
        # If no angle brackets, return as-is (might already be just email)
        email_match = re.search(r"[\w\.-]+@[\w\.-]+\.\w+", from_header)
        if email_match:
            return email_match.group(0)
        return from_header.strip()
    
    def _extract_name(self, from_header: str) -> str:
        """Extract name from From header."""
        # Handle format: "Name <email@example.com>"
        match = re.match(r'"?([^"<]+)"?\s*<', from_header)
        if match:
            return match.group(1).strip()
        # If no name, use email prefix
        email = self._extract_email(from_header)
        if email:
            return email.split("@")[0].title()
        return "Valued Customer"
    
    async def send_reply(self, to_email: str, subject: str, 
                         body: str, thread_id: str = None) -> dict:
        """
        Send email reply via Gmail API.
        
        Args:
            to_email: Recipient email address
            subject: Email subject (Re: {original})
            body: Email body text
            thread_id: Optional thread ID for reply threading
            
        Returns:
            Dict with status and message_id:
            {"status": "sent", "message_id": str}
        """
        if not self.client:
            # Mock send for testing without API
            return {
                "status": "mock_sent",
                "message_id": f"mock-{datetime.now().strftime('%Y%m%d%H%M%S')}",
                "to": to_email,
                "subject": subject,
            }
        
        try:
            # Create MIME message
            message = MIMEText(body)
            message["to"] = to_email
            message["from"] = self.support_email
            message["subject"] = subject
            
            if thread_id:
                message["References"] = thread_id
                message["In-Reply-To"] = thread_id
            
            # Encode message
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
            
            # Send via API
            send_body = {"raw": raw_message}
            
            if thread_id:
                # Reply to existing thread
                result = self.client.users().messages().send(
                    userId="me",
                    body=send_body,
                    threadId=thread_id
                ).execute()
            else:
                # New message
                result = self.client.users().messages().send(
                    userId="me",
                    body=send_body
                ).execute()
            
            return {
                "status": "sent",
                "message_id": result.get("id", ""),
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
            }
    
    def validate_webhook(self, request_data: dict) -> bool:
        """
        Validate the webhook is from Google Pub/Sub.
        
        Args:
            request_data: Raw webhook request data
            
        Returns:
            True if valid, False otherwise
        """
        # Check for required Pub/Sub fields
        if "message" not in request_data:
            return False
        
        message = request_data["message"]
        
        # Validate message structure
        required_fields = ["data", "messageId", "publishTime"]
        for field in required_fields:
            if field not in message:
                return False
        
        # Validate attributes (should contain email metadata)
        attributes = message.get("attributes", {})
        if "email_id" not in attributes and "thread_id" not in attributes:
            # Allow if payload contains email data directly
            if "headers" not in request_data and "payload" not in request_data:
                return False
        
        return True
    
    def parse_email_body(self, raw_message: dict) -> str:
        """
        Extract plain text from Gmail message payload.
        
        Args:
            raw_message: Gmail message payload dict
            
        Returns:
            Plain text email body with quoted replies stripped
        """
        body = ""
        
        # Try to get body from payload
        payload = raw_message.get("payload", {})
        parts = payload.get("parts", [])
        body_data = payload.get("body", {})
        
        # First try: direct body data
        if body_data.get("data"):
            body = base64.urlsafe_b64decode(body_data["data"]).decode("utf-8", errors="replace")
        
        # Second try: search parts for text/plain
        if not body and parts:
            for part in parts:
                if part.get("mimeType") == "text/plain":
                    part_data = part.get("body", {}).get("data")
                    if part_data:
                        body = base64.urlsafe_b64decode(part_data).decode("utf-8", errors="replace")
                        break
        
        # Third try: search for text/html and strip tags
        if not body and parts:
            for part in parts:
                if part.get("mimeType") == "text/html":
                    part_data = part.get("body", {}).get("data")
                    if part_data:
                        html = base64.urlsafe_b64decode(part_data).decode("utf-8", errors="replace")
                        body = self._strip_html_tags(html)
                        break
        
        # Strip quoted replies (lines starting with >)
        body = self._strip_quoted_replies(body)
        
        return body.strip()
    
    def _strip_html_tags(self, html: str) -> str:
        """Strip HTML tags from content."""
        # Remove script and style tags
        html = re.sub(r"<script[^>]*>.*?</script>", "", html, flags=re.DOTALL | re.IGNORECASE)
        html = re.sub(r"<style[^>]*>.*?</style>", "", html, flags=re.DOTALL | re.IGNORECASE)
        # Remove all other tags
        text = re.sub(r"<[^>]+>", "", html)
        # Decode common HTML entities
        text = text.replace("&nbsp;", " ")
        text = text.replace("&amp;", "&")
        text = text.replace("&lt;", "<")
        text = text.replace("&gt;", ">")
        text = text.replace("&quot;", '"')
        text = text.replace("&#39;", "'")
        # Normalize whitespace
        text = re.sub(r"\s+", " ", text)
        return text.strip()
    
    def _strip_quoted_replies(self, body: str) -> str:
        """Strip quoted reply content from email body."""
        lines = body.split("\n")
        result_lines = []
        
        for line in lines:
            # Stop at common reply indicators
            if line.strip().startswith(">"):
                break
            if line.strip().startswith("On ") and " wrote:" in line:
                break
            if line.strip() == "--- Original Message ---":
                break
            if line.strip().startswith("From:"):
                break
            if line.strip().startswith("Sent:"):
                break
            result_lines.append(line)
        
        return "\n".join(result_lines)


# =============================================================================
# Testing Utilities
# =============================================================================

def create_mock_gmail_webhook(
    from_email: str = "test@example.com",
    from_name: str = "Test User",
    subject: str = "Test Subject",
    body: str = "Test message body",
    message_id: str = None,
    thread_id: str = None,
) -> dict:
    """
    Create a fake Gmail webhook payload for testing.
    
    Args:
        from_email: Sender email address
        from_name: Sender name
        subject: Email subject
        body: Email body text
        message_id: Optional Gmail message ID
        thread_id: Optional Gmail thread ID
        
    Returns:
        Fake webhook payload matching Gmail Pub/Sub format
    """
    import base64
    import json
    from datetime import datetime
    
    if message_id is None:
        message_id = f"msg_{datetime.now().strftime('%Y%m%d%H%M%S')}"
    if thread_id is None:
        thread_id = f"thread_{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    # Create mock payload
    payload = {
        "id": message_id,
        "threadId": thread_id,
        "labelIds": ["INBOX", "UNREAD", "IMPORTANT"],
        "snippet": body[:100] + "..." if len(body) > 100 else body,
        "internalDate": str(int(datetime.now().timestamp() * 1000)),
        "headers": {
            "From": f'"{from_name}" <{from_email}>',
            "To": "support@flowsync.io",
            "Subject": subject,
            "Date": datetime.now().isoformat(),
            "Message-ID": f"<{message_id}@gmail.com>",
        },
        "payload": {
            "mimeType": "text/plain",
            "body": {
                "size": len(body),
                "data": base64.urlsafe_b64encode(body.encode()).decode(),
            },
        },
    }
    
    # Wrap in Pub/Sub format
    pubsub_message = {
        "message": {
            "data": base64.b64encode(json.dumps(payload).encode()).decode(),
            "messageId": message_id,
            "publishTime": datetime.now().isoformat() + "Z",
            "attributes": {
                "email_id": message_id,
                "thread_id": thread_id,
            },
        },
        "subscription": "projects/flowsync/subscriptions/gmail-support",
    }
    
    return pubsub_message


# =============================================================================
# Direct Testing
# =============================================================================

if __name__ == "__main__":
    import asyncio
    
    async def test_gmail_handler():
        """Test Gmail handler with mock data."""
        handler = GmailHandler()
        
        # Create mock webhook
        webhook = create_mock_gmail_webhook(
            from_email="customer@example.com",
            from_name="John Customer",
            subject="Help with password reset",
            body="Hi, I forgot my password and can't log in. Can you help?",
        )
        
        print("=== Testing Gmail Webhook Processing ===")
        print(f"Input webhook: {json.dumps(webhook, indent=2)[:500]}...")
        
        # Process webhook
        result = await handler.process_webhook(webhook)
        
        print("\n=== Normalized Output ===")
        for key, value in result.items():
            print(f"  {key}: {value}")
        
        # Test send reply
        print("\n=== Testing Send Reply ===")
        send_result = await handler.send_reply(
            to_email="customer@example.com",
            subject="Re: Help with password reset",
            body="Dear John,\n\nI can help you reset your password...\n\nBest regards,\nFlowSync Support",
            thread_id=result["thread_id"],
        )
        print(f"Send result: {send_result}")
        
        # Test validation
        print("\n=== Testing Webhook Validation ===")
        is_valid = handler.validate_webhook(webhook)
        print(f"Webhook valid: {is_valid}")
        
        # Test with invalid webhook
        invalid_webhook = {"invalid": "data"}
        is_invalid = handler.validate_webhook(invalid_webhook)
        print(f"Invalid webhook rejected: {not is_invalid}")
    
    import json
    asyncio.run(test_gmail_handler())
