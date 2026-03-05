"""Twilio WhatsApp integration handler."""

import base64
import hashlib
import hmac
import os
from typing import Optional

from dotenv import load_dotenv
from twilio.rest import Client

load_dotenv()


class WhatsAppHandler:
    """Handler for Twilio WhatsApp messaging."""

    def __init__(
        self,
        account_sid: Optional[str] = None,
        auth_token: Optional[str] = None,
        whatsapp_number: Optional[str] = None,
    ):
        """Initialize the WhatsApp handler.

        Args:
            account_sid: Twilio Account SID (defaults to env TWILIO_ACCOUNT_SID)
            auth_token: Twilio Auth Token (defaults to env TWILIO_AUTH_TOKEN)
            whatsapp_number: Twilio WhatsApp number (defaults to env TWILIO_WHATSAPP_NUMBER)
        """
        self.account_sid = account_sid or os.getenv("TWILIO_ACCOUNT_SID", "")
        self.auth_token = auth_token or os.getenv("TWILIO_AUTH_TOKEN", "")
        self.whatsapp_number = whatsapp_number or os.getenv("TWILIO_WHATSAPP_NUMBER", "")

        if not self.account_sid or not self.auth_token:
            raise ValueError(
                "Twilio credentials not configured. Set TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN in .env"
            )

        self.client = Client(self.account_sid, self.auth_token)

    def validate_webhook(self, request) -> bool:
        """Validate Twilio webhook signature.

        Args:
            request: FastAPI Request object containing headers and body

        Returns:
            True if signature is valid, False otherwise
        """
        from urllib.parse import parse_qsl, urlparse

        auth_header = request.headers.get("X-Twilio-Signature", "")
        if not auth_header:
            return False

        # Get the request URL
        url = str(request.url)

        # Parse and sort form data for signature validation
        body = request.body()

        # Twilio sends form-encoded data
        import asyncio

        try:
            body_bytes = asyncio.get_event_loop().run_until_complete(body)
        except RuntimeError:
            # Event loop might not be available, read synchronously
            body_bytes = None

        if body_bytes:
            body_str = body_bytes.decode("utf-8")
            params = dict(parse_qsl(body_str))
            # Sort params by key for consistent signature
            sorted_params = "".join(
                f"{k}{v}" for k, v in sorted(params.items())
            )
            url_with_params = url + sorted_params
        else:
            url_with_params = url

        # Compute expected signature
        expected_signature = base64.b64encode(
            hmac.new(
                self.auth_token.encode("utf-8"),
                url_with_params.encode("utf-8"),
                hashlib.sha1,
            ).digest()
        ).decode("utf-8")

        return hmac.compare_digest(auth_header, expected_signature)

    def process_webhook(self, form_data: dict) -> dict:
        """Process incoming WhatsApp webhook data.

        Args:
            form_data: Dictionary containing webhook form data

        Returns:
            Normalized message dictionary with keys:
            - from: sender phone number
            - to: recipient phone number
            - body: message text
            - message_sid: Twilio message SID
            - timestamp: message timestamp
        """
        return {
            "from": form_data.get("From", ""),
            "to": form_data.get("To", ""),
            "body": form_data.get("Body", ""),
            "message_sid": form_data.get("MessageSid", ""),
            "timestamp": form_data.get("Timestamp", ""),
        }

    def send_message(self, to_phone: str, body: str) -> dict:
        """Send a WhatsApp message.

        Args:
            to_phone: Recipient phone number (e.g., '+923151200841')
            body: Message text content

        Returns:
            Dictionary with delivery status:
            - sid: Message SID
            - status: Delivery status
            - to: Recipient number
            - from: Sender number
        """
        # Format phone numbers for WhatsApp
        if not to_phone.startswith("whatsapp:"):
            to_phone = f"whatsapp:{to_phone}"

        from_number = self.whatsapp_number
        if not from_number.startswith("whatsapp:"):
            from_number = f"whatsapp:{from_number}"

        message = self.client.messages.create(
            body=body,
            from_=from_number,
            to=to_phone,
        )

        return {
            "sid": message.sid,
            "status": message.status,
            "to": to_phone,
            "from": from_number,
        }

    def format_response(self, text: str, max_length: int = 1600) -> list[str]:
        """Split long messages into chunks that fit WhatsApp limits.

        Args:
            text: Message text to format
            max_length: Maximum characters per message (default 1600)

        Returns:
            List of message chunks
        """
        if len(text) <= max_length:
            return [text]

        chunks = []
        current_chunk = ""

        # Split by paragraphs first
        paragraphs = text.split("\n\n")

        for paragraph in paragraphs:
            if len(paragraph) > max_length:
                # Split long paragraphs by sentences
                sentences = paragraph.replace(". ", ".\n").split("\n")
                for sentence in sentences:
                    if len(current_chunk) + len(sentence) <= max_length:
                        current_chunk += sentence + "\n\n"
                    else:
                        if current_chunk:
                            chunks.append(current_chunk.strip())
                        current_chunk = sentence + "\n\n"
            elif len(current_chunk) + len(paragraph) + 2 <= max_length:
                current_chunk += paragraph + "\n\n"
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = paragraph + "\n\n"

        if current_chunk:
            chunks.append(current_chunk.strip())

        return chunks
