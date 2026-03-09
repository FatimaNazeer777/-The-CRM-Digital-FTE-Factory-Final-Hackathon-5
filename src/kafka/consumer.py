"""
FlowSync Kafka Consumer
Consumes events from Kafka topics
"""

import json
import os
import threading
import time
from typing import Dict, Any, Callable, Optional, List
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()


class KafkaConsumer:
    """Kafka message consumer"""

    def __init__(self, topics: List[str], group_id: str = "flowsync-fte"):
        self.enabled = os.getenv("ENABLE_KAFKA", "false").lower() == "true"
        self.broker = os.getenv("KAFKA_BROKER", "localhost:9092")
        self.topics = topics
        self.group_id = group_id
        self.consumer = None
        self.running = False
        self.handlers: Dict[str, Callable] = {}
        self._consumer_thread = None

        if self.enabled:
            self._init_consumer()

    def _init_consumer(self):
        """Initialize Kafka consumer"""
        try:
            from kafka import KafkaConsumer
            self.consumer = KafkaConsumer(
                *self.topics,
                bootstrap_servers=[self.broker],
                group_id=self.group_id,
                value_deserializer=lambda m: json.loads(m.decode('utf-8')),
                auto_offset_reset='earliest',
                enable_auto_commit=True,
                consumer_timeout_ms=1000
            )
            print(f"[OK] Kafka consumer connected to {self.broker}, topics: {self.topics}")
        except Exception as e:
            print(f"[WARN] Kafka consumer initialization failed: {e}. Running in disabled mode.")
            self.enabled = False

    def register_handler(self, event_type: str, handler: Callable[[Dict[str, Any]], None]):
        """Register handler for specific event type"""
        self.handlers[event_type] = handler
        print(f"[INFO] Registered handler for event type: {event_type}")

    def start(self):
        """Start consuming messages"""
        if not self.enabled or not self.consumer:
            print("[INFO] Kafka consumer disabled")
            return

        self.running = True
        self._consumer_thread = threading.Thread(target=self._consume_loop, daemon=True)
        self._consumer_thread.start()
        print("[OK] Kafka consumer started")

    def stop(self):
        """Stop consuming messages"""
        self.running = False
        if self._consumer_thread:
            self._consumer_thread.join(timeout=5)
        print("[OK] Kafka consumer stopped")

    def _consume_loop(self):
        """Main consume loop"""
        while self.running:
            try:
                messages = self.consumer.poll(timeout_ms=1000)
                for topic_partition, records in messages.items():
                    for record in records:
                        self._process_message(record.value)
            except Exception as e:
                print(f"[ERROR] Kafka consume error: {e}")
                time.sleep(1)

    def _process_message(self, message: Dict[str, Any]):
        """Process incoming message"""
        event_type = message.get('event_type', 'unknown')
        handler = self.handlers.get(event_type)

        if handler:
            try:
                handler(message)
            except Exception as e:
                print(f"[ERROR] Handler error for {event_type}: {e}")
        else:
            print(f"[INFO] No handler for event type: {event_type}")

    def consume_one(self, timeout: float = 5.0) -> Optional[Dict[str, Any]]:
        """Consume a single message (for testing)"""
        if not self.enabled or not self.consumer:
            return None

        try:
            messages = self.consumer.poll(timeout_ms=int(timeout * 1000))
            for topic_partition, records in messages.items():
                for record in records:
                    return record.value
        except Exception as e:
            print(f"[ERROR] Kafka consume error: {e}")

        return None


class TicketEventConsumer:
    """Specialized consumer for ticket events"""

    def __init__(self, db_session=None):
        self.db = db_session
        self.consumer = KafkaConsumer(
            topics=[
                os.getenv("KAFKA_TOPIC_TICKETS", "tickets"),
                os.getenv("KAFKA_TOPIC_RESPONSES", "responses")
            ],
            group_id="ticket-processor"
        )
        self._setup_handlers()

    def _setup_handlers(self):
        """Setup event handlers"""
        self.consumer.register_handler('ticket_created', self._handle_ticket_created)
        self.consumer.register_handler('ticket_updated', self._handle_ticket_updated)
        self.consumer.register_handler('response_created', self._handle_response_created)
        self.consumer.register_handler('ticket_escalated', self._handle_ticket_escalated)

    def _handle_ticket_created(self, message: Dict[str, Any]):
        """Handle ticket created event"""
        data = message.get('data', {})
        print(f"[INFO] Ticket created: {message.get('ticket_id')} - {data.get('subject', 'N/A')}")
        # Add business logic here (e.g., send notifications, update analytics)

    def _handle_ticket_updated(self, message: Dict[str, Any]):
        """Handle ticket updated event"""
        data = message.get('data', {})
        print(f"[INFO] Ticket updated: {message.get('ticket_id')} - Status: {data.get('status', 'N/A')}")

    def _handle_response_created(self, message: Dict[str, Any]):
        """Handle response created event"""
        data = message.get('data', {})
        print(f"[INFO] Response created for ticket: {message.get('ticket_id')}")

    def _handle_ticket_escalated(self, message: Dict[str, Any]):
        """Handle ticket escalated event"""
        data = message.get('data', {})
        print(f"[WARN] Ticket escalated: {message.get('ticket_id')} - Reason: {data.get('reason', 'N/A')}")
        # Add escalation logic here (e.g., notify support team)

    def start(self):
        """Start consuming ticket events"""
        self.consumer.start()

    def stop(self):
        """Stop consuming ticket events"""
        self.consumer.stop()


# Factory function
def create_ticket_consumer(db_session=None) -> TicketEventConsumer:
    """Create a ticket event consumer"""
    return TicketEventConsumer(db_session)
