"""
FlowSync Database - SQLAlchemy Models
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean, Float, JSON, Enum as SQLEnum
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.sql import func
import enum

Base = declarative_base()


class TicketStatus(enum.Enum):
    open = "open"
    in_progress = "in_progress"
    waiting_customer = "waiting_customer"
    resolved = "resolved"
    closed = "closed"
    escalated = "escalated"


class ChannelType(enum.Enum):
    webform = "webform"
    gmail = "gmail"
    whatsapp = "whatsapp"


class SentimentType(enum.Enum):
    positive = "positive"
    neutral = "neutral"
    negative = "negative"
    urgent = "urgent"


class Customer(Base):
    """Customer table - stores customer information"""
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    phone = Column(String(50), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    is_vip = Column(Boolean, default=False)
    total_tickets = Column(Integer, default=0)
    metadata_json = Column(JSON, default=dict)

    # Relationships
    tickets = relationship("Ticket", back_populates="customer", cascade="all, delete-orphan")


class Ticket(Base):
    """Ticket table - stores support tickets"""
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(String(50), unique=True, index=True, nullable=False)
    channel = Column(SQLEnum(ChannelType), nullable=False)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    customer_email = Column(String(255), nullable=False)
    customer_name = Column(String(255), nullable=False)
    subject = Column(String(500), nullable=False)
    message = Column(Text, nullable=False)
    status = Column(SQLEnum(TicketStatus), default=TicketStatus.open)
    priority = Column(String(20), default="normal")  # low, normal, high, critical
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    assigned_to = Column(String(255), nullable=True)
    thread_id = Column(String(255), nullable=True)  # For email/WhatsApp threading
    metadata_json = Column(JSON, default=dict)

    # Relationships
    customer = relationship("Customer", back_populates="tickets")
    responses = relationship("Response", back_populates="ticket", cascade="all, delete-orphan")
    sentiment = relationship("SentimentAnalysis", back_populates="ticket", uselist=False)
    escalations = relationship("Escalation", back_populates="ticket", cascade="all, delete-orphan")


class Response(Base):
    """Response table - stores agent responses to tickets"""
    __tablename__ = "responses"

    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(Integer, ForeignKey("tickets.id"), nullable=False)
    response_text = Column(Text, nullable=False)
    response_type = Column(String(50), default="ai")  # ai, human, template
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    sentiment_score = Column(Float, nullable=True)
    metadata_json = Column(JSON, default=dict)

    # Relationships
    ticket = relationship("Ticket", back_populates="responses")


class Channel(Base):
    """Channel table - stores channel configuration"""
    __tablename__ = "channels"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)  # gmail, whatsapp, webform
    is_active = Column(Boolean, default=True)
    config = Column(JSON, default=dict)
    webhook_url = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class SentimentAnalysis(Base):
    """Sentiment Analysis table - stores AI sentiment analysis results"""
    __tablename__ = "sentiment_analysis"

    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(Integer, ForeignKey("tickets.id"), unique=True, nullable=False)
    sentiment = Column(SQLEnum(SentimentType), nullable=False)
    confidence_score = Column(Float, nullable=False)
    keywords = Column(JSON, default=list)
    urgency_level = Column(Integer, default=1)  # 1-10
    analyzed_at = Column(DateTime(timezone=True), server_default=func.now())
    model_used = Column(String(100), nullable=True)

    # Relationships
    ticket = relationship("Ticket", back_populates="sentiment")


class Escalation(Base):
    """Escalation table - stores escalated tickets"""
    __tablename__ = "escalations"

    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(Integer, ForeignKey("tickets.id"), nullable=False)
    reason = Column(String(500), nullable=False)
    escalated_by = Column(String(255), nullable=False)  # ai or human
    escalated_to = Column(String(255), nullable=True)  # person/team
    status = Column(String(50), default="pending")  # pending, in_progress, resolved
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    notes = Column(Text, nullable=True)

    # Relationships
    ticket = relationship("Ticket", back_populates="escalations")


class KnowledgeBaseArticle(Base):
    """Knowledge Base table - stores help articles for AI reference"""
    __tablename__ = "knowledge_base"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), nullable=False)
    content = Column(Text, nullable=False)
    category = Column(String(100), nullable=True)
    tags = Column(JSON, default=list)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    usage_count = Column(Integer, default=0)


class AuditLog(Base):
    """Audit Log table - stores all system actions for compliance"""
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    action = Column(String(100), nullable=False)
    entity_type = Column(String(50), nullable=False)  # ticket, customer, response
    entity_id = Column(Integer, nullable=True)
    user_id = Column(String(255), nullable=True)
    details = Column(JSON, default=dict)
    ip_address = Column(String(50), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class SessionData(Base):
    """Session Data table - stores conversation context"""
    __tablename__ = "session_data"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(255), unique=True, nullable=False)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=True)
    channel = Column(String(50), nullable=False)
    context = Column(JSON, default=dict)
    conversation_history = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=True)
    is_active = Column(Boolean, default=True)
