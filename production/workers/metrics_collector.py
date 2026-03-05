"""
FlowSync Metrics Collector Worker

Consumes metrics from Kafka and aggregates them for monitoring.
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List

from production.kafka_client import KafkaConsumerClient, TOPIC_METRICS

logger = logging.getLogger("flowsync-metrics")


class MetricsCollectorWorker:
    """
    Worker that consumes and aggregates metrics from Kafka.
    """
    
    def __init__(self):
        self.consumer = KafkaConsumerClient(group_id="metrics-collector")
        self._running = False
        self.metrics_buffer: List[dict] = []
        self.aggregated: Dict[str, List[float]] = {}
    
    async def start(self):
        """Start the metrics collector."""
        await self.consumer.start([TOPIC_METRICS])
        self._running = True
        logger.info("Metrics collector started")
    
    async def stop(self):
        """Stop the metrics collector."""
        self._running = False
        await self.consumer.stop()
        logger.info("Metrics collector stopped")
    
    async def process_metric(self, metric: dict):
        """Process a single metric."""
        metric_type = metric.get('metric_type', 'unknown')
        value = metric.get('metric_value', 0)
        
        # Store in buffer
        self.metrics_buffer.append({
            **metric,
            'processed_at': datetime.now().isoformat(),
        })
        
        # Aggregate by type
        if metric_type not in self.aggregated:
            self.aggregated[metric_type] = []
        self.aggregated[metric_type].append(value)
        
        # Keep only last 1000 values per type
        if len(self.aggregated[metric_type]) > 1000:
            self.aggregated[metric_type] = self.aggregated[metric_type][-1000:]
        
        logger.debug(f"Processed metric: {metric_type} = {value}")
    
    async def run(self, max_metrics: int = None):
        """Run the metrics collector."""
        await self.start()
        
        logger.info("Metrics collector running...")
        
        await self.consumer.consume(
            handler=self.process_metric,
            max_messages=max_metrics,
        )
        
        # Print summary
        if self.aggregated:
            logger.info("=" * 50)
            logger.info("Metrics Summary")
            logger.info("=" * 50)
            for metric_type, values in self.aggregated.items():
                if values:
                    avg = sum(values) / len(values)
                    logger.info(f"  {metric_type}: count={len(values)}, avg={avg:.2f}")
            logger.info("=" * 50)
        
        await self.stop()


async def main():
    """Run the metrics collector."""
    import argparse
    
    parser = argparse.ArgumentParser(description="FlowSync Metrics Collector")
    parser.add_argument(
        "--max-metrics",
        type=int,
        default=None,
        help="Stop after collecting N metrics (for testing)"
    )
    
    args = parser.parse_args()
    
    worker = MetricsCollectorWorker()
    
    try:
        await worker.run(max_metrics=args.max_metrics)
    except KeyboardInterrupt:
        logger.info("Received shutdown signal")
        await worker.stop()


if __name__ == "__main__":
    asyncio.run(main())
