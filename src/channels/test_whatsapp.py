"""Test script to send a WhatsApp message via Twilio."""

import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from dotenv import load_dotenv
from src.channels.whatsapp_handler import WhatsAppHandler

load_dotenv()


def main():
    """Send a test WhatsApp message."""
    print("Testing Twilio WhatsApp Integration...")
    print("-" * 40)

    # Check credentials
    account_sid = os.getenv("TWILIO_ACCOUNT_SID", "")
    auth_token = os.getenv("TWILIO_AUTH_TOKEN", "")
    whatsapp_number = os.getenv("TWILIO_WHATSAPP_NUMBER", "")

    if not account_sid:
        print("ERROR: TWILIO_ACCOUNT_SID not set in .env")
        return

    if not auth_token:
        print("ERROR: TWILIO_AUTH_TOKEN not set in .env")
        return

    if not whatsapp_number:
        print("ERROR: TWILIO_WHATSAPP_NUMBER not set in .env")
        return

    print(f"Twilio Number: {whatsapp_number}")

    # Get recipient number (default to the configured number for self-test)
    recipient = whatsapp_number.replace("whatsapp:", "")
    custom_number = input(f"Enter recipient number (or press Enter for {recipient}): ").strip()
    if custom_number:
        recipient = custom_number

    if not recipient.startswith("+"):
        recipient = f"+{recipient}"

    print(f"Sending to: {recipient}")
    print("-" * 40)

    try:
        handler = WhatsAppHandler()

        test_message = (
            "🎉 WhatsApp Integration Test Successful!\n\n"
            "Your Customer Success FTE is now connected to Twilio WhatsApp.\n\n"
            "This message was sent automatically to verify the integration."
        )

        result = handler.send_message(recipient, test_message)

        print("\n✅ Message sent successfully!")
        print(f"   SID: {result['sid']}")
        print(f"   Status: {result['status']}")
        print(f"   To: {result['to']}")
        print(f"   From: {result['from']}")

    except Exception as e:
        print(f"\n❌ Error sending message: {e}")
        print("\nTroubleshooting tips:")
        print("1. Verify your Twilio credentials in .env")
        print("2. Ensure your Twilio number is WhatsApp-enabled")
        print("3. Check that the recipient number is in WhatsApp format (+countrycode)")
        print("4. Verify you have sufficient Twilio credit")


if __name__ == "__main__":
    main()
