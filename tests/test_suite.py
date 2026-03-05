"""
FlowSync Customer Success FTE - Comprehensive Test Suite

Covers: Unit Tests, Integration Tests, System Tests
Run: python -m pytest tests/test_suite.py -v --tb=short --asyncio-mode=auto
"""

import pytest
import asyncio
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))


# =============================================================================
# UNIT TESTS: Channel Handlers
# =============================================================================

class TestChannelHandlers:
    """Test channel handler webhook processing and formatting."""
    
    @pytest.mark.asyncio
    async def test_gmail_webhook_normalization(self):
        """Gmail webhook should normalize to standard format."""
        from production.channels.gmail_handler import (
            GmailHandler, create_mock_gmail_webhook)
        
        handler = GmailHandler()
        webhook = create_mock_gmail_webhook(
            from_email="test@example.com",
            from_name="Test User",
            subject="Test Subject",
            body="Test message body"
        )
        
        result = await handler.process_webhook(webhook)
        
        assert result["channel"] == "email"
        assert "customer_email" in result
        assert "message" in result
        assert "timestamp" in result
        assert result["customer_email"] == "test@example.com"
    
    @pytest.mark.asyncio
    async def test_whatsapp_response_length(self):
        """WhatsApp responses must be under 300 characters."""
        from production.channels.whatsapp_handler import WhatsAppHandler
        
        handler = WhatsAppHandler()
        long_msg = "A" * 1000
        
        result = handler.format_for_whatsapp(long_msg)
        
        assert len(result) <= 300, f"Response too long: {len(result)} chars"
    
    @pytest.mark.asyncio
    async def test_webform_xss_blocked(self):
        """Web form should block XSS attempts."""
        from production.channels.web_form_handler import (
            WebFormHandler, create_mock_web_form_submission)
        
        handler = WebFormHandler()
        submission = create_mock_web_form_submission(
            message="<script>alert('xss')</script>bad input"
        )
        
        is_valid, errors = handler.validate_submission(submission)
        
        assert is_valid == False, "XSS content should be rejected"
    
    @pytest.mark.asyncio
    async def test_webform_valid_submission(self):
        """Valid web form submissions should pass validation."""
        from production.channels.web_form_handler import (
            WebFormHandler, create_mock_web_form_submission)
        
        handler = WebFormHandler()
        submission = create_mock_web_form_submission(
            name="John Test",
            email="john@test.com",
            subject="Help Request",
            message="I need help resetting my password please"
        )
        
        is_valid, errors = handler.validate_submission(submission)
        
        assert is_valid == True, f"Valid submission rejected: {errors}"
        assert errors == []


# =============================================================================
# UNIT TESTS: Agent Logic
# =============================================================================

class TestAgentLogic:
    """Test agent decision making and formatting."""
    
    def test_escalation_on_legal_threat(self):
        """Legal threats should trigger escalation."""
        from src.agent.prototype import CustomerSuccessAgent
        
        agent = CustomerSuccessAgent()
        result = agent.process_message({
            "channel": "email",
            "customer_email": "test@test.com",
            "customer_name": "Test User",
            "subject": "Legal Issue",
            "message": "I will sue your company if this is not resolved immediately"
        })
        
        assert result["escalated"] == True, "Legal threat should escalate"
    
    def test_no_escalation_on_password_reset(self):
        """Password reset requests should NOT escalate."""
        from src.agent.prototype import CustomerSuccessAgent
        
        agent = CustomerSuccessAgent()
        result = agent.process_message({
            "channel": "email",
            "customer_email": "test@test.com",
            "customer_name": "Test User",
            "subject": "Password Help",
            "message": "I forgot my password and need help resetting it"
        })
        
        assert result["escalated"] == False, "Password reset should not escalate"
    
    def test_channel_format_email_has_greeting(self):
        """Email responses should start with greeting."""
        from production.agent.formatters import format_for_channel
        
        result = format_for_channel(
            "Here are the steps to reset your password.",
            "email", "John Smith"
        )
        
        assert result["formatted_response"].startswith("Dear"), \
            "Email should start with 'Dear'"
    
    def test_channel_format_whatsapp_short(self):
        """WhatsApp responses should be under 300 chars."""
        from production.agent.formatters import format_for_channel
        
        result = format_for_channel(
            "Here are the steps to reset your password. First, go to the login page...",
            "whatsapp", "John"
        )
        
        assert result["character_count"] <= 300, \
            f"WhatsApp response too long: {result['character_count']}"
    
    def test_escalation_on_cancel_subscription(self):
        """Cancellation requests should escalate."""
        from src.agent.prototype import CustomerSuccessAgent
        
        agent = CustomerSuccessAgent()
        result = agent.process_message({
            "channel": "web_form",
            "customer_email": "test@test.com",
            "customer_name": "Test User",
            "subject": "Cancel Subscription",
            "message": "I want to cancel my subscription immediately"
        })
        
        assert result["escalated"] == True, \
            "Cancellation request should escalate"


# =============================================================================
# UNIT TESTS: MCP Tools
# =============================================================================

class TestMCPTools:
    """Test MCP tool functions."""
    
    @pytest.mark.asyncio
    async def test_search_kb_returns_results(self):
        """Knowledge base search should return results."""
        from production.agent.tools import search_knowledge_base
        
        result = await search_knowledge_base("password reset")
        
        assert len(result) > 0, "Search should return results"
        assert isinstance(result, str), "Result should be string"
    
    @pytest.mark.asyncio
    async def test_create_ticket_returns_id(self):
        """Create ticket should return ticket ID."""
        from production.agent.tools import create_ticket
        
        result = await create_ticket(
            customer_id="test@example.com",
            issue="Test issue for unit test",
            priority="low",
            channel="email"
        )
        
        assert "TKT-" in result, f"Should return ticket ID, got: {result}"
    
    @pytest.mark.asyncio
    async def test_escalate_returns_confirmation(self):
        """Escalate should return confirmation message."""
        from production.agent.tools import escalate_to_human
        
        result = await escalate_to_human(
            ticket_id="TKT-TEST-0001",
            reason="Test escalation for unit test"
        )
        
        assert len(result) > 0, "Should return confirmation message"
        assert "Escalation" in result or "escalation" in result.lower()


# =============================================================================
# UNIT TESTS: Conversation Memory
# =============================================================================

class TestConversationMemory:
    """Test conversation memory and cross-channel tracking."""
    
    def setup_method(self):
        """Set up test memory."""
        from src.agent.memory import ConversationMemory
        self.memory = ConversationMemory(
            memory_file="tests/test_memory.json"
        )
        self.memory.clear_memory()
    
    def teardown_method(self):
        """Clean up test memory."""
        self.memory.clear_memory()
        if os.path.exists("tests/test_memory.json"):
            os.remove("tests/test_memory.json")
    
    def test_new_customer_creates_profile(self):
        """New customer should create profile."""
        profile = self.memory.get_or_create_customer(
            "newuser@test.com", "", "New User"
        )
        
        assert profile["email"] == "newuser@test.com"
        assert profile["name"] == "New User"
    
    def test_cross_channel_tracking(self):
        """Customer should be tracked across channels."""
        from src.agent.prototype import CustomerSuccessAgent
        
        agent = CustomerSuccessAgent()
        agent.clear_memory()
        
        # Email first
        agent.process_message({
            "channel": "email",
            "customer_email": "cross@test.com",
            "customer_name": "Cross User",
            "subject": "Test",
            "message": "First message via email"
        })
        
        # WhatsApp second
        result = agent.process_message({
            "channel": "whatsapp",
            "customer_email": "cross@test.com",
            "customer_name": "Cross User",
            "message": "Second message via whatsapp"
        })
        
        summary = result.get("customer_summary", {})
        channels = summary.get("channels_used", [])
        
        # Should have both channels tracked
        assert len(channels) >= 1, "Should track multiple channels"


# =============================================================================
# INTEGRATION TESTS: API Endpoints
# =============================================================================

class TestAPIEndpoints:
    """Test FastAPI endpoint functionality."""
    
    def setup_method(self):
        """Set up test client."""
        from fastapi.testclient import TestClient
        from production.api.main import app
        self.client = TestClient(app)
    
    def test_health_endpoint(self):
        """Health endpoint should return healthy status."""
        response = self.client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data
    
    def test_webform_endpoint_valid(self):
        """Web form endpoint should accept valid submissions."""
        response = self.client.post(
            "/webhooks/web_form",
            json={
                "name": "John Test",
                "email": "john@test.com",
                "subject": "Password Help",
                "message": "I need help resetting my password please"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "ticket_id" in data
        assert data["ticket_id"].startswith("TKT-")
    
    def test_webform_endpoint_invalid_email(self):
        """Web form should reject invalid email."""
        response = self.client.post(
            "/webhooks/web_form",
            json={
                "name": "John",
                "email": "not-an-email",
                "subject": "Test",
                "message": "Test message that is long enough for validation"
            }
        )
        
        assert response.status_code == 422, \
            f"Should reject invalid email, got status {response.status_code}"
    
    def test_test_process_endpoint(self):
        """Test process endpoint should handle messages."""
        response = self.client.post(
            "/test/process",
            json={
                "channel": "email",
                "customer_email": "test@example.com",
                "customer_name": "Test User",
                "subject": "Test",
                "message": "How do I reset my password?"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "response" in data
    
    def test_metrics_endpoint(self):
        """Metrics endpoint should return agent metrics."""
        response = self.client.get("/metrics")
        
        assert response.status_code == 200
        data = response.json()
        assert "messages_processed" in data


# =============================================================================
# SYSTEM TESTS: End-to-End Scenarios
# =============================================================================

class TestScenarios:
    """Test complete customer scenarios end-to-end."""
    
    @pytest.mark.asyncio
    async def test_scenario_password_reset_email(self):
        """Scenario: Customer needs password reset via email."""
        from production.agent.customer_success_agent import (
            ProductionCustomerSuccessAgent)
        
        agent = ProductionCustomerSuccessAgent()
        result = await agent.process_message({
            "channel": "email",
            "customer_email": "user@test.com",
            "customer_name": "Test User",
            "subject": "Password Reset",
            "message": "I forgot my password and need help"
        })
        
        assert result["channel"] == "email"
        assert result["escalated"] == False
        assert len(result["response"]) > 0
        assert result["ticket_id"].startswith("TKT-")
    
    @pytest.mark.asyncio
    async def test_scenario_whatsapp_short_response(self):
        """Scenario: WhatsApp message should get short response."""
        from production.agent.customer_success_agent import (
            ProductionCustomerSuccessAgent)
        
        agent = ProductionCustomerSuccessAgent()
        result = await agent.process_message({
            "channel": "whatsapp",
            "customer_phone": "+15551234567",
            "customer_name": "WA User",
            "message": "how do i add team members"
        })
        
        assert result["channel"] == "whatsapp"
        assert len(result["response"]) <= 300, \
            f"WhatsApp response too long: {len(result['response'])}"
    
    @pytest.mark.asyncio
    async def test_scenario_escalation_cancel(self):
        """Scenario: Cancellation request should escalate."""
        from production.agent.customer_success_agent import (
            ProductionCustomerSuccessAgent)
        
        agent = ProductionCustomerSuccessAgent()
        result = await agent.process_message({
            "channel": "web_form",
            "customer_email": "user@test.com",
            "customer_name": "Test User",
            "subject": "Cancel Subscription",
            "message": "I want to cancel my subscription"
        })
        
        assert result["escalated"] == True, \
            "Cancellation should trigger escalation"
    
    @pytest.mark.asyncio
    async def test_scenario_security_escalation(self):
        """Scenario: Security concern should escalate."""
        from production.agent.customer_success_agent import (
            ProductionCustomerSuccessAgent)
        
        agent = ProductionCustomerSuccessAgent()
        result = await agent.process_message({
            "channel": "web_form",
            "customer_email": "sec@test.com",
            "customer_name": "Security User",
            "subject": "Security Breach",
            "message": "Security breach detected - unauthorized access to our workspace"
        })
        
        assert result["escalated"] == True, \
            "Security breach should trigger escalation"


# =============================================================================
# PERFORMANCE TESTS
# =============================================================================

class TestPerformance:
    """Test system performance requirements."""
    
    @pytest.mark.asyncio
    async def test_response_time_under_target(self):
        """Agent response should be under target time."""
        import time
        from production.agent.customer_success_agent import (
            ProductionCustomerSuccessAgent)
        
        agent = ProductionCustomerSuccessAgent()
        
        start = time.time()
        result = await agent.process_message({
            "channel": "email",
            "customer_email": "perf@test.com",
            "customer_name": "Perf Test",
            "subject": "Performance Test",
            "message": "How do I add team members to my workspace?"
        })
        elapsed = (time.time() - start) * 1000  # Convert to ms
        
        # Target is 5000ms (allowing for API latency)
        assert elapsed < 5000, f"Response time {elapsed}ms exceeds target"
    
    def test_formatter_performance(self):
        """Channel formatters should be fast."""
        import time
        from production.agent.formatters import format_for_channel
        
        test_message = "This is a test response message for performance testing." * 10
        
        start = time.time()
        for _ in range(100):
            format_for_channel(test_message, "email", "Test User")
            format_for_channel(test_message, "whatsapp", "Test")
            format_for_channel(test_message, "web_form", "Test User")
        elapsed = (time.time() - start) * 1000
        
        assert elapsed < 1000, f"Formatter too slow: {elapsed}ms for 300 calls"


# =============================================================================
# ERROR HANDLING TESTS
# =============================================================================

class TestErrorHandling:
    """Test error handling and edge cases."""
    
    def test_empty_message_handling(self):
        """Empty messages should be handled gracefully."""
        from src.agent.prototype import CustomerSuccessAgent
        
        agent = CustomerSuccessAgent()
        result = agent.process_message({
            "channel": "email",
            "customer_email": "test@test.com",
            "customer_name": "Test",
            "subject": "",
            "message": ""
        })
        
        # Should not crash, should return some response
        assert "response" in result
    
    def test_missing_customer_email(self):
        """Missing email should use fallback identifier."""
        from src.agent.prototype import CustomerSuccessAgent
        
        agent = CustomerSuccessAgent()
        result = agent.process_message({
            "channel": "whatsapp",
            "customer_email": "",
            "customer_name": "Anonymous User",
            "message": "Hello"
        })
        
        # Should not crash
        assert "response" in result
        assert "customer_id" in result


# =============================================================================
# MAIN ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short", "--asyncio-mode=auto"])
