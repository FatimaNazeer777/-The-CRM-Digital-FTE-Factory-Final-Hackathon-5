"""
FlowSync Customer Success FTE - API Server
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime
import json
import os

# Import agent
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.agent.customer_success_agent import process_customer_message

app = FastAPI(
    title="FlowSync Customer Success FTE",
    description="AI-powered customer support agent",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================
class TicketSubmitRequest(BaseModel):
    channel: str = "webform"
    customer_name: str
    customer_email: str
    subject: str
    message: str
    phone: Optional[str] = None


class TicketResponse(BaseModel):
    ticket_id: str
    status: str
    response: str
    channel: str
    created_at: str


class TicketStatusResponse(BaseModel):
    ticket_id: str
    status: str
    channel: str
    customer_email: str
    subject: str
    created_at: str
    responses: List[Dict[str, Any]]


class HealthResponse(BaseModel):
    status: str
    timestamp: str
    version: str


# ============================================================================
# ENDPOINTS
# ============================================================================
@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint"""
    return {"message": "FlowSync FTE API", "status": "running"}


@app.get("/health", response_model=HealthResponse)
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }


@app.post("/api/tickets/submit", response_model=TicketResponse)
async def submit_ticket(request: TicketSubmitRequest):
    """
    Submit a new support ticket via any channel
    
    Channels supported:
    - webform: Web form submission
    - gmail: Email support
    - whatsapp: WhatsApp chat
    """
    try:
        # Process through agent
        result = process_customer_message(
            channel=request.channel,
            customer_email=request.customer_email,
            customer_name=request.customer_name,
            subject=request.subject,
            message=request.message
        )
        
        return TicketResponse(
            ticket_id=result['ticket_id'],
            status=result['status'],
            response=result['response'],
            channel=request.channel,
            created_at=datetime.now().isoformat()
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/tickets/{ticket_id}", response_model=TicketStatusResponse)
async def get_ticket(ticket_id: str):
    """Get ticket status by ID"""
    from src.agent.customer_success_agent import agent
    
    ticket = agent.get_ticket(ticket_id)
    
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    return TicketStatusResponse(
        ticket_id=ticket['ticket_id'],
        status=ticket['status'],
        channel=ticket['channel'],
        customer_email=ticket['customer_email'],
        subject=ticket['subject'],
        created_at=ticket['created_at'],
        responses=ticket.get('responses', [])
    )


@app.get("/api/tickets", response_model=List[TicketStatusResponse])
async def list_tickets(status: Optional[str] = None, limit: int = 50):
    """List all tickets with optional status filter"""
    from src.agent.customer_success_agent import agent
    
    tickets = agent.tickets
    
    if status:
        tickets = [t for t in tickets if t['status'] == status]
    
    # Sort by created_at descending
    tickets = sorted(tickets, key=lambda x: x['created_at'], reverse=True)
    
    # Limit results
    tickets = tickets[:limit]
    
    return [
        TicketStatusResponse(
            ticket_id=t['ticket_id'],
            status=t['status'],
            channel=t['channel'],
            customer_email=t['customer_email'],
            subject=t['subject'],
            created_at=t['created_at'],
            responses=t.get('responses', [])
        )
        for t in tickets
    ]


@app.post("/api/channels/gmail/webhook")
async def gmail_webhook(webhook_data: Dict[str, Any]):
    """Handle Gmail webhook notifications"""
    try:
        from src.channels.gmail_handler import gmail_handler
        result = gmail_handler.handle_webhook(webhook_data)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/channels/whatsapp/webhook")
async def whatsapp_webhook(webhook_data: Dict[str, Any]):
    """Handle Whapi WhatsApp webhook notifications"""
    try:
        from src.channels.whatsapp_handler import whatsapp_handler
        result = whatsapp_handler.handle_webhook(webhook_data)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/channels/whatsapp/webhook")
async def whatsapp_webhook_verify(hub_mode: str = "", hub_verify_token: str = "", hub_challenge: str = ""):
    """WhatsApp webhook verification (for compatibility)"""
    return {"status": "verified"}


@app.post("/api/channels/whatsapp/send")
async def send_whatsapp_message(to: str, message: str, message_type: str = "text"):
    """Send WhatsApp message via Whapi"""
    try:
        from src.channels.whatsapp_handler import send_whatsapp_message
        result = send_whatsapp_message(to, message, message_type)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/channels/whatsapp/device")
async def get_whatsapp_device():
    """Get WhatsApp device/connection info"""
    try:
        from src.channels.whatsapp_handler import whatsapp_handler
        result = whatsapp_handler.get_device_info()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/stats")
async def get_stats():
    """Get support statistics"""
    from src.agent.customer_success_agent import agent
    
    tickets = agent.tickets
    
    total = len(tickets)
    open_tickets = len([t for t in tickets if t['status'] == 'open'])
    responded = len([t for t in tickets if t['status'] == 'responded'])
    
    # Channel breakdown
    gmail_count = len([t for t in tickets if t['channel'] == 'gmail'])
    whatsapp_count = len([t for t in tickets if t['channel'] == 'whatsapp'])
    webform_count = len([t for t in tickets if t['channel'] == 'webform'])
    
    return {
        "total_tickets": total,
        "open_tickets": open_tickets,
        "responded_tickets": responded,
        "channels": {
            "gmail": gmail_count,
            "whatsapp": whatsapp_count,
            "webform": webform_count
        },
        "resolution_rate": f"{(responded / total * 100) if total > 0 else 0:.1f}%"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
