"""
FlowSync Message Processor Worker

Kafka consumer worker that processes incoming messages through the AI agent.
Flow: Kafka Topic → Worker → Agent → Response Topic
"""

import asyncio
import logging
import os
import sys
from datetime import datetime
from typing import Optional

# Add project root to path
sys.path.insert(0, os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))

from production.kafka_client import (
    KafkaProducerClient,
    KafkaConsumerClient,
    TOPIC_INCOMING,
    TOPIC_RESPONSES,
    TOPIC_METRICS,
    TOPIC_ESCALATIONS,
)
from production.agent.customer_success_agent import ProductionCustomerSuccessAgent

# Configure logging
logger = logging.getLogger("flowsync-worker")

# =============================================================================
# Message Processor Worker
# =============================================================================

class MessageProcessorWorker:
    """
    Kafka consumer worker for processing customer messages.
    
    Consumes from TOPIC_INCOMING, processes through agent,
    and publishes responses to appropriate topics.
    """
    
    def __init__(self):
        """Initialize the message processor worker."""
        self.consumer = KafkaConsumerClient(group_id="message-processors")
        self.producer = KafkaProducerClient()
        self.agent = ProductionCustomerSuccessAgent()
        
        # Metrics
        self.processed_count = 0
        self.error_count = 0
        self.escalation_count = 0
        self._running = False
        self._start_time: Optional[datetime] = None
    
    async def start(self):
        """
        Start the worker.
        
        Initializes producer and consumer, subscribes to TOPIC_INCOMING.
        """
        if self._running:
            logger.warning("Worker already running")
            return
        
        self._start_time = datetime.now()
        self._running = True
        
        try:
            # Start producer
            await self.producer.start()
            logger.info("Producer started")
            
            # Start consumer
            await self.consumer.start([TOPIC_INCOMING])
            logger.info(f"Consumer started, subscribed to {TOPIC_INCOMING}")
            
            logger.info("=" * 50)
            logger.info("Message Processor Worker Started")
            logger.info("=" * 50)
            
        except Exception as e:
            logger.error(f"Failed to start worker: {e}")
            self._running = False
            raise
    
    async def stop(self):
        """
        Stop the worker gracefully.
        """
        if not self._running:
            return
        
        logger.info("Stopping message processor worker...")
        self._running = False
        
        try:
            await self.consumer.stop()
            await self.producer.stop()
            
            # Log final metrics
            uptime = (datetime.now() - self._start_time).total_seconds() if self._start_time else 0
            logger.info("=" * 50)
            logger.info("Worker Stopped - Final Metrics")
            logger.info(f"  Uptime: {uptime:.0f}s")
            logger.info(f"  Processed: {self.processed_count}")
            logger.info(f"  Errors: {self.error_count}")
            logger.info(f"  Escalations: {self.escalation_count}")
            logger.info("=" * 50)
            
        except Exception as e:
            logger.error(f"Error stopping worker: {e}")
    
    async def process_message(self, message: dict):
        """
        Process a single message through the agent.
        
        Args:
            message: Deserialized message dict from Kafka
        """
        start_time = datetime.now()
        
        try:
            logger.info(f"Processing message from {message.get('customer_email', 'unknown')}")
            
            # Extract message fields
            channel = message.get("channel", "web_form")
            customer_email = message.get("customer_email", "")
            customer_phone = message.get("customer_phone", "")
            customer_name = message.get("customer_name", "Valued Customer")
            subject = message.get("subject", "")
            message_content = message.get("message", "")
            
            # Build normalized message for agent
            normalized_message = {
                "channel": channel,
                "customer_email": customer_email,
                "customer_phone": customer_phone,
                "customer_name": customer_name,
                "subject": subject,
                "message": message_content,
            }
            
            # Process through agent
            result = await self.agent.process_message(normalized_message)
            
            # Calculate processing time
            processing_time_ms = (datetime.now() - start_time).total_seconds() * 1000
            
            # Send response to TOPIC_RESPONSES
            await self.producer.send_response(
                ticket_id=result.get("ticket_id", ""),
                response=result.get("response", ""),
                channel=channel,
                customer_id=customer_email or customer_phone,
            )
            logger.info(f"Response sent for ticket {result.get('ticket_id')}")
            
            # If escalated, send to TOPIC_ESCALATIONS
            if result.get("escalated"):
                await self.producer.send_escalation(
                    ticket_id=result.get("ticket_id", ""),
                    reason=result.get("escalation_reason", ""),
                    priority="high",  # Could be derived from reason
                    customer_id=customer_email or customer_phone,
                )
                self.escalation_count += 1
                logger.info(f"Escalation sent for ticket {result.get('ticket_id')}")
            
            # Send metrics to TOPIC_METRICS
            await self.producer.send_metric(
                metric_type="response_time",
                value=processing_time_ms,
                metadata={
                    "ticket_id": result.get("ticket_id"),
                    "channel": channel,
                    "escalated": result.get("escalated", False),
                }
            )
            
            await self.producer.send_metric(
                metric_type="messages_processed",
                value=1.0,
                metadata={
                    "channel": channel,
                    "sentiment": result.get("sentiment"),
                }
            )
            
            # Update counters
            self.processed_count += 1
            
            logger.info(
                f"Message processed: ticket={result.get('ticket_id')}, "
                f"time={processing_time_ms:.0f}ms, "
                f"escalated={result.get('escalated')}"
            )
            
        except Exception as e:
            self.error_count += 1
            logger.error(f"Error processing message: {e}")
            
            # Send error metric
            await self.producer.send_metric(
                metric_type="processing_error",
                value=1.0,
                metadata={
                    "error": str(e),
                    "customer": message.get("customer_email", "unknown"),
                }
            )
    
    async def run(self, max_messages: int = None):
        """
        Run the worker and process messages.
        
        Args:
            max_messages: Optional limit for testing (stop after N messages)
        """
        if not self._running:
            await self.start()
        
        logger.info(f"Worker running, max_messages={max_messages}")
        
        await self.consumer.consume(
            handler=self.process_message,
            max_messages=max_messages,
        )
        
        if max_messages:
            logger.info(f"Reached max_messages limit ({max_messages}), stopping")
            await self.stop()


# =============================================================================
# Multiple Worker Support
# =============================================================================

class WorkerPool:
    """
    Manage multiple worker instances for horizontal scaling.
    """
    
    def __init__(self, num_workers: int = 3):
        """
        Initialize worker pool.
        
        Args:
            num_workers: Number of worker instances
        """
        self.num_workers = num_workers
        self.workers: list[MessageProcessorWorker] = []
        self._tasks: list[asyncio.Task] = []
    
    async def start(self, max_messages: int = None):
        """Start all workers."""
        logger.info(f"Starting worker pool with {self.num_workers} workers")
        
        for i in range(self.num_workers):
            worker = MessageProcessorWorker()
            self.workers.append(worker)
            
            # Start worker in background task
            task = asyncio.create_task(worker.run(max_messages=max_messages))
            self._tasks.append(task)
            
            logger.info(f"Worker {i+1}/{self.num_workers} started")
    
    async def stop(self):
        """Stop all workers gracefully."""
        logger.info("Stopping worker pool...")
        
        for worker in self.workers:
            await worker.stop()
        
        # Wait for all tasks to complete
        if self._tasks:
            await asyncio.gather(*self._tasks, return_exceptions=True)
        
        logger.info("Worker pool stopped")


# =============================================================================
# CLI Entry Point
# =============================================================================

async def main():
    """Run a single message processor worker."""
    import argparse
    
    parser = argparse.ArgumentParser(description="FlowSync Message Processor Worker")
    parser.add_argument(
        "--max-messages",
        type=int,
        default=None,
        help="Stop after processing N messages (for testing)"
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging level"
    )
    
    args = parser.parse_args()
    
    # Configure logging
    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Create and run worker
    worker = MessageProcessorWorker()
    
    try:
        await worker.run(max_messages=args.max_messages)
    except KeyboardInterrupt:
        logger.info("Received shutdown signal")
        await worker.stop()
    except Exception as e:
        logger.error(f"Worker error: {e}")
        await worker.stop()
        raise


if __name__ == "__main__":
    asyncio.run(main())
