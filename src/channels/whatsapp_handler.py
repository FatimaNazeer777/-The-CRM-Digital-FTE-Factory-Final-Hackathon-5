"""
FlowSync WhatsApp Channel Handler
Handles incoming/outgoing WhatsApp messages via Whapi.io
Documentation: https://docs.whapi.io/
"""

import requests
import os
from typing import Dict, Optional
from datetime import datetime

from src.agent.customer_success_agent import process_customer_message


class WhatsAppHandler:
    """Handle WhatsApp integration using Whapi.io"""

    def __init__(self):
        self.api_key = os.getenv('WHAPI_API_KEY', '')
        self.whatsapp_id = os.getenv('WHAPI_WHATSAPP_ID', '')
        self.base_url = "https://api.whapi.io"
        self._initialized = bool(self.api_key and self.whatsapp_id)
        
        if self._initialized:
            print("[OK] Whapi WhatsApp API configured")
        else:
            print("[WARN] Whapi credentials not found - running in mock mode")

    def send_message(self, to: str, message: str, message_type: str = "text") -> Dict:
        """Send WhatsApp message via Whapi"""
        print(f"[INFO] Sending WhatsApp to {to}")
        
        if self._initialized:
            try:
                url = f"{self.base_url}/v1/send/{self.whatsapp_id}"
                
                headers = {
                    'Authorization': f'Bearer {self.api_key}',
                    'Content-Type': 'application/json'
                }
                
                # Support different message types
                if message_type == "text":
                    payload = {
                        "to": to,
                        "message": message,
                        "message_type": "text"
                    }
                elif message_type == "template":
                    payload = {
                        "to": to,
                        "template_name": message,
                        "message_type": "template"
                    }
                elif message_type == "media":
                    payload = {
                        "to": to,
                        "media_url": message,
                        "message_type": "image"
                    }
                else:
                    payload = {
                        "to": to,
                        "message": message,
                        "message_type": "text"
                    }
                
                response = requests.post(url, json=payload, headers=headers, timeout=10)
                result = response.json()
                
                if response.status_code == 200 and result.get('success'):
                    message_id = result.get('message_id', 'unknown')
                    print(f"[OK] WhatsApp sent: {message_id}")
                    return {'status': 'sent', 'message_id': message_id}
                else:
                    print(f"[ERROR] WhatsApp error: {result}")
                    return {'status': 'error', 'error': result}
                    
            except Exception as e:
                print(f"[ERROR] Error sending WhatsApp: {e}")
                return {'status': 'error', 'error': str(e)}
        else:
            # Mock mode
            print("[OK] WhatsApp sent (mock)")
            return {
                'status': 'sent',
                'message_id': f'mock-{datetime.now().strftime("%Y%m%d%H%M%S")}'
            }

    def receive_message(self, from_number: str, message: str, message_type: str = "text") -> Dict:
        """Process incoming WhatsApp message"""
        print(f"[INFO] Received WhatsApp from {from_number}")
        print(f"   Type: {message_type}")
        print(f"   Message: {message}")
        
        # Process through agent
        result = process_customer_message(
            channel='whatsapp',
            customer_email=from_number,
            customer_name=from_number.replace('+', '').replace(' ', ''),
            subject='WhatsApp Message',
            message=message
        )
        
        print(f"[OK] Ticket created: {result['ticket_id']}")
        return result

    def handle_webhook(self, webhook_data: Dict) -> Dict:
        """
        Handle Whapi webhook notification
        Whapi sends POST requests with message data
        """
        try:
            # Whapi webhook payload structure
            # {
            #     "event": "message",
            #     "data": {
            #         "from": "1234567890",
            #         "from_name": "John Doe",
            #         "message": "Hello",
            #         "type": "text",
            #         "timestamp": 1234567890
            #     }
            # }
            
            event = webhook_data.get('event', '')
            
            if event != 'message':
                return {'status': 'ignored', 'reason': f'Event type: {event}'}
            
            data = webhook_data.get('data', {})
            from_number = data.get('from', '')
            message_text = data.get('message', '')
            message_type = data.get('type', 'text')
            
            if not from_number or not message_text:
                return {'status': 'error', 'error': 'Missing from or message'}
            
            # Process message
            result = self.receive_message(from_number, message_text, message_type)
            
            # Send reply
            reply_result = self.send_message(
                to=from_number,
                message=result['response']
            )
            
            return {
                'ticket_id': result['ticket_id'],
                'response_sent': reply_result['status'] == 'sent'
            }
            
        except Exception as e:
            print(f"[ERROR] Webhook error: {e}")
            return {'status': 'error', 'error': str(e)}

    def get_device_info(self) -> Dict:
        """Get WhatsApp device/connection info"""
        if not self._initialized:
            return {'status': 'error', 'error': 'Not initialized'}
        
        try:
            url = f"{self.base_url}/v1/device/{self.whatsapp_id}"
            headers = {'Authorization': f'Bearer {self.api_key}'}
            
            response = requests.get(url, headers=headers, timeout=10)
            result = response.json()
            
            if response.status_code == 200:
                print("[OK] Device info retrieved")
                return result
            else:
                print(f"[ERROR] Failed to get device info: {result}")
                return {'status': 'error', 'error': result}
                
        except Exception as e:
            print(f"[ERROR] Error getting device info: {e}")
            return {'status': 'error', 'error': str(e)}

    def send_button_message(self, to: str, text: str, buttons: list) -> Dict:
        """Send interactive button message"""
        if not self._initialized:
            return {'status': 'error', 'error': 'Mock mode - buttons not supported'}
        
        try:
            url = f"{self.base_url}/v1/send/{self.whatsapp_id}"
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            payload = {
                "to": to,
                "message": text,
                "message_type": "interactive",
                "interactive": {
                    "type": "button",
                    "buttons": buttons
                }
            }
            
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            result = response.json()
            
            if response.status_code == 200 and result.get('success'):
                print(f"[OK] Button message sent")
                return {'status': 'sent', 'message_id': result.get('message_id')}
            else:
                return {'status': 'error', 'error': result}
                
        except Exception as e:
            return {'status': 'error', 'error': str(e)}


# Global handler instance
whatsapp_handler = WhatsAppHandler()


def handle_whatsapp_message(from_number: str, message: str) -> Dict:
    """Main entry point for WhatsApp messages"""
    return whatsapp_handler.receive_message(from_number, message)


def send_whatsapp_message(to: str, message: str, message_type: str = "text") -> Dict:
    """Main entry point for sending WhatsApp messages"""
    return whatsapp_handler.send_message(to, message, message_type)


if __name__ == "__main__":
    # Test WhatsApp handler
    print("Testing Whapi WhatsApp Handler...")
    print("=" * 50)
    
    result = handle_whatsapp_message(
        from_number='+923001234567',
        message='I need help with my account'
    )
    print(f"\nTicket: {result['ticket_id']}")
    print(f"Response:\n{result['response']}")
    
    send_result = send_whatsapp_message(
        to='+923001234567',
        message='Hello from FlowSync!'
    )
    print(f"\nSend Status: {send_result['status']}")
