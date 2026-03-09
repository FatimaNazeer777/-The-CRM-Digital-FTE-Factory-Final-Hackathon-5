"""
FlowSync Customer Success FTE - Agent Tests
"""

import pytest
import sys
import os
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestCustomerSuccessAgent:
    """Tests for Customer Success Agent"""

    def test_agent_initialization(self):
        """Test agent initializes correctly"""
        from src.agent.customer_success_agent import CustomerSuccessAgent
        
        agent = CustomerSuccessAgent(use_database=False)
        assert agent is not None
        assert agent.tickets == [] or isinstance(agent.tickets, list)
        agent.close()

    def test_create_ticket_webform(self):
        """Test creating a ticket via webform"""
        from src.agent.customer_success_agent import CustomerSuccessAgent
        
        agent = CustomerSuccessAgent(use_database=False)
        
        ticket_id = agent.create_ticket(
            channel='webform',
            customer_email='test@example.com',
            customer_name='Test User',
            subject='Test Subject',
            message='Test message content'
        )
        
        assert ticket_id.startswith('TKT-')
        agent.close()

    def test_create_ticket_gmail(self):
        """Test creating a ticket via Gmail"""
        from src.agent.customer_success_agent import CustomerSuccessAgent
        
        agent = CustomerSuccessAgent(use_database=False)
        
        ticket_id = agent.create_ticket(
            channel='gmail',
            customer_email='customer@gmail.com',
            customer_name='Gmail User',
            subject='Email Support',
            message='Need help via email'
        )
        
        assert ticket_id.startswith('TKT-')
        agent.close()

    def test_create_ticket_whatsapp(self):
        """Test creating a ticket via WhatsApp"""
        from src.agent.customer_success_agent import CustomerSuccessAgent
        
        agent = CustomerSuccessAgent(use_database=False)
        
        ticket_id = agent.create_ticket(
            channel='whatsapp',
            customer_email='+1234567890',
            customer_name='WhatsApp User',
            subject='Chat Support',
            message='Need help via WhatsApp'
        )
        
        assert ticket_id.startswith('TKT-')
        agent.close()

    def test_get_ticket(self):
        """Test retrieving a ticket"""
        from src.agent.customer_success_agent import CustomerSuccessAgent
        
        agent = CustomerSuccessAgent(use_database=False)
        
        # Create ticket
        ticket_id = agent.create_ticket(
            channel='webform',
            customer_email='test@example.com',
            customer_name='Test User',
            subject='Test',
            message='Test message'
        )
        
        # Retrieve ticket
        ticket = agent.get_ticket(ticket_id)
        
        assert ticket is not None
        assert ticket['ticket_id'] == ticket_id
        assert ticket['channel'] == 'webform'
        agent.close()

    def test_get_nonexistent_ticket(self):
        """Test retrieving a nonexistent ticket"""
        from src.agent.customer_success_agent import CustomerSuccessAgent
        
        agent = CustomerSuccessAgent(use_database=False)
        
        ticket = agent.get_ticket('TKT-NONEXISTENT')
        
        assert ticket is None
        agent.close()

    def test_add_response(self):
        """Test adding a response to a ticket"""
        from src.agent.customer_success_agent import CustomerSuccessAgent
        
        agent = CustomerSuccessAgent(use_database=False)
        
        ticket_id = agent.create_ticket(
            channel='webform',
            customer_email='test@example.com',
            customer_name='Test User',
            subject='Test',
            message='Test message'
        )
        
        agent.add_response(ticket_id, "Thank you for contacting us. How can I help?")
        
        ticket = agent.get_ticket(ticket_id)
        assert len(ticket['responses']) >= 1
        assert ticket['status'] == 'responded'
        agent.close()

    def test_process_message(self):
        """Test processing a complete message"""
        from src.agent.customer_success_agent import CustomerSuccessAgent
        
        agent = CustomerSuccessAgent(use_database=False)
        
        result = agent.process_message(
            channel='webform',
            customer_email='test@example.com',
            customer_name='Test User',
            subject='Help needed',
            message='I need assistance with my account'
        )
        
        assert 'ticket_id' in result
        assert 'response' in result
        assert result['status'] == 'success'
        assert result['channel'] == 'webform'
        agent.close()

    def test_generate_response_channels(self):
        """Test response generation for different channels"""
        from src.agent.customer_success_agent import CustomerSuccessAgent
        
        agent = CustomerSuccessAgent(use_database=False)
        
        # Gmail response
        gmail_response = agent.generate_response(
            channel='gmail',
            subject='Password Reset',
            message='Forgot password',
            customer_name='John'
        )
        assert 'Dear John' in gmail_response
        assert 'FlowSync Support' in gmail_response
        
        # WhatsApp response
        whatsapp_response = agent.generate_response(
            channel='whatsapp',
            subject='Help',
            message='Need help',
            customer_name='Jane'
        )
        assert 'Hi Jane' in whatsapp_response
        
        # Webform response
        webform_response = agent.generate_response(
            channel='webform',
            subject='Question',
            message='Have a question',
            customer_name='Bob'
        )
        assert 'Hello Bob' in webform_response
        
        agent.close()


class TestSentimentAnalysis:
    """Tests for Sentiment Analysis"""

    def test_sentiment_positive(self):
        """Test positive sentiment detection"""
        from src.ai.sentiment_analyzer import SentimentAnalyzer
        
        analyzer = SentimentAnalyzer()
        result = analyzer.analyze("I love your product! It's amazing!")
        
        assert result['sentiment'] == 'positive'
        assert result['confidence'] >= 0.6

    def test_sentiment_negative(self):
        """Test negative sentiment detection"""
        from src.ai.sentiment_analyzer import SentimentAnalyzer
        
        analyzer = SentimentAnalyzer()
        result = analyzer.analyze("This is terrible. I'm frustrated.")
        
        assert result['sentiment'] == 'negative'

    def test_sentiment_urgent(self):
        """Test urgent sentiment detection"""
        from src.ai.sentiment_analyzer import SentimentAnalyzer
        
        analyzer = SentimentAnalyzer()
        result = analyzer.analyze("URGENT! Critical issue! Need help ASAP!")
        
        assert result['sentiment'] == 'urgent'
        assert result['urgency_level'] >= 5

    def test_sentiment_neutral(self):
        """Test neutral sentiment detection"""
        from src.ai.sentiment_analyzer import SentimentAnalyzer
        
        analyzer = SentimentAnalyzer()
        result = analyzer.analyze("I have a question about my account.")
        
        assert result['sentiment'] == 'neutral'


class TestAPIEndpoints:
    """Tests for API endpoints"""

    def test_health_check(self):
        """Test health check endpoint"""
        from fastapi.testclient import TestClient
        from api.main import app
        
        client = TestClient(app)
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'healthy'
        assert 'version' in data
        assert 'timestamp' in data

    def test_root_endpoint(self):
        """Test root endpoint"""
        from fastapi.testclient import TestClient
        from api.main import app
        
        client = TestClient(app)
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert 'message' in data
        assert 'status' in data

    def test_submit_ticket(self):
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
        assert 'status' in data

    def test_get_stats(self):
        """Test stats endpoint"""
        from fastapi.testclient import TestClient
        from api.main import app
        
        client = TestClient(app)
        response = client.get("/api/stats")
        
        assert response.status_code == 200
        data = response.json()
        assert 'total_tickets' in data
        assert 'channels' in data
        assert 'resolution_rate' in data


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
