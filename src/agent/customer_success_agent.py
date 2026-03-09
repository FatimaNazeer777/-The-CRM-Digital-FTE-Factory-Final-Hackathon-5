"""
FlowSync Customer Success Agent - Main Agent Class
Handles customer messages across all channels (Gmail, WhatsApp, Web Form)
"""

import asyncio
import json
import os
from datetime import datetime
from typing import Dict, Optional

# Try to import database and AI modules
try:
    from src.db.repository import (
        TicketRepository, CustomerRepository, ResponseRepository,
        SentimentRepository, AuditLogRepository, get_db_session
    )
    from src.db.connection import init_db
    DATABASE_ENABLED = True
except ImportError:
    DATABASE_ENABLED = False

try:
    from src.ai.gemini_service import generate_ai_response, analyze_sentiment
    from src.ai.sentiment_analyzer import SentimentAnalyzer
    AI_ENABLED = True
    sentiment_analyzer = SentimentAnalyzer()
except ImportError:
    AI_ENABLED = False


class CustomerSuccessAgent:
    """AI Customer Success Agent with conversation memory"""

    def __init__(self, use_database: bool = True):
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.memory_file = os.path.join(self.base_dir, "agent_memory.json")
        self.tickets = []
        self.use_database = use_database and DATABASE_ENABLED
        self.db = None

        if self.use_database:
            try:
                self.db = get_db_session()
                print("[OK] Database connected")
            except Exception as e:
                print(f"[WARN] Database connection failed: {e}. Using JSON storage.")
                self.use_database = False
                self.load_memory()
        else:
            self.load_memory()

    def load_memory(self):
        """Load conversation history from file"""
        try:
            with open(self.memory_file, 'r') as f:
                data = json.load(f)
                self.tickets = data.get('tickets', [])
        except:
            self.tickets = []

    def save_memory(self):
        """Save conversation history to file"""
        with open(self.memory_file, 'w') as f:
            json.dump({'tickets': self.tickets}, f, indent=2)

    def create_ticket(self, channel: str, customer_email: str,
                     customer_name: str, subject: str, message: str) -> str:
        """Create a new support ticket"""
        if self.use_database and self.db:
            try:
                ticket_repo = TicketRepository(self.db)
                ticket = ticket_repo.create(
                    channel=channel,
                    customer_email=customer_email,
                    customer_name=customer_name,
                    subject=subject,
                    message=message
                )
                return ticket.ticket_id
            except Exception as e:
                print(f"[WARN] Database ticket creation failed: {e}. Using JSON storage.")
                self.use_database = False

        # Fallback to JSON storage
        ticket_id = f"TKT-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        ticket = {
            'ticket_id': ticket_id,
            'channel': channel,
            'customer_email': customer_email,
            'customer_name': customer_name,
            'subject': subject,
            'message': message,
            'status': 'open',
            'created_at': datetime.now().isoformat(),
            'responses': []
        }
        self.tickets.append(ticket)
        self.save_memory()
        return ticket_id

    def add_response(self, ticket_id: str, response: str, sentiment_data: Optional[Dict] = None):
        """Add agent response to ticket"""
        if self.use_database and self.db:
            try:
                ticket_repo = TicketRepository(self.db)
                ticket = ticket_repo.get_by_ticket_id(ticket_id)
                if ticket:
                    ticket_repo.add_response(ticket_id, response)
                    if sentiment_data:
                        sentiment_repo = SentimentRepository(self.db)
                        sentiment_repo.create(
                            ticket_id=ticket.id,
                            sentiment=sentiment_data.get('sentiment', 'neutral'),
                            confidence_score=sentiment_data.get('confidence', 0.8),
                            keywords=sentiment_data.get('keywords', []),
                            urgency_level=sentiment_data.get('urgency_level', 1)
                        )
                    return
            except Exception as e:
                print(f"[WARN] Database response failed: {e}. Using JSON storage.")
                self.use_database = False

        # Fallback to JSON storage
        for ticket in self.tickets:
            if ticket['ticket_id'] == ticket_id:
                ticket['responses'].append({
                    'response': response,
                    'timestamp': datetime.now().isoformat(),
                    'sentiment': sentiment_data
                })
                ticket['status'] = 'responded'
                self.save_memory()
                break

    def get_ticket(self, ticket_id: str) -> Optional[Dict]:
        """Get ticket by ID"""
        if self.use_database and self.db:
            try:
                ticket_repo = TicketRepository(self.db)
                ticket = ticket_repo.get_by_ticket_id(ticket_id)
                if ticket:
                    return {
                        'ticket_id': ticket.ticket_id,
                        'channel': ticket.channel.value,
                        'customer_email': ticket.customer_email,
                        'customer_name': ticket.customer_name,
                        'subject': ticket.subject,
                        'message': ticket.message,
                        'status': ticket.status.value,
                        'created_at': ticket.created_at.isoformat(),
                        'responses': [
                            {
                                'response': r.response_text,
                                'timestamp': r.created_at.isoformat()
                            }
                            for r in ticket.responses
                        ]
                    }
            except Exception as e:
                print(f"[WARN] Database get_ticket failed: {e}. Using JSON storage.")
                self.use_database = False

        # Fallback to JSON storage
        for ticket in self.tickets:
            if ticket['ticket_id'] == ticket_id:
                return ticket
        return None

    async def process_message_async(self, channel: str, customer_email: str,
                                    customer_name: str, subject: str, message: str) -> Dict:
        """Process incoming message and generate AI response (async)"""
        # Create ticket
        ticket_id = self.create_ticket(
            channel=channel,
            customer_email=customer_email,
            customer_name=customer_name,
            subject=subject,
            message=message
        )

        # Analyze sentiment
        sentiment_data = None
        if AI_ENABLED:
            sentiment_data = sentiment_analyzer.analyze(message)

        # Generate AI response
        if AI_ENABLED:
            try:
                ai_result = await generate_ai_response(
                    channel=channel,
                    subject=subject,
                    message=message,
                    customer_name=customer_name
                )
                response = ai_result['response']
            except Exception as e:
                print(f"[WARN] AI response failed: {e}. Using templates.")
                response = self.generate_response(channel, subject, message, customer_name)
        else:
            response = self.generate_response(channel, subject, message, customer_name)

        # Add response to ticket
        self.add_response(ticket_id, response, sentiment_data)

        return {
            'ticket_id': ticket_id,
            'response': response,
            'channel': channel,
            'status': 'success',
            'sentiment': sentiment_data
        }

    def process_message(self, channel: str, customer_email: str,
                        customer_name: str, subject: str, message: str) -> Dict:
        """Process incoming message and generate response (sync wrapper)"""
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

        return loop.run_until_complete(
            self.process_message_async(channel, customer_email, customer_name, subject, message)
        )

    def generate_response(self, channel: str, subject: str, message: str, customer_name: str) -> str:
        """Generate response based on channel type"""
        if channel == 'gmail':
            return f"""Dear {customer_name},

Thank you for contacting FlowSync Support.

Regarding: {subject}

We have received your message: "{message[:100]}..."

Our AI agent is analyzing your request and will provide a detailed response shortly.

Best regards,
FlowSync Support Team"""

        elif channel == 'whatsapp':
            return f"Hi {customer_name}! Thanks for reaching out about '{subject}'. We've received your message and will help you shortly! 🚀"

        else:  # web_form
            return f"""Hello {customer_name},

Thank you for contacting FlowSync.

Ticket Reference: {subject}

Message: {message}

Our team will respond within 24 hours.

Best regards,
FlowSync Support"""

    def close(self):
        """Close database connection"""
        if self.db:
            self.db.close()
            print("[OK] Database connection closed")


# Global agent instance
agent = CustomerSuccessAgent()


def process_customer_message(channel: str, customer_email: str,
                            customer_name: str, subject: str,
                            message: str) -> Dict:
    """Main entry point for processing customer messages"""
    return agent.process_message(
        channel=channel,
        customer_email=customer_email,
        customer_name=customer_name,
        subject=subject,
        message=message
    )


if __name__ == "__main__":
    # Test the agent
    print("Testing Customer Success Agent...")
    print("=" * 50)

    result = process_customer_message(
        channel='webform',
        customer_email='test@example.com',
        customer_name='Test User',
        subject='Help needed',
        message='I need help with my account'
    )
    print(f"Ticket Created: {result['ticket_id']}")
    print(f"Response: {result['response']}")

    if result.get('sentiment'):
        print(f"Sentiment: {result['sentiment']}")

    agent.close()
