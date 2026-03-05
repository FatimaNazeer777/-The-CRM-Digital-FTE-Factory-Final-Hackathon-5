"""Gmail watch renewal script for Kubernetes CronJob.

This script renews the Gmail push notification watch every 6 days
(before the 7-day expiration limit).

Usage:
    python renew_gmail_watch.py

Kubernetes CronJob (runs every 6 days at 2 AM):
    apiVersion: batch/v1
    kind: CronJob
    metadata:
      name: gmail-watch-renewal
    spec:
      schedule: "0 2 */6 * *"
      jobTemplate:
        spec:
          template:
            spec:
              containers:
              - name: watch-renewal
                image: your-registry/customer-success-fte:latest
                command: ["python", "src/channels/renew_gmail_watch.py"]
                envFrom:
                - secretRef:
                    name: gmail-credentials
              restartPolicy: OnFailure
"""

import logging
import sys
from pathlib import Path

from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(
    0, str(Path(__file__).parent.parent.parent)
)

from src.channels.gmail_handler import GmailHandler

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def renew_watch() -> bool:
    """Renew Gmail push notification watch.

    Returns:
        True if successful, False otherwise
    """
    try:
        logger.info("Initializing Gmail handler...")
        handler = GmailHandler()

        # Get the Pub/Sub topic from environment
        topic_name = handler.pubsub_topic

        if not topic_name:
            logger.error(
                "GMAIL_PUBSUB_TOPIC not set in environment variables"
            )
            return False

        logger.info(f"Setting up watch for topic: {topic_name}")

        # Set up the watch (this renews it)
        result = handler.setup_push_notifications(topic_name)

        logger.info(f"Watch renewed successfully!")
        logger.info(f"  History ID: {result.get('history_id')}")
        logger.info(f"  Expiration: {result.get('expiration')}")

        # Convert expiration to readable format
        if result.get("expiration"):
            from datetime import datetime

            expiration_ms = int(result["expiration"])
            expiration_dt = datetime.fromtimestamp(expiration_ms / 1000)
            logger.info(f"  Expires at: {expiration_dt}")

        return True

    except Exception as e:
        logger.error(f"Failed to renew watch: {e}")
        logger.exception("Stack trace:")
        return False


def main():
    """Main entry point."""
    print("=" * 50)
    print("Gmail Watch Renewal")
    print("=" * 50)
    print()

    success = renew_watch()

    print()
    if success:
        print("✅ Watch renewed successfully!")
        print("Next renewal recommended in 6 days")
        return 0
    else:
        print("❌ Watch renewal failed!")
        print("Check logs for details")
        return 1


if __name__ == "__main__":
    sys.exit(main())
