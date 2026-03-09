"""
FlowSync Kafka Producer
Publishes events to Kafka topics
"""

import json
import os
from typing import Dict, Any, Optional
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()


class KafkaProducer:
    """Kafka message producer"""

    def __init__(self):
        self.enabled = os.getenv("ENABLE_KAFKA", "false").lower() == "true"
        self.broker = os.getenv("KAFKA_BROKER", "localhost:9092")
        self.topic_tickets = os.getenv("KAFKA_TOPIC_TICKETS", "tickets")
        self.topic_responses = os.getenv("KAFKA_TOPIC_RESPONSES", "responses")
        self.topic_analytics = os.getenv("KAFKA_TOPIC_ANALYTICS", "analytics")
        self.topic_escalations = os.getenv("KAFKA_TOPIC_ESCALATIONS", "escalations")
        self.producer = None

        if self.enabled:
            self._init_producer()

    def _init_producer(self):
        """Initialize Kafka producer"""
        try:
            from kafka import KafkaProducer
            self.producer = KafkaProducer(
                bootstrap_servers=[self.broker],
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                key_serializer=lambda k: k.encode('utf-8') if k else None,
                acks='all',
                retries=3,
                retry_backoff_ms=100
            )
            print(f"[OK] Kafka producer connected to {self.broker}")
        except Exception as e:
            print(f"[WARN] Kafka producer initialization failed: {e}. Running in disabled mode.")
            self.enabled = False

    def publish(self, topic: str, message: Dict[str, Any], key: Optional[str] = None) -> bool:
        """Publish message to Kafka topic"""
        if not self.enabled or not self.producer:
            print(f"[INFO] Kafka disabled. Would publish to {topic}: {message.get('event_type', 'unknown')}")
            return False

        try:
            future = self.producer.send(topic, value=message, key=key)
            record_metadata = future.get(timeout=10)
            print(f"[OK] Published to {topic} partition {record_metadata.partition} offset {record_metadata.offset}")
            return True
        except Exception as e:
            print(f"[ERROR] Kafka publish error: {e}")
            return False

    def publish_ticket_event(self, ticket_id: str, event_type: str, data: Dict[str, Any]) -> bool:
        """Publish ticket-related event"""
        message = {
            'event_type': event_type,
            'ticket_id': ticket_id,
            'timestamp': datetime.now().isoformat(),
            'data': data
        }
        return self.publish(self.topic_tickets, message, key=ticket_id)

    def publish_response_event(self, ticket_id: str, response: str, response_type: str) -> bool:
        """Publish response event"""
        message = {
            'event_type': 'response_created',
            'ticket_id': ticket_id,
            'timestamp': datetime.now().isoformat(),
            'data': {
                'response': response,
                'response_type': response_type
            }
        }
        return self.publish(self.topic_responses, message, key=ticket_id)

    def publish_analytics_event(self, event_type: str, metrics: Dict[str, Any]) -> bool:
        """Publish analytics event"""
        message = {
            'event_type': event_type,
            'timestamp': datetime.now().isoformat(),
            'data': metrics
        }
        return self.publish(self.topic_analytics, message)

    def publish_escalation_event(self, ticket_id: str, reason: str, escalated_to: str) -> bool:
        """Publish escalation event"""
        message = {
            'event_type': 'ticket_escalated',
            'ticket_id': ticket_id,
            'timestamp': datetime.now().isoformat(),
            'data': {
                'reason': reason,
                'escalated_to': escalated_to
            }
        }
        return self.publish(self.topic_escalations, message, key=ticket_id)

    def flush(self):
        """Flush pending messages"""
        if self.producer:
            self.producer.flush()

    def close(self):
        """Close Kafka producer"""
        if self.producer:
            self.producer.close()
            print("[OK] Kafka producer closed")


# Global producer instance
kafka_producer = KafkaProducer()


# Convenience functions
def publish_ticket_event(ticket_id: str, event_type: str, data: Dict[str, Any]) -> bool:
    """Publish ticket event"""
    return kafka_producer.publish_ticket_event(ticket_id, event_type, data)


def publish_response_event(ticket_id: str, response: str, response_type: str) -> bool:
    """Publish response event"""
    return kafka_producer.publish_response_event(ticket_id, response, response_type)


def publish_analytics_event(event_type: str, metrics: Dict[str, Any]) -> bool:
    """Publish analytics event"""
    return kafka_producer.publish_analytics_event(event_type, metrics)
