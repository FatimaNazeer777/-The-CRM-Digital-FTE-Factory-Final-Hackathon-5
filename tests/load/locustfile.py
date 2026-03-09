"""
FlowSync Customer Success FTE - Load Testing with Locust
Tests API performance under load
"""

from locust import HttpUser, task, between, events
import random
import json
from datetime import datetime


class CustomerSuccessUser(HttpUser):
    """Simulated user for load testing"""
    
    wait_time = between(1, 3)  # Wait 1-3 seconds between tasks
    
    def on_start(self):
        """Called when a simulated user starts"""
        self.ticket_ids = []
    
    @task(3)
    def submit_ticket_webform(self):
        """Submit a support ticket via webform"""
        payload = {
            "channel": "webform",
            "customer_name": f"Load Test User {random.randint(1, 1000)}",
            "customer_email": f"loadtest{random.randint(1, 1000)}@example.com",
            "subject": f"Load Test Issue {random.randint(1, 1000)}",
            "message": "This is a load test message. Please ignore."
        }
        
        with self.client.post("/api/tickets/submit", json=payload, catch_response=True) as response:
            if response.status_code == 200:
                data = response.json()
                if 'ticket_id' in data:
                    self.ticket_ids.append(data['ticket_id'])
                    response.success()
                else:
                    response.failure("No ticket_id in response")
            else:
                response.failure(f"Status code: {response.status_code}")
    
    @task(2)
    def submit_ticket_whatsapp(self):
        """Submit a support ticket via WhatsApp"""
        payload = {
            "channel": "whatsapp",
            "customer_name": f"WhatsApp User {random.randint(1, 1000)}",
            "customer_email": f"+1234567{random.randint(1000, 9999)}",
            "subject": "WhatsApp Support Request",
            "message": "Need help via WhatsApp",
            "phone": f"+1234567{random.randint(1000, 9999)}"
        }
        
        self.client.post("/api/tickets/submit", json=payload)
    
    @task(2)
    def submit_ticket_gmail(self):
        """Submit a support ticket via Gmail"""
        payload = {
            "channel": "gmail",
            "customer_name": f"Gmail User {random.randint(1, 1000)}",
            "customer_email": f"user{random.randint(1, 1000)}@gmail.com",
            "subject": "Email Support Request",
            "message": "Need help via email"
        }
        
        self.client.post("/api/tickets/submit", json=payload)
    
    @task(5)
    def get_ticket_status(self):
        """Get ticket status by ID"""
        if self.ticket_ids:
            ticket_id = random.choice(self.ticket_ids)
            self.client.get(f"/api/tickets/{ticket_id}")
    
    @task(4)
    def list_tickets(self):
        """List all tickets"""
        self.client.get("/api/tickets")
    
    @task(3)
    def list_tickets_filtered(self):
        """List tickets with status filter"""
        status = random.choice(['open', 'resolved', 'responded'])
        self.client.get(f"/api/tickets?status={status}")
    
    @task(6)
    def get_stats(self):
        """Get support statistics"""
        self.client.get("/api/stats")
    
    @task(1)
    def health_check(self):
        """Health check endpoint"""
        self.client.get("/health")
    
    @task(1)
    def root_endpoint(self):
        """Root endpoint"""
        self.client.get("/")


class HeavyLoadUser(HttpUser):
    """Heavy load user for stress testing"""
    
    wait_time = between(0.1, 0.5)  # Very short wait time
    
    @task
    def rapid_ticket_submission(self):
        """Rapidly submit tickets"""
        payload = {
            "channel": "webform",
            "customer_name": "Heavy Load User",
            "customer_email": f"heavy{random.randint(1, 10000)}@example.com",
            "subject": "Heavy Load Test",
            "message": "Stress testing the system"
        }
        self.client.post("/api/tickets/submit", json=payload)


class APIHealthUser(HttpUser):
    """User for API health monitoring"""
    
    wait_time = between(5, 10)
    
    @task
    def health_check(self):
        """Monitor health endpoint"""
        self.client.get("/health")
    
    @task
    def stats_check(self):
        """Monitor stats endpoint"""
        self.client.get("/api/stats")


# Event handlers
@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    """Called when load test starts"""
    print("=" * 60)
    print("FlowSync FTE Load Test Starting")
    print("=" * 60)
    print(f"Target: {environment.host}")
    print(f"Start time: {datetime.now().isoformat()}")


@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    """Called when load test stops"""
    print("=" * 60)
    print("FlowSync FTE Load Test Complete")
    print("=" * 60)
    print(f"End time: {datetime.now().isoformat()}")
    
    # Print summary statistics
    stats = environment.stats
    print(f"\nTotal Requests: {stats.total.num_requests}")
    print(f"Total Failures: {stats.total.num_failures}")
    print(f"Failure Rate: {(stats.total.num_failures / max(stats.total.num_requests, 1)) * 100:.2f}%")
    print(f"Average Response Time: {stats.total.avg_response_time:.2f}ms")
    print(f"Requests/sec: {stats.total.current_rps:.2f}")


@events.request.add_listener
def on_request(request_type, name, response_time, response_length, response, 
               context, exception, start_time, url, **kwargs):
    """Called on each request"""
    if exception:
        print(f"Request failed: {name} - {exception}")


if __name__ == "__main__":
    import os
    os.system("locust -f locustfile.py --host=http://localhost:8000")
