"""
FlowSync Kafka Handler
Integrates Kafka with the customer success agent
"""

import os
from typing import Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()


class KafkaHandler:
    """Handler for Kafka integration with customer success flow"""

    def __init__(self):
        self.enabled = os.getenv("ENABLE_KAFKA", "false").lower() == "true"
        self._producer = None
        self._consumer = None

    @property
    def producer(self):
        """Lazy load producer"""
        if self._producer is None:
            from .producer import KafkaProducer
            self._producer = KafkaProducer()
        return self._producer

    @property
    def consumer(self):
        """Lazy load consumer"""
        if self._consumer is None:
            from .consumer import KafkaConsumer
            self._consumer = KafkaConsumer(
                topics=[
                    os.getenv("KAFKA_TOPIC_TICKETS", "tickets"),
                    os.getenv("KAFKA_TOPIC_RESPONSES", "responses")
                ],
                group_id="flowsync-handler"
            )
        return self._consumer

    def on_ticket_created(self, ticket_id: str, channel: str, customer_email: str,
                          subject: str, message: str) -> bool:
        """Handle ticket creation"""
        if not self.enabled:
            return False

        return self.producer.publish_ticket_event(
            ticket_id=ticket_id,
            event_type='ticket_created',
            data={
                'channel': channel,
                'customer_email': customer_email,
                'subject': subject,
                'message': message,
                'status': 'open'
            }
        )

    def on_ticket_updated(self, ticket_id: str, status: str, updated_fields: Dict[str, Any]) -> bool:
        """Handle ticket update"""
        if not self.enabled:
            return False

        return self.producer.publish_ticket_event(
            ticket_id=ticket_id,
            event_type='ticket_updated',
            data={
                'status': status,
                'updated_fields': updated_fields
            }
        )

    def on_response_created(self, ticket_id: str, response: str, response_type: str) -> bool:
        """Handle response creation"""
        if not self.enabled:
            return False

        return self.producer.publish_response_event(
            ticket_id=ticket_id,
            response=response,
            response_type=response_type
        )

    def on_ticket_escalated(self, ticket_id: str, reason: str, escalated_to: str) -> bool:
        """Handle ticket escalation"""
        if not self.enabled:
            return False

        return self.producer.publish_escalation_event(
            ticket_id=ticket_id,
            reason=reason,
            escalated_to=escalated_to
        )

    def on_analytics_event(self, event_type: str, metrics: Dict[str, Any]) -> bool:
        """Publish analytics event"""
        if not self.enabled:
            return False

        return self.producer.publish_analytics_event(
            event_type=event_type,
            metrics=metrics
        )

    def start_consuming(self):
        """Start consuming Kafka messages"""
        if self.enabled:
            self.consumer.start()

    def stop_consuming(self):
        """Stop consuming Kafka messages"""
        if self.enabled and self._consumer:
            self._consumer.stop()

    def close(self):
        """Close Kafka connections"""
        if self._producer:
            self.producer.close()
        if self._consumer:
            self.stop_consuming()


# Global handler instance
kafka_handler = KafkaHandler()
