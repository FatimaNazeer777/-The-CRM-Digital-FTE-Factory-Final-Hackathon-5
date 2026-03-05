"""
FlowSync Customer Success FTE API

FastAPI application that receives webhooks from Gmail, WhatsApp, and Web Form channels.
Routes messages to the AI agent for processing.
"""

from fastapi import FastAPI, Request, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse, Response, FileResponse
from pydantic import BaseModel, EmailStr
from typing import Optional, Dict, Any
from datetime import datetime
import asyncio
import json
import logging
import os
import sys
import html

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))))

# Import channel handlers
from production.channels.gmail_handler import GmailHandler, create_mock_gmail_webhook
from production.channels.whatsapp_handler import WhatsAppHandler, create_mock_whatsapp_webhook
from production.channels.web_form_handler import WebFormHandler, WebFormSubmission
from production.channels.web_form_handler import create_mock_web_form_submission

# Import agent
from production.agent.customer_success_agent import ProductionCustomerSuccessAgent

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("flowsync-api")

# =============================================================================
# FastAPI Application
# =============================================================================

app = FastAPI(
    title="FlowSync Customer Success FTE",
    description="24/7 AI Customer Support Agent for FlowSync SaaS",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# =============================================================================
# Singleton Initialization
# =============================================================================

# Initialize handlers at module level (singletons)
gmail_handler = GmailHandler()
whatsapp_handler = WhatsAppHandler()
web_form_handler = WebFormHandler()
agent = ProductionCustomerSuccessAgent()

# Track startup time
STARTUP_TIME = datetime.now()

# =============================================================================
# Pydantic Models
# =============================================================================

class TestProcessRequest(BaseModel):
    """Request model for /test/process endpoint."""
    channel: str
    customer_email: str = ""
    customer_phone: str = ""
    customer_name: str = "Valued Customer"
    subject: str = ""
    message: str
    priority: str = "medium"


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    timestamp: str
    version: str
    agent: str


class WebFormResponse(BaseModel):
    """Web form submission response."""
    status: str
    ticket_id: str
    response: str
    escalated: bool
    escalation_reason: Optional[str] = None


class TestProcessResponse(BaseModel):
    """Test process endpoint response."""
    status: str
    ticket_id: str
    channel: str
    escalated: bool
    sentiment: str
    response: str
    processing_time_ms: float


# =============================================================================
# Middleware
# =============================================================================

@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all incoming requests."""
    start_time = datetime.now()
    
    # Extract identifying info
    client_host = request.client.host if request.client else "unknown"
    
    logger.info(f"Incoming request: {request.method} {request.url.path} from {client_host}")
    
    response = await call_next(request)
    
    duration = (datetime.now() - start_time).total_seconds() * 1000
    logger.info(f"Request completed: {request.url.path} in {duration:.0f}ms - Status: {response.status_code}")
    
    return response

# =============================================================================
# Endpoint 1: Health Check
# =============================================================================

@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """
    Health check endpoint for load balancers and monitoring.
    
    Returns current status, version, and agent readiness.
    """
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now().isoformat(),
        version="1.0.0",
        agent="ready"
    )

# =============================================================================
# Endpoint 2: Gmail Webhook
# =============================================================================

@app.post("/webhooks/gmail", tags=["Webhooks"])
async def webhook_gmail(request: Request, background_tasks: BackgroundTasks):
    """
    Receive Gmail Pub/Sub webhook notifications.
    
    Google Pub/Sub sends message notifications when new emails arrive.
    We acknowledge immediately and process in background.
    
    Expected body: Pub/Sub wrapped message with Gmail metadata
    """
    try:
        body = await request.json()
        logger.info(f"Gmail webhook received: {json.dumps(body, default=str)[:200]}...")
        
        # Process webhook to get normalized message
        normalized_message = await gmail_handler.process_webhook(body)
        
        # Log customer info
        customer_email = normalized_message.get("customer_email", "unknown")
        logger.info(f"Gmail message from: {customer_email}, subject: {normalized_message.get('subject', 'No subject')}")
        
        # Process in background (Google requires fast acknowledgment)
        background_tasks.add_task(process_gmail_message, normalized_message)
        
        # Return immediately (Google will retry if no 200)
        return JSONResponse(
            status_code=200,
            content={
                "status": "received",
                "message_id": normalized_message.get("message_id", ""),
                "thread_id": normalized_message.get("thread_id", ""),
            }
        )
        
    except json.JSONDecodeError:
        logger.error("Gmail webhook: Invalid JSON")
        # Still return 200 to prevent Google retries
        return JSONResponse(status_code=200, content={"status": "received", "error": "invalid_json"})
    
    except Exception as e:
        logger.error(f"Gmail webhook error: {e}")
        # Always return 200 to Gmail - they will retry on errors
        return JSONResponse(
            status_code=200,
            content={"status": "received", "error": "processing_error"}
        )


async def process_gmail_message(message: dict):
    """
    Process Gmail message through agent (background task).
    
    Args:
        message: Normalized message dict from Gmail handler
    """
    try:
        logger.info(f"Processing Gmail message: {message.get('message_id')}")
        
        # Process through agent
        result = await agent.process_message(message)
        
        # Send response via Gmail
        send_result = await gmail_handler.send_reply(
            to_email=message.get("customer_email"),
            subject=f"Re: {message.get('subject', 'Support Request')}",
            body=result.get("response", ""),
            thread_id=message.get("thread_id"),
        )
        
        logger.info(f"Gmail response sent: {send_result.get('status')}")
        
    except Exception as e:
        logger.error(f"Background Gmail processing error: {e}")


# =============================================================================
# Endpoint 3: WhatsApp Webhook
# =============================================================================

@app.post("/webhooks/whatsapp", tags=["Webhooks"])
async def webhook_whatsapp(request: Request):
    """
    Receive Twilio WhatsApp webhook notifications.
    
    Twilio sends form-encoded data when new WhatsApp messages arrive.
    We must respond with TwiML to acknowledge.
    
    Expected body: Form data (From, Body, MessageSid, etc.)
    """
    try:
        # Twilio sends form data, not JSON
        form_data = await request.form()
        webhook_dict = dict(form_data)
        
        logger.info(f"WhatsApp webhook received from: {webhook_dict.get('From', 'unknown')}")
        
        # Validate Twilio signature in production (skip in dev)
        # In production: get signature from X-Twilio-Signature header
        # is_valid = whatsapp_handler.validate_webhook(webhook_dict, signature, str(request.url))
        
        # Process webhook to get normalized message
        normalized_message = await whatsapp_handler.process_webhook(webhook_dict)
        
        # Log customer info
        customer_phone = normalized_message.get("customer_phone", "unknown")
        logger.info(f"WhatsApp message from: {customer_phone}")
        
        # Process through agent
        result = await agent.process_message(normalized_message)
        
        # Send response via WhatsApp
        send_result = await whatsapp_handler.send_message(
            to_number=normalized_message.get("customer_phone"),
            message=result.get("response", ""),
        )
        
        logger.info(f"WhatsApp response sent: {send_result.get('status')}")
        
        # Return empty TwiML response (we already sent the message)
        twiml_response = """<?xml version="1.0" encoding="UTF-8"?>
<Response></Response>"""
        
        return Response(
            content=twiml_response,
            media_type="text/xml"
        )
        
    except Exception as e:
        logger.error(f"WhatsApp webhook error: {e}")
        
        # Return empty TwiML even on error (Twilio will retry)
        twiml_response = """<?xml version="1.0" encoding="UTF-8"?>
<Response></Response>"""
        
        return Response(content=twiml_response, media_type="text/xml")

# =============================================================================
# Endpoint 4: Web Form
# =============================================================================

@app.post("/webhooks/web_form", response_model=WebFormResponse, tags=["Webhooks"])
async def webhook_web_form(submission: WebFormSubmission):
    """
    Receive web form submissions as JSON.
    
    Validates the submission and processes through agent.
    Returns response directly (synchronous).
    
    Expected body: JSON with name, email, subject, message
    """
    try:
        logger.info(f"Web form submission from: {submission.email}, subject: {submission.subject}")
        
        # Validate submission
        is_valid, errors = web_form_handler.validate_submission(submission)
        
        if not is_valid:
            logger.warning(f"Web form validation failed: {errors}")
            raise HTTPException(
                status_code=400,
                detail={"status": "validation_error", "errors": errors}
            )
        
        # Normalize submission
        normalized_message = await web_form_handler.process_submission(submission)
        
        # Process through agent
        result = await agent.process_message(normalized_message)
        
        logger.info(f"Web form processed: ticket={result.get('ticket_id')}, escalated={result.get('escalated')}")
        
        return WebFormResponse(
            status="success",
            ticket_id=result.get("ticket_id", ""),
            response=result.get("response", ""),
            escalated=result.get("escalated", False),
            escalation_reason=result.get("escalation_reason"),
        )
        
    except HTTPException:
        raise
    
    except Exception as e:
        logger.error(f"Web form processing error: {e}")
        raise HTTPException(
            status_code=500,
            detail={"status": "error", "message": "Processing failed"}
        )

# =============================================================================
# Endpoint 5: Test Process
# =============================================================================

@app.post("/test/process", response_model=TestProcessResponse, tags=["Testing"])
async def test_process(request: TestProcessRequest):
    """
    Test endpoint for direct message processing.
    
    Accepts any message dict and processes through agent.
    Useful for testing without setting up webhooks.
    
    Expected body: JSON with channel, customer_email, customer_name, subject, message
    """
    try:
        logger.info(f"Test process request: channel={request.channel}, customer={request.customer_name}")
        
        # Convert to message dict
        message = {
            "channel": request.channel,
            "customer_email": request.customer_email,
            "customer_phone": request.customer_phone,
            "customer_name": request.customer_name,
            "subject": request.subject,
            "message": request.message,
        }
        
        # Process through agent
        result = await agent.process_message(message)
        
        return TestProcessResponse(
            status="success",
            ticket_id=result.get("ticket_id", ""),
            channel=result.get("channel", ""),
            escalated=result.get("escalated", False),
            sentiment=result.get("sentiment", ""),
            response=result.get("response", ""),
            processing_time_ms=result.get("processing_time_ms", 0),
        )
        
    except Exception as e:
        logger.error(f"Test process error: {e}")
        raise HTTPException(
            status_code=500,
            detail={"status": "error", "message": str(e)}
        )

# =============================================================================
# Endpoint 6: Metrics
# =============================================================================

@app.get("/metrics", tags=["Monitoring"])
async def get_metrics():
    """
    Get agent performance metrics.
    
    Returns message counts, escalation counts, and response times.
    """
    metrics = agent.get_metrics()
    
    # Add uptime
    uptime = (datetime.now() - STARTUP_TIME).total_seconds()
    metrics["uptime_seconds"] = uptime
    
    # Add timestamp
    metrics["timestamp"] = datetime.now().isoformat()
    
    return metrics

# =============================================================================
# Endpoint 7: Mock Webhooks (Testing)
# =============================================================================

@app.post("/test/mock/gmail", tags=["Testing"])
async def mock_gmail_webhook(
    from_email: str = "test@example.com",
    from_name: str = "Test User",
    subject: str = "Test Subject",
    body: str = "Test message body"
):
    """
    Create and process a mock Gmail webhook for testing.
    
    Query params: from_email, from_name, subject, body
    """
    # Create mock webhook
    webhook = create_mock_gmail_webhook(
        from_email=from_email,
        from_name=from_name,
        subject=subject,
        body=body,
    )
    
    # Process
    normalized = await gmail_handler.process_webhook(webhook)
    result = await agent.process_message(normalized)
    
    return {
        "status": "processed",
        "webhook_created": True,
        "result": result,
    }


@app.post("/test/mock/whatsapp", tags=["Testing"])
async def mock_whatsapp_webhook(
    from_number: str = "+15551234567",
    body: str = "Test message"
):
    """
    Create and process a mock WhatsApp webhook for testing.
    
    Query params: from_number, body
    """
    # Create mock webhook
    webhook = create_mock_whatsapp_webhook(
        from_number=from_number,
        body=body,
    )
    
    # Process
    normalized = await whatsapp_handler.process_webhook(webhook)
    result = await agent.process_message(normalized)
    
    return {
        "status": "processed",
        "webhook_created": True,
        "result": result,
    }


# =============================================================================
# Error Handlers
# =============================================================================

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Global exception handler.
    
    Never return 500 to webhooks - they will retry causing duplicates.
    """
    logger.error(f"Unhandled exception: {exc}")
    
    # Check if this is a webhook endpoint
    if "/webhooks/" in str(request.url):
        # Return 200 with error noted (prevent retries)
        return JSONResponse(
            status_code=200,
            content={
                "status": "error_logged",
                "message": "Error occurred but logged for investigation"
            }
        )
    
    # For other endpoints, return standard error
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "message": "Internal server error"
        }
    )

# =============================================================================
# UI Dashboard Route
# =============================================================================

@app.get("/")
async def serve_dashboard():
    """Serve the beautiful test dashboard UI."""
    ui_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "ui", "dashboard.html")
    return FileResponse(ui_path)


# =============================================================================
# Startup/Shutdown Events
# =============================================================================

@app.on_event("startup")
async def startup_event():
    """Log startup information."""
    logger.info("=" * 60)
    logger.info("FlowSync Customer Success FTE API Starting")
    logger.info("=" * 60)
    logger.info(f"Version: 1.0.0")
    logger.info(f"Gmail handler initialized: {gmail_handler is not None}")
    logger.info(f"WhatsApp handler initialized: {whatsapp_handler is not None}")
    logger.info(f"Web form handler initialized: {web_form_handler is not None}")
    logger.info(f"Agent initialized: {agent is not None}")
    logger.info("=" * 60)


@app.on_event("shutdown")
async def shutdown_event():
    """Log shutdown information."""
    logger.info("FlowSync Customer Success FTE API Shutting Down")

# =============================================================================
# Main Entry Point
# =============================================================================

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
