"""
FlowSync Customer Success FTE - End-to-End Integration Tests

Tests the complete system flow for all 3 channels:
Channel Webhook → Channel Handler → Kafka Producer →
Kafka Consumer → Agent → PostgreSQL → Response
"""

import asyncio
import json
import logging
import sys
import time
from pathlib import Path
from datetime import datetime

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Import all components
from production.channels.gmail_handler import GmailHandler, create_mock_gmail_webhook
from production.channels.whatsapp_handler import WhatsAppHandler, create_mock_whatsapp_webhook
from production.channels.web_form_handler import WebFormHandler, create_mock_web_form_submission
from production.kafka_client import (
    KafkaProducerClient, 
    KafkaConsumerClient,
    TOPIC_INCOMING,
    TOPIC_RESPONSES,
    TOPIC_ESCALATIONS,
    TOPIC_METRICS,
)
from production.workers.message_processor import MessageProcessorWorker
from production.agent.customer_success_agent import ProductionCustomerSuccessAgent

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("test-e2e")

# =============================================================================
# Test Results Tracking
# =============================================================================

class TestResults:
    """Track test results."""
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.tests = []
        self.start_time = datetime.now()
    
    def record(self, name: str, passed: bool, details: str = ""):
        status = "PASS" if passed else "FAIL"
        self.tests.append((name, status, details))
        if passed:
            self.passed += 1
        else:
            self.failed += 1
    
    def print_summary(self):
        duration = (datetime.now() - self.start_time).total_seconds()
        
        print("\n" + "=" * 70)
        print("  E2E TEST SUMMARY")
        print("=" * 70)
        
        for name, status, details in self.tests:
            symbol = "✓" if status == "PASS" else "✗"
            print(f"  [{status}] {name}")
            if details and status == "FAIL":
                print(f"       {details}")
        
        print("\n" + "-" * 70)
        total = self.passed + self.failed
        print(f"  Total: {total} tests, {self.passed} passed, {self.failed} failed")
        if total > 0:
            print(f"  Pass Rate: {self.passed/total*100:.1f}%")
        print(f"  Duration: {duration:.1f}s")
        print("=" * 70)


results = TestResults()

# =============================================================================
# E2E Test 1: Email Channel
# =============================================================================

async def test_e2e_email():
    """
    E2E: Customer sends email about password reset.
    Expected: AI responds with steps, ticket created.
    """
    print("\n" + "=" * 70)
    print("  E2E TEST 1: Email Channel - Password Reset")
    print("=" * 70)
    
    # Setup
    gmail_handler = GmailHandler()
    producer = KafkaProducerClient()
    response_consumer = KafkaConsumerClient(group_id="e2e-test-email")
    
    await producer.start()
    await response_consumer.start([TOPIC_RESPONSES])
    
    received_responses = []
    
    async def response_handler(msg):
        received_responses.append(msg)
        logger.info(f"Response received: {msg.get('ticket_id')}")
    
    try:
        # Step 1: Simulate Gmail webhook arriving
        print("\n[Step 1] Simulating Gmail webhook...")
        webhook = create_mock_gmail_webhook(
            from_email="customer@example.com",
            from_name="John Customer",
            subject="Forgot password - need help",
            body="Hi, I forgot my password and the reset email isn't coming through. I've checked spam. Can you help?",
        )
        
        # Step 2: Process through Gmail handler
        print("[Step 2] Processing through Gmail handler...")
        normalized = await gmail_handler.process_webhook(webhook)
        print(f"  Normalized: channel={normalized.get('channel')}, email={normalized.get('customer_email')}")
        
        # Step 3: Send to Kafka
        print("[Step 3] Sending to Kafka...")
        sent = await producer.send_incoming_message(normalized)
        results.record("E2E Email: Send to Kafka", sent, "Message sent" if sent else "Failed")
        print(f"  Sent to Kafka: {sent}")
        
        # Step 4: Start worker to consume and process
        print("[Step 4] Starting worker to process message...")
        worker = MessageProcessorWorker()
        
        start_time = datetime.now()
        
        try:
            await asyncio.wait_for(
                worker.run(max_messages=1),
                timeout=60.0
            )
            processing_time = (datetime.now() - start_time).total_seconds()
            
            worker_success = worker.processed_count > 0
            results.record("E2E Email: Worker processed", worker_success, 
                          f"Processed {worker.processed_count} messages in {processing_time:.1f}s")
            print(f"  Worker processed: {worker.processed_count} messages in {processing_time:.1f}s")
            
        except asyncio.TimeoutError:
            results.record("E2E Email: Worker processed", False, "Timeout")
            print("  Worker timed out")
            processing_time = 60.0
        
        # Step 5: Verify response sent
        print("[Step 5] Checking for response...")
        await asyncio.sleep(1)
        
        try:
            await asyncio.wait_for(
                response_consumer.consume(response_handler, max_messages=5),
                timeout=3.0
            )
        except asyncio.TimeoutError:
            pass
        
        response_received = len(received_responses) > 0
        results.record("E2E Email: Response received", response_received,
                      f"Received {len(received_responses)} responses" if response_received else "No response")
        print(f"  Response received: {response_received}")
        
        # Print results
        if received_responses:
            response = received_responses[0]
            print(f"\n  === Results ===")
            print(f"  Ticket ID: {response.get('ticket_id', 'N/A')}")
            print(f"  Response preview: {response.get('response', '')[:200]}...")
            print(f"  Processing time: {processing_time:.1f}s")
        
        await worker.stop()
        
    except Exception as e:
        results.record("E2E Email: Complete flow", False, str(e))
        print(f"  Error: {e}")
    
    finally:
        await producer.stop()
        await response_consumer.stop()


# =============================================================================
# E2E Test 2: WhatsApp Channel
# =============================================================================

async def test_e2e_whatsapp():
    """
    E2E: Customer sends WhatsApp about team members.
    Expected: Short AI response (<300 chars), ticket in DB.
    """
    print("\n" + "=" * 70)
    print("  E2E TEST 2: WhatsApp Channel - Add Team Members")
    print("=" * 70)
    
    # Setup
    whatsapp_handler = WhatsAppHandler()
    producer = KafkaProducerClient()
    response_consumer = KafkaConsumerClient(group_id="e2e-test-whatsapp")
    
    await producer.start()
    await response_consumer.start([TOPIC_RESPONSES])
    
    received_responses = []
    
    async def response_handler(msg):
        received_responses.append(msg)
    
    try:
        # Step 1: Simulate WhatsApp webhook
        print("\n[Step 1] Simulating WhatsApp webhook...")
        webhook = create_mock_whatsapp_webhook(
            from_number="+15551234567",
            body="hey how do i add team members",
        )
        
        # Step 2: Process through WhatsApp handler
        print("[Step 2] Processing through WhatsApp handler...")
        normalized = await whatsapp_handler.process_webhook(webhook)
        print(f"  Normalized: channel={normalized.get('channel')}, phone={normalized.get('customer_phone')}")
        
        # Step 3: Send to Kafka
        print("[Step 3] Sending to Kafka...")
        sent = await producer.send_incoming_message(normalized)
        results.record("E2E WhatsApp: Send to Kafka", sent, "Message sent" if sent else "Failed")
        print(f"  Sent to Kafka: {sent}")
        
        # Step 4: Start worker
        print("[Step 4] Starting worker...")
        worker = MessageProcessorWorker()
        
        start_time = datetime.now()
        
        try:
            await asyncio.wait_for(
                worker.run(max_messages=1),
                timeout=60.0
            )
            processing_time = (datetime.now() - start_time).total_seconds()
            
            worker_success = worker.processed_count > 0
            results.record("E2E WhatsApp: Worker processed", worker_success,
                          f"Processed {worker.processed_count} in {processing_time:.1f}s")
            print(f"  Worker processed: {worker.processed_count} in {processing_time:.1f}s")
            
        except asyncio.TimeoutError:
            results.record("E2E WhatsApp: Worker processed", False, "Timeout")
            processing_time = 60.0
        
        # Step 5: Verify response
        print("[Step 5] Checking for response...")
        await asyncio.sleep(1)
        
        try:
            await asyncio.wait_for(
                response_consumer.consume(response_handler, max_messages=5),
                timeout=3.0
            )
        except asyncio.TimeoutError:
            pass
        
        response_received = len(received_responses) > 0
        results.record("E2E WhatsApp: Response received", response_received,
                      f"Received {len(received_responses)} responses" if response_received else "No response")
        print(f"  Response received: {response_received}")
        
        # Step 6: Verify response length < 300 chars
        if received_responses:
            response_text = received_responses[0].get('response', '')
            within_limit = len(response_text) <= 300
            results.record("E2E WhatsApp: Response <300 chars", within_limit,
                          f"Length: {len(response_text)} chars")
            print(f"  Response length: {len(response_text)} chars (limit: 300)")
            
            print(f"\n  === Results ===")
            print(f"  Ticket ID: {received_responses[0].get('ticket_id', 'N/A')}")
            print(f"  Response: {response_text[:150]}...")
        
        await worker.stop()
        
    except Exception as e:
        results.record("E2E WhatsApp: Complete flow", False, str(e))
        print(f"  Error: {e}")
    
    finally:
        await producer.stop()
        await response_consumer.stop()


# =============================================================================
# E2E Test 3: Web Form with Escalation
# =============================================================================

async def test_e2e_web_form_escalation():
    """
    E2E: Customer submits form to cancel subscription.
    Expected: Escalated to human, ticket marked escalated.
    """
    print("\n" + "=" * 70)
    print("  E2E TEST 3: Web Form - Cancel Subscription (Escalation)")
    print("=" * 70)
    
    # Setup
    web_form_handler = WebFormHandler()
    producer = KafkaProducerClient()
    response_consumer = KafkaConsumerClient(group_id="e2e-test-webform")
    escalation_consumer = KafkaConsumerClient(group_id="e2e-test-escalations")
    
    await producer.start()
    await response_consumer.start([TOPIC_RESPONSES])
    await escalation_consumer.start([TOPIC_ESCALATIONS])
    
    received_responses = []
    received_escalations = []
    
    async def response_handler(msg):
        received_responses.append(msg)
    
    async def escalation_handler(msg):
        received_escalations.append(msg)
    
    try:
        # Step 1: Create web form submission
        print("\n[Step 1] Creating web form submission...")
        submission = create_mock_web_form_submission(
            name="Carol Allen",
            email="carol@photography.studio",
            subject="Cancel subscription",
            message="Unfortunately we need to cancel our subscription. Business is slowing down. How do I do this?",
        )
        
        # Step 2: Process through web form handler
        print("[Step 2] Processing through Web Form handler...")
        normalized = await web_form_handler.process_submission(submission)
        print(f"  Normalized: channel={normalized.get('channel')}, email={normalized.get('customer_email')}")
        
        # Step 3: Send to Kafka
        print("[Step 3] Sending to Kafka...")
        sent = await producer.send_incoming_message(normalized)
        results.record("E2E Web Form: Send to Kafka", sent, "Message sent" if sent else "Failed")
        print(f"  Sent to Kafka: {sent}")
        
        # Step 4: Start worker
        print("[Step 4] Starting worker...")
        worker = MessageProcessorWorker()
        
        start_time = datetime.now()
        
        try:
            await asyncio.wait_for(
                worker.run(max_messages=1),
                timeout=60.0
            )
            processing_time = (datetime.now() - start_time).total_seconds()
            
            worker_success = worker.processed_count > 0
            results.record("E2E Web Form: Worker processed", worker_success,
                          f"Processed {worker.processed_count} in {processing_time:.1f}s")
            print(f"  Worker processed: {worker.processed_count} in {processing_time:.1f}s")
            
            # Check escalation count
            escalation_count = worker.escalation_count
            print(f"  Worker escalations: {escalation_count}")
            
        except asyncio.TimeoutError:
            results.record("E2E Web Form: Worker processed", False, "Timeout")
            processing_time = 60.0
        
        # Step 5: Verify response
        print("[Step 5] Checking for response...")
        await asyncio.sleep(1)
        
        try:
            await asyncio.wait_for(
                response_consumer.consume(response_handler, max_messages=5),
                timeout=3.0
            )
        except asyncio.TimeoutError:
            pass
        
        # Step 6: Verify escalation
        print("[Step 6] Checking for escalation...")
        try:
            await asyncio.wait_for(
                escalation_consumer.consume(escalation_handler, max_messages=5),
                timeout=3.0
            )
        except asyncio.TimeoutError:
            pass
        
        escalation_received = len(received_escalations) > 0
        results.record("E2E Web Form: Escalation received", escalation_received,
                      f"Received {len(received_escalations)} escalations" if escalation_received else "No escalation")
        print(f"  Escalation received: {escalation_received}")
        
        # Print results
        print(f"\n  === Results ===")
        if received_responses:
            response = received_responses[0]
            print(f"  Ticket ID: {response.get('ticket_id', 'N/A')}")
            print(f"  Escalated: {response.get('escalated', False)}")
            results.record("E2E Web Form: Response received", True, "Response received")
        
        if received_escalations:
            escalation = received_escalations[0]
            print(f"  Escalation reason: {escalation.get('reason', 'N/A')}")
            print(f"  Priority: {escalation.get('priority', 'N/A')}")
        
        await worker.stop()
        
    except Exception as e:
        results.record("E2E Web Form: Complete flow", False, str(e))
        print(f"  Error: {e}")
    
    finally:
        await producer.stop()
        await response_consumer.stop()
        await escalation_consumer.stop()


# =============================================================================
# E2E Test 4: Metrics Verification
# =============================================================================

async def test_e2e_metrics():
    """
    E2E: Verify metrics are recorded in Kafka.
    """
    print("\n" + "=" * 70)
    print("  E2E TEST 4: Metrics Verification")
    print("=" * 70)
    
    # Setup metrics consumer
    metrics_consumer = KafkaConsumerClient(group_id="e2e-test-metrics")
    await metrics_consumer.start([TOPIC_METRICS])
    
    received_metrics = []
    
    async def metrics_handler(msg):
        received_metrics.append(msg)
        logger.info(f"Metric received: {msg.get('metric_type')} = {msg.get('metric_value')}")
    
    try:
        # Consume metrics
        print("\n[Step 1] Consuming metrics from Kafka...")
        
        try:
            await asyncio.wait_for(
                metrics_consumer.consume(metrics_handler, max_messages=20),
                timeout=5.0
            )
        except asyncio.TimeoutError:
            pass
        
        metrics_received = len(received_metrics) > 0
        results.record("E2E Metrics: Metrics received", metrics_received,
                      f"Received {len(received_metrics)} metrics" if metrics_received else "No metrics")
        print(f"  Metrics received: {len(received_metrics)}")
        
        # Categorize metrics
        metric_types = {}
        for metric in received_metrics:
            mtype = metric.get('metric_type', 'unknown')
            if mtype not in metric_types:
                metric_types[mtype] = []
            metric_types[mtype].append(metric.get('metric_value'))
        
        print(f"\n  === Metric Types ===")
        for mtype, values in metric_types.items():
            print(f"  {mtype}: {len(values)} entries")
            if values and isinstance(values[0], (int, float)):
                print(f"    Values: min={min(values):.1f}, max={max(values):.1f}, avg={sum(values)/len(values):.1f}")
        
        # Verify we have processing metrics
        has_response_time = any(m.get('metric_type') == 'response_time' for m in received_metrics)
        has_processed = any(m.get('metric_type') == 'messages_processed' for m in received_metrics)
        
        results.record("E2E Metrics: Response time recorded", has_response_time,
                      "Response time metrics found" if has_response_time else "No response time metrics")
        results.record("E2E Metrics: Messages processed recorded", has_processed,
                      "Processed metrics found" if has_processed else "No processed metrics")
        
    except Exception as e:
        results.record("E2E Metrics: Complete verification", False, str(e))
        print(f"  Error: {e}")
    
    finally:
        await metrics_consumer.stop()


# =============================================================================
# Main Test Runner
# =============================================================================

async def main():
    """Run all E2E tests."""
    print("\n" + "=" * 70)
    print("  FlowSync Customer Success FTE - End-to-End Test")
    print("  Testing complete system: Webhook -> Kafka -> Agent -> Response")
    print("=" * 70)
    print(f"\n  Start time: {results.start_time.isoformat()}")
    print("=" * 70)
    
    # Wait for any previous connections to clean up
    await asyncio.sleep(2)
    
    # Run E2E tests
    await test_e2e_email()
    await asyncio.sleep(2)
    
    await test_e2e_whatsapp()
    await asyncio.sleep(2)
    
    await test_e2e_web_form_escalation()
    await asyncio.sleep(2)
    
    await test_e2e_metrics()
    
    # Print summary
    results.print_summary()
    
    # Return exit code
    return 0 if results.failed == 0 else 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
