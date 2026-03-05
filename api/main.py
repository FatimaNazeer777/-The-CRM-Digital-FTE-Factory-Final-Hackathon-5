"""FastAPI application for Customer Success FTE."""

import logging
from typing import Any
from datetime import datetime

from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import JSONResponse, PlainTextResponse
from fastapi.middleware.cors import CORSMiddleware

from src.channels.whatsapp_handler import WhatsAppHandler
from src.channels.gmail_handler import GmailHandler
from src.agent.prototype import CustomerSuccessAgent

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Customer Success FTE API",
    description="API for handling customer success communications",
    version="1.0.0",
)

# Enable CORS for UI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize handlers
whatsapp_handler: WhatsAppHandler | None = None
gmail_handler: GmailHandler | None = None
agent: CustomerSuccessAgent | None = None


def get_whatsapp_handler() -> WhatsAppHandler:
    """Get or create WhatsApp handler instance."""
    global whatsapp_handler
    if whatsapp_handler is None:
        whatsapp_handler = WhatsAppHandler()
    return whatsapp_handler


def get_gmail_handler() -> GmailHandler:
    """Get or create Gmail handler instance."""
    global gmail_handler
    if gmail_handler is None:
        gmail_handler = GmailHandler(
            credentials_file='credentials.json',
            token_file='token.json'
        )
    return gmail_handler


def get_agent() -> CustomerSuccessAgent:
    """Get or create AI agent instance."""
    global agent
    if agent is None:
        agent = CustomerSuccessAgent()
    return agent


@app.get("/")
async def root():
    """Health check endpoint."""
    return {"status": "healthy", "service": "Customer Success FTE API"}


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post("/webhooks/whatsapp", response_class=PlainTextResponse)
async def whatsapp_webhook(request: Request):
    """Handle incoming WhatsApp messages from Twilio.

    This endpoint receives webhook notifications from Twilio when:
    - A user sends a message to your WhatsApp number
    - Message delivery status updates

    Args:
        request: FastAPI request containing form data and headers

    Returns:
        Empty 200 response to acknowledge receipt
    """
    # Validate Twilio signature
    handler = get_whatsapp_handler()

    # Note: Signature validation is optional in development
    # Uncomment for production:
    # if not handler.validate_webhook(request):
    #     logger.warning("Invalid Twilio signature")
    #     raise HTTPException(status_code=403, detail="Invalid signature")

    # Parse form data
    form_data = await request.form()
    form_dict = dict(form_data)

    # Log incoming webhook
    logger.info(f"Incoming WhatsApp webhook: {form_dict}")

    # Process the webhook
    message = handler.process_webhook(form_dict)

    # Check if this is a message status update or incoming message
    message_status = form_dict.get("MessageStatus", "")

    if message_status:
        # This is a status update (sent, delivered, read, failed)
        logger.info(
            f"Message {message['message_sid']} status: {message_status}"
        )
    else:
        # This is an incoming message from a user
        logger.info(
            f"Received message from {message['from']}: {message['body'][:50]}..."
        )

        # TODO: Add your message handling logic here
        # Example: Forward to AI agent, store in database, etc.

    # Return empty response to acknowledge receipt
    return ""


@app.post("/webhooks/whatsapp/status")
async def whatsapp_status_webhook(
    request: Request,
    MessageSid: str = Form(...),
    MessageStatus: str = Form(...),
    To: str = Form(...),
    From: str = Form(...),
):
    """Handle WhatsApp message status updates.

    Twilio sends status updates when message delivery state changes:
    - queued: Message is queued for delivery
    - sending: Message is being sent
    - sent: Message has been sent
    - delivered: Message was delivered to recipient
    - read: Message was read by recipient (if read receipts enabled)
    - failed: Message delivery failed

    Args:
        MessageSid: Twilio message SID
        MessageStatus: Current status of the message
        To: Recipient phone number
        From: Sender phone number

    Returns:
        JSON response acknowledging the status update
    """
    # Validate Twilio signature
    handler = get_whatsapp_handler()

    # Note: Signature validation is optional in development
    # Uncomment for production:
    # if not handler.validate_webhook(request):
    #     logger.warning("Invalid Twilio signature")
    #     raise HTTPException(status_code=403, detail="Invalid signature")

    logger.info(
        f"Status update - SID: {MessageSid}, Status: {MessageStatus}, "
        f"To: {To}, From: {From}"
    )

    # Store status update in database or trigger callbacks
    # TODO: Implement status tracking logic

    return {
        "status": "received",
        "message_sid": MessageSid,
        "message_status": MessageStatus,
    }


@app.post("/api/whatsapp/send")
async def send_whatsapp_message(to: str, body: str):
    """Send a WhatsApp message via Twilio.

    Args:
        to: Recipient phone number (e.g., '+923151200841')
        body: Message text content

    Returns:
        JSON response with message delivery status
    """
    handler = get_whatsapp_handler()

    try:
        result = handler.send_message(to, body)
        return {"success": True, **result}
    except Exception as e:
        logger.error(f"Error sending WhatsApp message: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# AI AGENT ENDPOINTS
# ============================================================================

@app.post("/api/process-message")
async def process_message(request: dict):
    """Process a message through the AI agent and generate a response.

    Args:
        request: JSON body with channel, customer_email, customer_name, subject, message

    Returns:
        JSON response with AI-generated response and metadata
    """
    try:
        agent = get_agent()
        
        # Call async method directly since we're in async context
        result = await agent.process_message_async({
            "channel": request.get("channel", "web_form"),
            "customer_email": request.get("customer_email", ""),
            "customer_name": request.get("customer_name", "Customer"),
            "subject": request.get("subject", ""),
            "message": request.get("message", ""),
            "timestamp": request.get("timestamp") or datetime.now().isoformat()
        })
        
        return {
            "success": True,
            "response": result["response"],
            "sentiment": result["sentiment"],
            "topics": result["topics"],
            "escalated": result["escalated"],
            "escalation_reason": result.get("escalation_reason"),
            "customer_id": result.get("customer_id"),
            "conversation_id": result.get("conversation_id"),
            "is_followup": result.get("is_followup", False)
        }
    except Exception as e:
        logger.error(f"Error processing message: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/escalate")
async def escalate_message(
    message_id: str,
    channel: str,
    reason: str
):
    """Mark a message as escalated for human review.

    Args:
        message_id: Message identifier
        channel: Message channel
        reason: Escalation reason

    Returns:
        JSON response with escalation status
    """
    try:
        agent = get_agent()
        
        # Mark conversation as escalated in memory
        # TODO: Implement proper escalation tracking
        
        logger.info(f"Message {message_id} escalated: {reason}")
        
        return {
            "success": True,
            "message": "Message escalated successfully",
            "ticket_id": f"TKT-{message_id[-6:]}" if len(message_id) > 6 else "TKT-ESC"
        }
    except Exception as e:
        logger.error(f"Error escalating message: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# GMAIL ENDPOINTS
# ============================================================================

@app.get("/api/gmail/messages")
async def get_gmail_messages(max_results: int = 20, unread_only: bool = False):
    """Fetch Gmail messages.

    Args:
        max_results: Maximum number of messages to fetch
        unread_only: Only fetch unread messages

    Returns:
        JSON response with list of messages
    """
    try:
        handler = get_gmail_handler()
        messages = handler.get_messages(max_results=max_results, unread_only=unread_only)
        
        return {
            "success": True,
            "messages": messages
        }
    except Exception as e:
        logger.error(f"Error fetching Gmail messages: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/gmail/send")
async def send_gmail_message(
    to_email: str,
    subject: str,
    body: str,
    thread_id: str = None
):
    """Send a Gmail message.

    Args:
        to_email: Recipient email address
        subject: Email subject
        body: Email body
        thread_id: Optional thread ID for replies

    Returns:
        JSON response with send status
    """
    try:
        handler = get_gmail_handler()
        result = handler.send_reply(
            to_email=to_email,
            subject=subject,
            body=body,
            thread_id=thread_id
        )
        
        return {
            "success": True,
            **result
        }
    except Exception as e:
        logger.error(f"Error sending Gmail message: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# WEB FORM ENDPOINTS
# ============================================================================

@app.get("/api/webform/submissions")
async def get_webform_submissions():
    """Get web form submissions.

    Returns:
        JSON response with list of submissions
    """
    # TODO: Implement database storage and retrieval
    return {
        "success": True,
        "submissions": []
    }


@app.post("/api/webform/respond")
async def respond_to_webform(
    ticket_id: str,
    response: str
):
    """Send response to web form submission.

    Args:
        ticket_id: Ticket identifier
        response: Response message

    Returns:
        JSON response with send status
    """
    try:
        # TODO: Implement email response to web form submitter
        logger.info(f"Response sent for ticket {ticket_id}")
        
        return {
            "success": True,
            "message": "Response sent successfully"
        }
    except Exception as e:
        logger.error(f"Error responding to webform: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# WHATSAPP ENDPOINTS
# ============================================================================

@app.get("/api/whatsapp/messages")
async def get_whatsapp_messages():
    """Get WhatsApp message history.

    Returns:
        JSON response with list of messages
    """
    # TODO: Implement message history retrieval from Twilio
    return {
        "success": True,
        "messages": []
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
