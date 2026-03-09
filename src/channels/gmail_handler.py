"""
FlowSync Gmail Channel Handler
Handles incoming/outgoing emails via Gmail API
"""

import base64
from email.mime.text import MIMEText
from typing import Dict, Optional
import os

from src.agent.customer_success_agent import process_customer_message


class GmailHandler:
    """Handle Gmail integration"""
    
    def __init__(self):
        self.service = None
        self.support_email = os.getenv('GMAIL_SUPPORT_EMAIL', 'support@flowsync.io')
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Gmail API using OAuth2"""
        try:
            from google_auth_oauthlib.flow import InstalledAppFlow
            from google.auth.transport.requests import Request
            from google.oauth2.credentials import Credentials
            from googleapiclient.discovery import build
            import pickle

            credentials_path = os.getenv('GMAIL_CREDENTIALS', 'credentials.json')
            token_path = 'token.json'  # Stores OAuth2 token
            
            creds = None
            
            # Load existing token
            if os.path.exists(token_path):
                with open(token_path, 'rb') as token:
                    creds = pickle.load(token)
            
            # Refresh or get new credentials
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    if os.path.exists(credentials_path):
                        flow = InstalledAppFlow.from_client_secrets_file(
                            credentials_path,
                            scopes=['https://www.googleapis.com/auth/gmail.send',
                                    'https://www.googleapis.com/auth/gmail.readonly']
                        )
                        creds = flow.run_local_server(port=8080)
                        # Save token for future use
                        with open(token_path, 'wb') as token:
                            pickle.dump(creds, token)
                        print("[OK] Gmail OAuth2 authentication complete")
                    else:
                        print("[WARN] Gmail credentials not found - running in mock mode")
                        return
                
                print("[OK] Gmail authenticated")
            
            self.service = build('gmail', 'v1', credentials=creds)
            
        except Exception as e:
            print(f"[ERROR] Gmail auth error: {e}")
            self.service = None
    
    def receive_email(self, from_email: str, subject: str, body: str) -> Dict:
        """Process incoming email"""
        print(f"[INFO] Received email from {from_email}")
        print(f"   Subject: {subject}")
        
        # Process through agent
        result = process_customer_message(
            channel='gmail',
            customer_email=from_email,
            customer_name=from_email.split('@')[0],
            subject=subject,
            message=body
        )
        
        print(f"[OK] Ticket created: {result['ticket_id']}")
        return result

    def send_reply(self, to_email: str, subject: str, body: str,
                   thread_id: Optional[str] = None) -> Dict:
        """Send email reply"""
        print(f"[INFO] Sending reply to {to_email}")
        
        if self.service:
            try:
                message = MIMEText(body)
                message['to'] = to_email
                message['from'] = self.support_email
                message['subject'] = f"Re: {subject}"
                
                if thread_id:
                    message['References'] = thread_id
                    message['In-Reply-To'] = thread_id
                
                raw_message = base64.urlsafe_b64encode(
                    message.as_bytes()
                ).decode()
                
                send_body = {'raw': raw_message}
                
                if thread_id:
                    result = self.service.users().messages().send(
                        userId='me',
                        body=send_body,
                        threadId=thread_id
                    ).execute()
                else:
                    result = self.service.users().messages().send(
                        userId='me',
                        body=send_body
                    ).execute()
                
                print(f"[OK] Email sent: {result['id']}")
                return {'status': 'sent', 'message_id': result['id']}
                
            except Exception as e:
                print(f"[ERROR] Error sending email: {e}")
                return {'status': 'error', 'error': str(e)}
        else:
            # Mock mode
            print("[OK] Email sent (mock)")
            return {
                'status': 'sent',
                'message_id': 'mock-' + subject.replace(' ', '-').lower()
            }
    
    def handle_webhook(self, webhook_data: Dict) -> Dict:
        """Handle Gmail webhook notification"""
        # Extract email data from webhook
        from_email = webhook_data.get('from', '')
        subject = webhook_data.get('subject', '')
        body = webhook_data.get('body', '')
        thread_id = webhook_data.get('thread_id')
        
        # Process email
        result = self.receive_email(from_email, subject, body)
        
        # Send reply
        reply_result = self.send_reply(
            to_email=from_email,
            subject=subject,
            body=result['response'],
            thread_id=thread_id
        )
        
        return {
            'ticket_id': result['ticket_id'],
            'response_sent': reply_result['status'] == 'sent'
        }


# Global handler instance
gmail_handler = GmailHandler()


def handle_gmail_email(from_email: str, subject: str, body: str) -> Dict:
    """Main entry point for Gmail emails"""
    return gmail_handler.receive_email(from_email, subject, body)


def send_gmail_reply(to_email: str, subject: str, body: str, 
                    thread_id: Optional[str] = None) -> Dict:
    """Main entry point for sending Gmail replies"""
    return gmail_handler.send_reply(to_email, subject, body, thread_id)


if __name__ == "__main__":
    # Test Gmail handler
    result = handle_gmail_email(
        from_email='customer@example.com',
        subject='Password Reset Help',
        body='I forgot my password and need help resetting it.'
    )
    print(f"\nTicket: {result['ticket_id']}")
    print(f"Response:\n{result['response']}")
