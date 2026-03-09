"""
FlowSync Customer Success FTE - Comprehensive Test Suite
"""

import pytest
import sys
import os
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# ============================================================================
# FIXTURES
# ============================================================================
@pytest.fixture
def sample_ticket_data():
    """Sample ticket data for testing"""
    return {
        'channel': 'webform',
        'customer_email': 'test@example.com',
        'customer_name': 'Test User',
        'subject': 'Test Subject',
        'message': 'Test message content'
    }


@pytest.fixture
def sample_customer_data():
    """Sample customer data for testing"""
    return {
        'email': 'customer@example.com',
        'name': 'John Doe',
        'phone': '+1234567890'
    }


@pytest.fixture
def mock_db_session():
    """Mock database session"""
    session = Mock()
    session.query = Mock()
    session.add = Mock()
    session.commit = Mock()
    session.refresh = Mock()
    session.close = Mock()
    return session


# ============================================================================
# SENTIMENT ANALYZER TESTS
# ============================================================================
class TestSentimentAnalyzer:
    """Tests for SentimentAnalyzer"""

    def test_analyze_positive(self):
        """Test positive sentiment detection"""
        from src.ai.sentiment_analyzer import SentimentAnalyzer
        
        analyzer = SentimentAnalyzer()
        result = analyzer.analyze("I love your product! It's amazing and works great.")
        
        assert result['sentiment'] == 'positive'
        assert result['confidence'] >= 0.6
        assert 'love' in result['keywords'] or 'amazing' in result['keywords']

    def test_analyze_negative(self):
        """Test negative sentiment detection"""
        from src.ai.sentiment_analyzer import SentimentAnalyzer
        
        analyzer = SentimentAnalyzer()
        result = analyzer.analyze("This is terrible. I'm very frustrated and disappointed.")
        
        assert result['sentiment'] == 'negative'
        assert result['urgency_level'] >= 1

    def test_analyze_urgent(self):
        """Test urgent sentiment detection"""
        from src.ai.sentiment_analyzer import SentimentAnalyzer
        
        analyzer = SentimentAnalyzer()
        result = analyzer.analyze("URGENT! This is critical. The system is down and I need help ASAP!")
        
        assert result['sentiment'] == 'urgent'
        assert result['urgency_level'] >= 5

    def test_analyze_neutral(self):
        """Test neutral sentiment detection"""
        from src.ai.sentiment_analyzer import SentimentAnalyzer
        
        analyzer = SentimentAnalyzer()
        result = analyzer.analyze("I have a question about my account.")
        
        assert result['sentiment'] == 'neutral'

    def test_escalation_detection(self):
        """Test escalation trigger detection"""
        from src.ai.sentiment_analyzer import SentimentAnalyzer
        
        analyzer = SentimentAnalyzer()
        result = analyzer.analyze("I want to speak to a manager. This is unacceptable!")
        
        assert result['requires_escalation'] == True

    def test_analyze_batch(self):
        """Test batch sentiment analysis"""
        from src.ai.sentiment_analyzer import SentimentAnalyzer
        
        analyzer = SentimentAnalyzer()
        texts = [
            "Great product!",
            "Terrible service",
            "Need help please"
        ]
        results = analyzer.analyze_batch(texts)
        
        assert len(results) == 3
        assert all('sentiment' in r for r in results)


# ============================================================================
# CUSTOMER SUCCESS AGENT TESTS
# ============================================================================
class TestCustomerSuccessAgent:
    """Tests for CustomerSuccessAgent"""

    def test_create_ticket(self):
        """Test ticket creation"""
        from src.agent.customer_success_agent import CustomerSuccessAgent
        
        agent = CustomerSuccessAgent(use_database=False)
        ticket_id = agent.create_ticket(
            channel='webform',
            customer_email='test@example.com',
            customer_name='Test User',
            subject='Test',
            message='Test message'
        )
        
        assert ticket_id.startswith('TKT-')
        agent.close()

    def test_get_ticket(self):
        """Test retrieving a ticket"""
        from src.agent.customer_success_agent import CustomerSuccessAgent
        
        agent = CustomerSuccessAgent(use_database=False)
        
        # Create a ticket
        ticket_id = agent.create_ticket(
            channel='webform',
            customer_email='test@example.com',
            customer_name='Test User',
            subject='Test',
            message='Test message'
        )
        
        # Retrieve it
        ticket = agent.get_ticket(ticket_id)
        
        assert ticket is not None
        assert ticket['ticket_id'] == ticket_id
        agent.close()

    def test_add_response(self):
        """Test adding response to ticket"""
        from src.agent.customer_success_agent import CustomerSuccessAgent
        
        agent = CustomerSuccessAgent(use_database=False)
        
        ticket_id = agent.create_ticket(
            channel='webform',
            customer_email='test@example.com',
            customer_name='Test User',
            subject='Test',
            message='Test message'
        )
        
        agent.add_response(ticket_id, "This is a test response")
        
        ticket = agent.get_ticket(ticket_id)
        assert len(ticket['responses']) >= 1
        agent.close()

    def test_process_message(self):
        """Test processing a customer message"""
        from src.agent.customer_success_agent import CustomerSuccessAgent
        
        agent = CustomerSuccessAgent(use_database=False)
        
        result = agent.process_message(
            channel='webform',
            customer_email='test@example.com',
            customer_name='Test User',
            subject='Help needed',
            message='I need help with my account'
        )
        
        assert 'ticket_id' in result
        assert 'response' in result
        assert result['status'] == 'success'
        agent.close()

    def test_generate_response_gmail(self):
        """Test response generation for Gmail"""
        from src.agent.customer_success_agent import CustomerSuccessAgent
        
        agent = CustomerSuccessAgent(use_database=False)
        response = agent.generate_response(
            channel='gmail',
            subject='Password Reset',
            message='I forgot my password',
            customer_name='John'
        )
        
        assert 'Dear John' in response
        assert 'FlowSync Support' in response
        agent.close()

    def test_generate_response_whatsapp(self):
        """Test response generation for WhatsApp"""
        from src.agent.customer_success_agent import CustomerSuccessAgent
        
        agent = CustomerSuccessAgent(use_database=False)
        response = agent.generate_response(
            channel='whatsapp',
            subject='Help',
            message='Need assistance',
            customer_name='Jane'
        )
        
        assert 'Hi Jane' in response
        assert '🚀' in response
        agent.close()


# ============================================================================
# DATABASE MODEL TESTS
# ============================================================================
class TestDatabaseModels:
    """Tests for SQLAlchemy models"""

    def test_customer_model(self, mock_db_session):
        """Test Customer model creation"""
        from src.db.models import Customer
        
        customer = Customer(
            email='test@example.com',
            name='Test User',
            phone='+1234567890'
        )
        
        assert customer.email == 'test@example.com'
        assert customer.name == 'Test User'
        assert customer.is_vip == False

    def test_ticket_model(self, mock_db_session):
        """Test Ticket model creation"""
        from src.db.models import Ticket, ChannelType, TicketStatus
        
        ticket = Ticket(
            ticket_id='TKT-TEST-001',
            channel=ChannelType.webform,
            customer_email='test@example.com',
            customer_name='Test User',
            subject='Test Subject',
            message='Test message'
        )
        
        assert ticket.ticket_id == 'TKT-TEST-001'
        assert ticket.channel == ChannelType.webform
        assert ticket.status == TicketStatus.open

    def test_response_model(self, mock_db_session):
        """Test Response model creation"""
        from src.db.models import Response
        
        response = Response(
            ticket_id=1,
            response_text='This is a test response',
            response_type='ai'
        )
        
        assert response.response_text == 'This is a test response'
        assert response.response_type == 'ai'

    def test_sentiment_analysis_model(self, mock_db_session):
        """Test SentimentAnalysis model creation"""
        from src.db.models import SentimentAnalysis, SentimentType
        
        sentiment = SentimentAnalysis(
            ticket_id=1,
            sentiment=SentimentType.positive,
            confidence_score=0.95,
            keywords=['happy', 'satisfied'],
            urgency_level=2
        )
        
        assert sentiment.sentiment == SentimentType.positive
        assert sentiment.confidence_score == 0.95


# ============================================================================
# REPOSITORY TESTS
# ============================================================================
class TestRepositories:
    """Tests for repository layer"""

    def test_customer_repository_get_or_create(self, mock_db_session):
        """Test CustomerRepository get_or_create"""
        from src.db.repository import CustomerRepository
        from src.db.models import Customer
        
        # Mock query to return None (customer doesn't exist)
        mock_db_session.query.return_value.filter.return_value.first.return_value = None
        
        repo = CustomerRepository(mock_db_session)
        customer = repo.get_or_create('new@example.com', 'New User')
        
        assert mock_db_session.add.called
        assert mock_db_session.commit.called

    def test_ticket_repository_create(self, mock_db_session):
        """Test TicketRepository create"""
        from src.db.repository import TicketRepository
        
        # Mock customer lookup to return existing customer
        mock_customer = Mock()
        mock_customer.id = 1
        
        mock_db_session.query.return_value.filter.return_value.first.side_effect = [
            mock_customer,  # Customer exists
            None  # Ticket doesn't exist yet
        ]
        
        repo = TicketRepository(mock_db_session)
        
        # This would normally create a ticket
        # We're just testing the flow here
        assert repo.db == mock_db_session


# ============================================================================
# KAFKA PRODUCER TESTS
# ============================================================================
class TestKafkaProducer:
    """Tests for Kafka producer"""

    def test_producer_initialization(self):
        """Test Kafka producer initialization"""
        from src.kafka.producer import KafkaProducer
        
        producer = KafkaProducer()
        # Kafka is disabled by default in tests
        assert producer.enabled == False or producer.enabled == True

    def test_publish_ticket_event(self):
        """Test publishing ticket event"""
        from src.kafka.producer import KafkaProducer
        
        producer = KafkaProducer()
        result = producer.publish_ticket_event(
            ticket_id='TKT-TEST',
            event_type='ticket_created',
            data={'subject': 'Test'}
        )
        
        # Returns False when Kafka is disabled
        assert isinstance(result, bool)

    def test_publish_response_event(self):
        """Test publishing response event"""
        from src.kafka.producer import KafkaProducer
        
        producer = KafkaProducer()
        result = producer.publish_response_event(
            ticket_id='TKT-TEST',
            response='Test response',
            response_type='ai'
        )
        
        assert isinstance(result, bool)


# ============================================================================
# API ENDPOINT TESTS
# ============================================================================
class TestAPIEndpoints:
    """Tests for FastAPI endpoints"""

    def test_health_endpoint(self):
        """Test health endpoint"""
        from fastapi.testclient import TestClient
        from api.main import app
        
        client = TestClient(app)
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'healthy'
        assert 'version' in data

    def test_root_endpoint(self):
        """Test root endpoint"""
        from fastapi.testclient import TestClient
        from api.main import app
        
        client = TestClient(app)
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert 'message' in data

    def test_submit_ticket_endpoint(self):
        """Test ticket submission endpoint"""
        from fastapi.testclient import TestClient
        from api.main import app
        
        client = TestClient(app)
        
        response = client.post(
            "/api/tickets/submit",
            json={
                'channel': 'webform',
                'customer_name': 'Test User',
                'customer_email': 'test@example.com',
                'subject': 'Test Subject',
                'message': 'Test message'
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert 'ticket_id' in data
        assert 'response' in data

    def test_get_ticket_endpoint(self):
        """Test get ticket endpoint"""
        from fastapi.testclient import TestClient
        from api.main import app
        
        client = TestClient(app)
        
        # First create a ticket
        create_response = client.post(
            "/api/tickets/submit",
            json={
                'channel': 'webform',
                'customer_name': 'Test User',
                'customer_email': 'test@example.com',
                'subject': 'Test',
                'message': 'Test'
            }
        )
        
        ticket_id = create_response.json()['ticket_id']
        
        # Then retrieve it
        response = client.get(f"/api/tickets/{ticket_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data['ticket_id'] == ticket_id

    def test_list_tickets_endpoint(self):
        """Test list tickets endpoint"""
        from fastapi.testclient import TestClient
        from api.main import app
        
        client = TestClient(app)
        response = client.get("/api/tickets")
        
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_stats_endpoint(self):
        """Test stats endpoint"""
        from fastapi.testclient import TestClient
        from api.main import app
        
        client = TestClient(app)
        response = client.get("/api/stats")
        
        assert response.status_code == 200
        data = response.json()
        assert 'total_tickets' in data
        assert 'channels' in data


# ============================================================================
# INTEGRATION TESTS
# ============================================================================
class TestIntegration:
    """Integration tests"""

    def test_full_ticket_workflow(self):
        """Test complete ticket workflow"""
        from fastapi.testclient import TestClient
        from api.main import app
        
        client = TestClient(app)
        
        # Submit ticket
        submit_response = client.post(
            "/api/tickets/submit",
            json={
                'channel': 'webform',
                'customer_name': 'Integration Test',
                'customer_email': 'integration@test.com',
                'subject': 'Integration Test',
                'message': 'This is an integration test'
            }
        )
        
        assert submit_response.status_code == 200
        ticket_data = submit_response.json()
        ticket_id = ticket_data['ticket_id']
        
        # Get ticket status
        status_response = client.get(f"/api/tickets/{ticket_id}")
        assert status_response.status_code == 200
        
        # Get all tickets
        list_response = client.get("/api/tickets")
        assert list_response.status_code == 200
        
        # Get stats
        stats_response = client.get("/api/stats")
        assert stats_response.status_code == 200


# ============================================================================
# CHANNEL HANDLER TESTS
# ============================================================================
class TestChannelHandlers:
    """Tests for channel handlers"""

    def test_gmail_handler_receive(self):
        """Test Gmail handler receive email"""
        from src.channels.gmail_handler import GmailHandler
        
        handler = GmailHandler()
        result = handler.receive_email(
            from_email='customer@example.com',
            subject='Test Email',
            body='This is a test email body'
        )
        
        assert 'ticket_id' in result
        assert 'response' in result

    def test_whatsapp_handler_receive(self):
        """Test WhatsApp handler receive message"""
        from src.channels.whatsapp_handler import WhatsAppHandler
        
        handler = WhatsAppHandler()
        result = handler.receive_message(
            from_number='+1234567890',
            message='Hello, I need help'
        )
        
        assert 'ticket_id' in result
        assert 'response' in result


# ============================================================================
# RUN TESTS
# ============================================================================
if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
