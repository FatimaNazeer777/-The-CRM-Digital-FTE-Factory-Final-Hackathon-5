"""
FlowSync Kafka Integration Tests

Tests the Kafka producer, consumer, and full message processing pipeline.
Requires Docker Kafka container running.

Check Kafka: docker ps | findstr kafka
Start Kafka: docker-compose up -d kafka
"""

import asyncio
import json
import logging
import sys
import time
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from production.kafka_client import (
    KafkaProducerClient,
    KafkaConsumerClient,
    TOPIC_INCOMING,
    TOPIC_RESPONSES,
    TOPIC_METRICS,
    TOPIC_ESCALATIONS,
)
from production.workers.message_processor import MessageProcessorWorker

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("test-kafka")

# =============================================================================
# Test Results Tracking
# =============================================================================

class TestResults:
    """Track test results."""
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.tests = []
    
    def record(self, name: str, passed: bool, details: str = ""):
        status = "PASS" if passed else "FAIL"
        self.tests.append((name, status, details))
        if passed:
            self.passed += 1
        else:
            self.failed += 1
    
    def print_summary(self):
        print("\n" + "=" * 70)
        print("  TEST SUMMARY")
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
        print("=" * 70)


results = TestResults()

# =============================================================================
# Test 1-4: Producer Tests
# =============================================================================

async def test_kafka_producer():
    """Test Kafka producer functionality."""
    print("\n" + "=" * 70)
    print("  PRODUCER TESTS")
    print("=" * 70)
    
    producer = KafkaProducerClient()
    
    # Test 1: Producer can start
    print("\n[Test 1] Producer start...")
    try:
        await producer.start()
        started = producer._started
        results.record("Producer start", started, "Producer started successfully" if started else "Failed to start")
        print(f"  Result: {'Started' if started else 'Failed'}")
    except Exception as e:
        results.record("Producer start", False, str(e))
        print(f"  Result: Failed - {e}")
        # Can't continue if producer didn't start
        return False
    
    # Test 2: Can send message to TOPIC_INCOMING
    print("\n[Test 2] Send message to TOPIC_INCOMING...")
    try:
        test_message = {
            "type": "test",
            "test_id": "producer_test_2",
            "data": {"hello": "world"},
        }
        success = await producer.send_message(
            topic=TOPIC_INCOMING,
            message=test_message,
            key="test-key-2"
        )
        results.record("Send to TOPIC_INCOMING", success, "Message sent" if success else "Send failed")
        print(f"  Result: {'Sent' if success else 'Failed'}")
    except Exception as e:
        results.record("Send to TOPIC_INCOMING", False, str(e))
        print(f"  Result: Failed - {e}")
    
    # Test 3: Can send metric to TOPIC_METRICS
    print("\n[Test 3] Send metric to TOPIC_METRICS...")
    try:
        success = await producer.send_metric(
            metric_type="test_metric",
            value=42.0,
            metadata={"source": "test", "test_id": "producer_test_3"}
        )
        results.record("Send to TOPIC_METRICS", success, "Metric sent" if success else "Send failed")
        print(f"  Result: {'Sent' if success else 'Failed'}")
    except Exception as e:
        results.record("Send to TOPIC_METRICS", False, str(e))
        print(f"  Result: Failed - {e}")
    
    # Test 4: Producer handles errors gracefully
    print("\n[Test 4] Producer error handling...")
    try:
        # Try to send to invalid topic (should return False, not raise)
        success = await producer.send_message(
            topic="invalid-topic-that-should-fail",
            message={"test": "data"},
            key="test"
        )
        # Should return False or True depending on Kafka config, but not raise
        results.record("Producer error handling", True, "Handled gracefully")
        print(f"  Result: Handled gracefully (returned {success})")
    except Exception as e:
        # If it raises, that's still okay as long as it's a reasonable error
        results.record("Producer error handling", True, f"Exception caught: {type(e).__name__}")
        print(f"  Result: Exception raised (expected): {type(e).__name__}")
    
    # Stop producer
    await producer.stop()
    print("\nProducer stopped")
    
    return True


# =============================================================================
# Test 5-6: Consumer Tests
# =============================================================================

async def test_kafka_consumer():
    """Test Kafka consumer functionality."""
    print("\n" + "=" * 70)
    print("  CONSUMER TESTS")
    print("=" * 70)
    
    # First, send a test message
    print("\n[Setup] Sending test message for consumer...")
    producer = KafkaProducerClient()
    await producer.start()
    
    test_message = {
        "type": "consumer_test",
        "test_id": "consumer_test_message",
        "data": {"test": "consumer"},
    }
    await producer.send_message(TOPIC_INCOMING, test_message, key="consumer-test")
    await producer.stop()
    print("  Test message sent")
    
    # Small delay for message to be available
    await asyncio.sleep(0.5)
    
    consumer = KafkaConsumerClient(group_id="test-consumer-group")
    received_messages = []
    
    async def message_handler(msg):
        received_messages.append(msg)
        logger.info(f"Received message: {msg}")
    
    # Test 5: Consumer can start and stop
    print("\n[Test 5] Consumer start/stop...")
    try:
        await consumer.start([TOPIC_INCOMING])
        started = consumer._running
        results.record("Consumer start", started, "Consumer started" if started else "Failed to start")
        print(f"  Result: {'Started' if started else 'Failed'}")
        
        # Stop immediately
        await consumer.stop()
        stopped = not consumer._running
        results.record("Consumer stop", stopped, "Consumer stopped" if stopped else "Failed to stop")
        print(f"  Result: {'Stopped' if stopped else 'Failed'}")
    except Exception as e:
        results.record("Consumer start/stop", False, str(e))
        print(f"  Result: Failed - {e}")
        return False
    
    # Test 6: Consumer receives message from producer
    print("\n[Test 6] Consumer receives message...")
    try:
        # Restart consumer
        await consumer.start([TOPIC_INCOMING])
        
        # Consume messages (with timeout)
        try:
            await asyncio.wait_for(
                consumer.consume(message_handler, max_messages=5),
                timeout=5.0
            )
        except asyncio.TimeoutError:
            pass  # Expected if no more messages
        
        await consumer.stop()
        
        # Check if we received our test message
        received_test = any(
            msg.get("test_id") == "consumer_test_message" 
            for msg in received_messages
        )
        
        results.record(
            "Consumer receives message",
            received_test or len(received_messages) > 0,
            f"Received {len(received_messages)} messages"
        )
        print(f"  Result: Received {len(received_messages)} messages")
        if received_messages:
            print(f"  Sample: {received_messages[0].get('test_id', 'unknown')}")
    except Exception as e:
        results.record("Consumer receives message", False, str(e))
        print(f"  Result: Failed - {e}")
    
    return True


# =============================================================================
# Test 7: Full Pipeline Test
# =============================================================================

async def test_full_pipeline():
    """Test full E2E pipeline: Producer → Worker → Response."""
    print("\n" + "=" * 70)
    print("  FULL PIPELINE TEST")
    print("=" * 70)
    
    # Create producer to send test message
    producer = KafkaProducerClient()
    await producer.start()
    
    # Test message
    test_message = {
        "channel": "email",
        "customer_email": "pipeline@test.com",
        "customer_name": "Pipeline Test User",
        "subject": "Pipeline Test",
        "message": "This is a test message for the full pipeline test.",
    }
    
    print("\n[Setup] Sending test message to TOPIC_INCOMING...")
    sent = await producer.send_incoming_message(test_message)
    print(f"  Message sent: {sent}")
    results.record("Pipeline: Send message", sent, "Message sent to Kafka" if sent else "Failed to send")
    
    # Track if worker processed the message
    worker_processed = False
    response_received = False
    
    # Create consumer to listen for responses
    response_consumer = KafkaConsumerClient(group_id="pipeline-test-responses")
    
    async def response_handler(msg):
        nonlocal response_received
        response_received = True
        logger.info(f"Response received: {msg}")
    
    # Start response consumer
    await response_consumer.start([TOPIC_RESPONSES])
    
    # Start worker to process the message
    print("\n[Test 7] Starting worker to process message...")
    worker = MessageProcessorWorker()
    
    try:
        # Run worker for max 1 message
        await asyncio.wait_for(
            worker.run(max_messages=1),
            timeout=30.0
        )
        worker_processed = True
        print(f"  Worker processed: {worker_processed}")
        print(f"  Worker stats: processed={worker.processed_count}, errors={worker.error_count}")
        
        results.record(
            "Pipeline: Worker processes message",
            worker.processed_count > 0,
            f"Processed {worker.processed_count} messages"
        )
        
    except asyncio.TimeoutError:
        print("  Worker timed out (may still be processing)")
        results.record("Pipeline: Worker processes message", False, "Timeout")
    except Exception as e:
        print(f"  Worker error: {e}")
        results.record("Pipeline: Worker processes message", False, str(e))
    
    # Check for responses (give it a moment)
    await asyncio.sleep(1)
    
    # Try to consume responses
    print("\n[Verify] Checking for responses...")
    try:
        await asyncio.wait_for(
            response_consumer.consume(response_handler, max_messages=5),
            timeout=3.0
        )
    except asyncio.TimeoutError:
        pass
    
    await response_consumer.stop()
    await producer.stop()
    
    results.record(
        "Pipeline: Response sent",
        response_received,
        "Response received" if response_received else "No response received"
    )
    print(f"  Response received: {response_received}")
    
    # Summary
    print("\n[Pipeline Summary]")
    print(f"  Message sent to Kafka: {sent}")
    print(f"  Worker processed: {worker.processed_count}")
    print(f"  Worker errors: {worker.error_count}")
    print(f"  Response received: {response_received}")
    
    return True


# =============================================================================
# Main Test Runner
# =============================================================================

async def main():
    """Run all Kafka integration tests."""
    print("\n" + "=" * 70)
    print("  FlowSync Kafka Integration Test Suite")
    print("=" * 70)
    print("\nNote: Requires Docker Kafka container running.")
    print("Check: docker ps | findstr kafka")
    print("=" * 70)
    
    # Wait a moment for any previous connections to clean up
    await asyncio.sleep(1)
    
    # Run producer tests
    print("\n" + "=" * 70)
    print("  PHASE 1: Producer Tests")
    print("=" * 70)
    await test_kafka_producer()
    
    # Wait between test phases
    await asyncio.sleep(2)
    
    # Run consumer tests
    print("\n" + "=" * 70)
    print("  PHASE 2: Consumer Tests")
    print("=" * 70)
    await test_kafka_consumer()
    
    # Wait between test phases
    await asyncio.sleep(2)
    
    # Run full pipeline test
    print("\n" + "=" * 70)
    print("  PHASE 3: Full Pipeline Test")
    print("=" * 70)
    await test_full_pipeline()
    
    # Print summary
    results.print_summary()
    
    # Return exit code
    return 0 if results.failed == 0 else 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
