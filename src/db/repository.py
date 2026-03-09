"""
FlowSync Database - Repository Layer
Provides CRUD operations for all models
"""

from sqlalchemy.orm import Session
from sqlalchemy import select
from datetime import datetime
from typing import Optional, List, Dict, Any
import uuid

from .models import (
    Ticket, Customer, Response, Channel,
    SentimentAnalysis, Escalation, KnowledgeBaseArticle,
    AuditLog, SessionData, TicketStatus, ChannelType, SentimentType
)


class CustomerRepository:
    """Repository for Customer operations"""

    def __init__(self, db: Session):
        self.db = db

    def get_or_create(self, email: str, name: str, phone: Optional[str] = None) -> Customer:
        """Get existing customer or create new one"""
        customer = self.db.query(Customer).filter(Customer.email == email).first()

        if not customer:
            customer = Customer(email=email, name=name, phone=phone)
            self.db.add(customer)
            self.db.commit()
            self.db.refresh(customer)

        return customer

    def get_by_id(self, customer_id: int) -> Optional[Customer]:
        return self.db.query(Customer).filter(Customer.id == customer_id).first()

    def get_by_email(self, email: str) -> Optional[Customer]:
        return self.db.query(Customer).filter(Customer.email == email).first()

    def update_vip_status(self, customer_id: int, is_vip: bool) -> Customer:
        customer = self.get_by_id(customer_id)
        if customer:
            customer.is_vip = is_vip
            customer.total_tickets = self.db.query(Ticket).filter(
                Ticket.customer_id == customer_id
            ).count()
            self.db.commit()
            self.db.refresh(customer)
        return customer


class TicketRepository:
    """Repository for Ticket operations"""

    def __init__(self, db: Session):
        self.db = db

    def create(self, channel: str, customer_email: str, customer_name: str,
               subject: str, message: str, thread_id: Optional[str] = None) -> Ticket:
        """Create a new ticket"""
        ticket_id = f"TKT-{datetime.now().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:6].upper()}"

        # Get or create customer
        customer_repo = CustomerRepository(self.db)
        customer = customer_repo.get_or_create(customer_email, customer_name)

        # Update customer ticket count
        customer.total_tickets = self.db.query(Ticket).filter(
            Ticket.customer_id == customer.id
        ).count() + 1

        ticket = Ticket(
            ticket_id=ticket_id,
            channel=ChannelType(channel),
            customer_id=customer.id,
            customer_email=customer_email,
            customer_name=customer_name,
            subject=subject,
            message=message,
            thread_id=thread_id
        )

        self.db.add(ticket)
        self.db.commit()
        self.db.refresh(ticket)

        return ticket

    def get_by_ticket_id(self, ticket_id: str) -> Optional[Ticket]:
        return self.db.query(Ticket).filter(Ticket.ticket_id == ticket_id).first()

    def get_by_id(self, ticket_id: int) -> Optional[Ticket]:
        return self.db.query(Ticket).filter(Ticket.id == ticket_id).first()

    def get_all(self, status: Optional[str] = None, limit: int = 50) -> List[Ticket]:
        query = self.db.query(Ticket)
        if status:
            query = query.filter(Ticket.status == TicketStatus(status))
        return query.order_by(Ticket.created_at.desc()).limit(limit).all()

    def update_status(self, ticket_id: str, status: str) -> Optional[Ticket]:
        ticket = self.get_by_ticket_id(ticket_id)
        if ticket:
            ticket.status = TicketStatus(status)
            ticket.updated_at = datetime.now()
            if status == "resolved":
                ticket.resolved_at = datetime.now()
            self.db.commit()
            self.db.refresh(ticket)
        return ticket

    def add_response(self, ticket_id: str, response_text: str,
                     response_type: str = "ai") -> Response:
        ticket = self.get_by_ticket_id(ticket_id)
        if ticket:
            response = Response(
                ticket_id=ticket.id,
                response_text=response_text,
                response_type=response_type
            )
            self.db.add(response)
            ticket.status = TicketStatus.in_progress
            ticket.updated_at = datetime.now()
            self.db.commit()
            self.db.refresh(response)
            return response
        raise ValueError(f"Ticket {ticket_id} not found")


class ResponseRepository:
    """Repository for Response operations"""

    def __init__(self, db: Session):
        self.db = db

    def create(self, ticket_id: int, response_text: str,
               response_type: str = "ai", sentiment_score: Optional[float] = None) -> Response:
        response = Response(
            ticket_id=ticket_id,
            response_text=response_text,
            response_type=response_type,
            sentiment_score=sentiment_score
        )
        self.db.add(response)
        self.db.commit()
        self.db.refresh(response)
        return response

    def get_by_ticket(self, ticket_id: int) -> List[Response]:
        return self.db.query(Response).filter(Response.ticket_id == ticket_id).all()


class SentimentRepository:
    """Repository for Sentiment Analysis operations"""

    def __init__(self, db: Session):
        self.db = db

    def create(self, ticket_id: int, sentiment: str, confidence_score: float,
               keywords: List[str] = None, urgency_level: int = 1) -> SentimentAnalysis:
        analysis = SentimentAnalysis(
            ticket_id=ticket_id,
            sentiment=SentimentType(sentiment),
            confidence_score=confidence_score,
            keywords=keywords or [],
            urgency_level=urgency_level
        )
        self.db.add(analysis)
        self.db.commit()
        self.db.refresh(analysis)
        return analysis

    def get_by_ticket(self, ticket_id: int) -> Optional[SentimentAnalysis]:
        return self.db.query(SentimentAnalysis).filter(
            SentimentAnalysis.ticket_id == ticket_id
        ).first()


class EscalationRepository:
    """Repository for Escalation operations"""

    def __init__(self, db: Session):
        self.db = db

    def create(self, ticket_id: int, reason: str, escalated_by: str,
               escalated_to: Optional[str] = None) -> Escalation:
        escalation = Escalation(
            ticket_id=ticket_id,
            reason=reason,
            escalated_by=escalated_by,
            escalated_to=escalated_to
        )
        self.db.add(escalation)
        self.db.commit()
        self.db.refresh(escalation)
        return escalation

    def get_by_ticket(self, ticket_id: int) -> List[Escalation]:
        return self.db.query(Escalation).filter(Escalation.ticket_id == ticket_id).all()


class KnowledgeBaseRepository:
    """Repository for Knowledge Base operations"""

    def __init__(self, db: Session):
        self.db = db

    def search(self, query: str, limit: int = 5) -> List[KnowledgeBaseArticle]:
        """Search knowledge base articles"""
        return self.db.query(KnowledgeBaseArticle).filter(
            KnowledgeBaseArticle.is_active == True,
            KnowledgeBaseArticle.content.ilike(f"%{query}%")
        ).limit(limit).all()

    def get_by_category(self, category: str) -> List[KnowledgeBaseArticle]:
        return self.db.query(KnowledgeBaseArticle).filter(
            KnowledgeBaseArticle.category == category,
            KnowledgeBaseArticle.is_active == True
        ).all()

    def increment_usage(self, article_id: int):
        article = self.db.query(KnowledgeBaseArticle).filter(
            KnowledgeBaseArticle.id == article_id
        ).first()
        if article:
            article.usage_count += 1
            self.db.commit()


class AuditLogRepository:
    """Repository for Audit Log operations"""

    def __init__(self, db: Session):
        self.db = db

    def log(self, action: str, entity_type: str, entity_id: Optional[int] = None,
            user_id: Optional[str] = None, details: Dict[str, Any] = None,
            ip_address: Optional[str] = None):
        log = AuditLog(
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            user_id=user_id,
            details=details or {},
            ip_address=ip_address
        )
        self.db.add(log)
        self.db.commit()
        return log


class ChannelRepository:
    """Repository for Channel operations"""

    def __init__(self, db: Session):
        self.db = db

    def get_by_name(self, name: str) -> Optional[Channel]:
        return self.db.query(Channel).filter(Channel.name == name).first()

    def get_active_channels(self) -> List[Channel]:
        return self.db.query(Channel).filter(Channel.is_active == True).all()

    def update_config(self, name: str, config: Dict[str, Any]) -> Channel:
        channel = self.get_by_name(name)
        if not channel:
            channel = Channel(name=name, config=config)
            self.db.add(channel)
        else:
            channel.config = config
            channel.updated_at = datetime.now()
        self.db.commit()
        self.db.refresh(channel)
        return channel


class SessionRepository:
    """Repository for Session Data operations"""

    def __init__(self, db: Session):
        self.db = db

    def create_session(self, session_id: str, channel: str,
                       customer_id: Optional[int] = None) -> SessionData:
        session = SessionData(
            session_id=session_id,
            customer_id=customer_id,
            channel=channel,
            expires_at=datetime.now()
        )
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        return session

    def get_by_id(self, session_id: str) -> Optional[SessionData]:
        return self.db.query(SessionData).filter(
            SessionData.session_id == session_id
        ).first()

    def update_context(self, session_id: str, context: Dict[str, Any]):
        session = self.get_by_id(session_id)
        if session:
            session.context = context
            session.is_active = True
            self.db.commit()
            self.db.refresh(session)

    def add_to_history(self, session_id: str, message: Dict[str, Any]):
        session = self.get_by_id(session_id)
        if session:
            if not session.conversation_history:
                session.conversation_history = []
            session.conversation_history.append(message)
            self.db.commit()
            self.db.refresh(session)
