"""
FlowSync Kafka Client

Async Kafka producer and consumer clients for message queue integration.
Decouples channel webhooks from agent processing.
"""

import asyncio
import json
import logging
import os
import sys
import uuid
from datetime import datetime
from typing import Optional, Callable, Dict, Any, List

from aiokafka import AIOKafkaProducer, AIOKafkaConsumer

# Add project root to path
sys.path.insert(0, os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))

# Kafka Configuration
KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")

# Kafka Topics
TOPIC_INCOMING = "customer-messages"
TOPIC_RESPONSES = "agent-responses"
TOPIC_METRICS = "agent-metrics"
TOPIC_ESCALATIONS = "agent-escalations"

# Configure logging
logger = logging.getLogger("flowsync-kafka")

# =============================================================================
# Kafka Producer Client
# =============================================================================

class KafkaProducerClient:
    """
    Async Kafka producer for sending messages to topics.
    
    Handles connection management and graceful error handling.
    """
    
    def __init__(self):
        """Initialize the producer client."""
        self.producer: Optional[AIOKafkaProducer] = None
        self._started = False
        self._bootstrap_servers = KAFKA_BOOTSTRAP_SERVERS
    
    async def start(self):
        """
        Initialize and start the Kafka producer.
        
        Creates producer with JSON serialization.
        """
        if self._started:
            logger.warning("Producer already started")
            return
        
        try:
            self.producer = AIOKafkaProducer(
                bootstrap_servers=self._bootstrap_servers,
                value_serializer=lambda v: json.dumps(v, default=str).encode('utf-8'),
                key_serializer=lambda k: k.encode('utf-8') if k else None,
                acks='all',  # Wait for all replicas to acknowledge
            )
            await self.producer.start()
            self._started = True
            logger.info(f"Kafka producer started on {self._bootstrap_servers}")
            
        except Exception as e:
            logger.error(f"Failed to start Kafka producer: {e}")
            self._started = False
            raise
    
    async def stop(self):
        """
        Stop the Kafka producer gracefully.
        
        Flushes pending messages before closing.
        """
        if not self._started or not self.producer:
            return
        
        try:
            await self.producer.flush()
            await self.producer.stop()
            self._started = False
            logger.info("Kafka producer stopped")
        except Exception as e:
            logger.error(f"Error stopping Kafka producer: {e}")
    
    async def send_message(self, topic: str, message: dict, key: str = None) -> bool:
        """
        Send a message to a Kafka topic.
        
        Args:
            topic: Target Kafka topic
            message: Message dict to send
            key: Optional message key for partitioning
            
        Returns:
            True on success, False on failure (never raises exceptions)
        """
        if not self._started or not self.producer:
            logger.warning(f"Producer not started, cannot send to {topic}")
            return False
        
        try:
            # Add metadata
            enriched_message = {
                **message,
                "metadata": {
                    "timestamp": datetime.now().isoformat(),
                    "message_id": str(uuid.uuid4()),
                    "source": "flowsync-fte",
                }
            }
            
            # Send message
            await self.producer.send_and_wait(
                topic=topic,
                value=enriched_message,
                key=key,
            )
            
            logger.debug(f"Message sent to {topic} with key {key}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send message to {topic}: {e}")
            return False
    
    async def send_incoming_message(self, normalized_message: dict) -> bool:
        """
        Send an incoming customer message to TOPIC_INCOMING.
        
        Args:
            normalized_message: Normalized message dict from channel handler
            
        Returns:
            True on success
        """
        # Use customer email or phone as key for partitioning
        key = (
            normalized_message.get("customer_email") or 
            normalized_message.get("customer_phone") or
            "unknown"
        )
        
        return await self.send_message(
            topic=TOPIC_INCOMING,
            message={
                "type": "incoming_message",
                "channel": normalized_message.get("channel"),
                "customer_email": normalized_message.get("customer_email"),
                "customer_phone": normalized_message.get("customer_phone"),
                "customer_name": normalized_message.get("customer_name"),
                "subject": normalized_message.get("subject"),
                "message": normalized_message.get("message"),
                "timestamp": normalized_message.get("timestamp"),
            },
            key=key,
        )
    
    async def send_response(self, ticket_id: str, response: str, 
                            channel: str, customer_id: str = None) -> bool:
        """
        Send an agent response to TOPIC_RESPONSES.
        
        Args:
            ticket_id: Ticket identifier
            response: Response text
            channel: Channel used
            customer_id: Optional customer identifier
            
        Returns:
            True on success
        """
        return await self.send_message(
            topic=TOPIC_RESPONSES,
            message={
                "type": "response",
                "ticket_id": ticket_id,
                "response": response,
                "channel": channel,
                "customer_id": customer_id,
            },
            key=ticket_id,
        )
    
    async def send_metric(self, metric_type: str, value: float, 
                          metadata: dict = None) -> bool:
        """
        Send a metric to TOPIC_METRICS.
        
        Args:
            metric_type: Metric name (e.g., 'response_time', 'escalation')
            value: Metric value
            metadata: Optional additional metadata
            
        Returns:
            True on success
        """
        return await self.send_message(
            topic=TOPIC_METRICS,
            message={
                "type": "metric",
                "metric_type": metric_type,
                "metric_value": value,
                "metadata": metadata or {},
            },
        )
    
    async def send_escalation(self, ticket_id: str, reason: str, 
                               priority: str, customer_id: str = None) -> bool:
        """
        Send an escalation notification to TOPIC_ESCALATIONS.
        
        Args:
            ticket_id: Ticket identifier
            reason: Escalation reason
            priority: Priority level (critical, high, medium, low)
            customer_id: Optional customer identifier
            
        Returns:
            True on success
        """
        return await self.send_message(
            topic=TOPIC_ESCALATIONS,
            message={
                "type": "escalation",
                "ticket_id": ticket_id,
                "reason": reason,
                "priority": priority,
                "customer_id": customer_id,
                "requires_human": True,
            },
            key=priority,
        )


# =============================================================================
# Kafka Consumer Client
# =============================================================================

class KafkaConsumerClient:
    """
    Async Kafka consumer for receiving messages from topics.
    
    Handles connection management and message deserialization.
    """
    
    def __init__(self, group_id: str = "customer-success-fte"):
        """
        Initialize the consumer client.
        
        Args:
            group_id: Consumer group ID for offset tracking
        """
        self.consumer: Optional[AIOKafkaConsumer] = None
        self.group_id = group_id
        self._running = False
        self._bootstrap_servers = KAFKA_BOOTSTRAP_SERVERS
    
    async def start(self, topics: List[str]):
        """
        Initialize and start the Kafka consumer.
        
        Args:
            topics: List of topics to subscribe to
        """
        if self._running:
            logger.warning("Consumer already running")
            return
        
        try:
            self.consumer = AIOKafkaConsumer(
                *topics,
                bootstrap_servers=self._bootstrap_servers,
                group_id=self.group_id,
                auto_offset_reset="earliest",
                enable_auto_commit=True,
                auto_commit_interval_ms=1000,
                value_deserializer=lambda v: json.loads(v.decode('utf-8')),
                key_deserializer=lambda k: k.decode('utf-8') if k else None,
                consumer_timeout_ms=1000,  # For graceful stop
            )
            await self.consumer.start()
            self._running = True
            logger.info(f"Kafka consumer started on {topics} (group: {self.group_id})")
            
        except Exception as e:
            logger.error(f"Failed to start Kafka consumer: {e}")
            self._running = False
            raise
    
    async def stop(self):
        """
        Stop the Kafka consumer gracefully.
        """
        if not self._running or not self.consumer:
            return
        
        try:
            await self.consumer.stop()
            self._running = False
            logger.info("Kafka consumer stopped")
        except Exception as e:
            logger.error(f"Error stopping Kafka consumer: {e}")
    
    async def consume(self, handler: Callable[[dict], None], 
                      max_messages: int = None):
        """
        Consume messages and call handler for each.
        
        Args:
            handler: Async function to call for each message
            max_messages: Optional limit on messages to consume (for testing)
        """
        if not self._running or not self.consumer:
            logger.warning("Consumer not running")
            return
        
        message_count = 0
        
        try:
            async for msg in self.consumer:
                try:
                    # Deserialize message
                    message = msg.value
                    key = msg.key
                    topic = msg.topic
                    
                    logger.debug(f"Received message from {topic}, key: {key}")
                    
                    # Call handler
                    if asyncio.iscoroutinefunction(handler):
                        await handler(message)
                    else:
                        handler(message)
                    
                    message_count += 1
                    
                    # Check if we've reached max
                    if max_messages and message_count >= max_messages:
                        logger.info(f"Reached max messages ({max_messages})")
                        break
                        
                except Exception as e:
                    logger.error(f"Error processing message: {e}")
                    continue
                    
        except asyncio.CancelledError:
            logger.info("Consumer cancelled")
        except Exception as e:
            logger.error(f"Consumer error: {e}")
        
        logger.info(f"Consumer processed {message_count} messages")


# =============================================================================
# Convenience Functions
# =============================================================================

async def create_producer() -> KafkaProducerClient:
    """Create and start a producer client."""
    producer = KafkaProducerClient()
    await producer.start()
    return producer


async def create_consumer(group_id: str, topics: List[str]) -> KafkaConsumerClient:
    """Create and start a consumer client."""
    consumer = KafkaConsumerClient(group_id=group_id)
    await consumer.start(topics)
    return consumer


# =============================================================================
# Direct Testing
# =============================================================================

if __name__ == "__main__":
    async def test_kafka():
        """Test Kafka client functionality."""
        print("=" * 60)
        print("  Testing Kafka Client")
        print("=" * 60)
        
        # Test producer
        print("\n[Test 1] Starting producer...")
        producer = KafkaProducerClient()
        
        try:
            await producer.start()
            print("Producer started successfully")
            
            # Test send message
            print("\n[Test 2] Sending test message...")
            success = await producer.send_message(
                topic=TOPIC_INCOMING,
                message={"test": "hello", "data": 123},
                key="test-key"
            )
            print(f"Message sent: {success}")
            
            # Test send metric
            print("\n[Test 3] Sending test metric...")
            success = await producer.send_metric(
                metric_type="test_metric",
                value=42.0,
                metadata={"source": "test"}
            )
            print(f"Metric sent: {success}")
            
        except Exception as e:
            print(f"Producer test failed (Kafka may not be running): {e}")
        
        finally:
            await producer.stop()
        
        # Test consumer
        print("\n[Test 4] Starting consumer...")
        consumer = KafkaConsumerClient(group_id="test-consumer")
        
        received_messages = []
        
        async def message_handler(msg):
            received_messages.append(msg)
            print(f"Received: {msg}")
        
        try:
            await consumer.start([TOPIC_INCOMING])
            print("Consumer started successfully")
            
            # Try to consume (will timeout if no messages)
            print("\n[Test 5] Consuming messages...")
            await consumer.consume(message_handler, max_messages=5)
            print(f"Received {len(received_messages)} messages")
            
        except Exception as e:
            print(f"Consumer test failed: {e}")
        
        finally:
            await consumer.stop()
        
        print("\n" + "=" * 60)
        print("  Kafka client test complete")
        print("=" * 60)
    
    asyncio.run(test_kafka())
