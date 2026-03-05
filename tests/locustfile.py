"""
FlowSync Customer Success FTE - Locust Load Test

Simulates concurrent users submitting support requests.
Run: locust -f tests/locustfile.py --headless -u 10 -r 2 --run-time 30s --host http://localhost:8000
"""

from locust import HttpUser, task, between
import json
import random

# Normal support messages (should be AI-handled)
MESSAGES = [
    "I forgot my password and need help resetting it",
    "How do I add team members to my workspace?",
    "The Slack integration is not syncing properly",
    "How do I export my project data?",
    "I need help setting up the GitHub integration",
    "How do I create recurring tasks?",
    "My notifications are not working correctly",
    "How do I change user permissions?",
    "Can you help me understand the pricing plans?",
    "How do I set up automations for my team?",
]

# Escalation messages (should route to human)
ESCALATION_MESSAGES = [
    "I want to cancel my subscription immediately",
    "I need to speak to a human agent please",
    "This is completely unacceptable, I am very frustrated",
    "I will sue your company if this is not resolved",
    "Your service is terrible and I want a refund",
]


class CustomerSuccessUser(HttpUser):
    """
    Simulates a customer using the support system.
    Wait time between 1-3 seconds to simulate realistic user behavior.
    """
    wait_time = between(1, 3)
    
    @task(5)
    def submit_web_form_normal(self):
        """
        Normal support request via web form.
        Weight: 5 (most common scenario)
        Expected: AI handles, no escalation
        """
        self.client.post(
            "/webhooks/web_form",
            json={
                "name": "Load Test User",
                "email": f"user{random.randint(1, 500)}@test.com",
                "subject": "Support Request",
                "message": random.choice(MESSAGES)
            },
            name="/webhooks/web_form [normal]"
        )
    
    @task(2)
    def submit_web_form_escalation(self):
        """
        Escalation request via web form.
        Weight: 2 (less common)
        Expected: Routes to human support
        """
        self.client.post(
            "/webhooks/web_form",
            json={
                "name": "Escalation User",
                "email": f"esc{random.randint(1, 100)}@test.com",
                "subject": "Urgent Issue",
                "message": random.choice(ESCALATION_MESSAGES)
            },
            name="/webhooks/web_form [escalation]"
        )
    
    @task(2)
    def test_process_email(self):
        """
        Direct agent test via email channel.
        Weight: 2
        """
        self.client.post(
            "/test/process",
            json={
                "channel": "email",
                "customer_email": f"email{random.randint(1, 500)}@test.com",
                "customer_name": "Email User",
                "subject": "Help Needed",
                "message": random.choice(MESSAGES)
            },
            name="/test/process [email]"
        )
    
    @task(2)
    def test_process_whatsapp(self):
        """
        Direct agent test via WhatsApp channel.
        Weight: 2
        """
        self.client.post(
            "/test/process",
            json={
                "channel": "whatsapp",
                "customer_phone": f"+155512{random.randint(10000, 99999)}",
                "customer_name": "WA User",
                "message": random.choice(MESSAGES)
            },
            name="/test/process [whatsapp]"
        )
    
    @task(1)
    def health_check(self):
        """
        Health check endpoint.
        Weight: 1 (occasional monitoring)
        """
        self.client.get("/health", name="/health")
    
    @task(1)
    def get_metrics(self):
        """
        Metrics endpoint.
        Weight: 1 (occasional monitoring)
        """
        self.client.get("/metrics", name="/metrics")
