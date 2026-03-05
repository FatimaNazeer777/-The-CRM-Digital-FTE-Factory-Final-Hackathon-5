from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import base64
import os
import re
from datetime import datetime
import webbrowser
import sys

SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.modify'
]

class GmailHandler:
    def __init__(
        self, 
        credentials_file='credentials.json', 
        token_file='token.json'
    ):
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.service = self._get_service()

    def _get_service(self):
        creds = None

        if os.path.exists(self.token_file):
            creds = Credentials.from_authorized_user_file(
                self.token_file, SCOPES
            )

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, SCOPES
                )
                # Open browser for auth, then capture redirect on localhost
                creds = flow.run_local_server(port=0, open_browser=False)

            with open(self.token_file, 'w') as f:
                f.write(creds.to_json())

        return build('gmail', 'v1', credentials=creds)

    def get_messages(self, max_results=10, unread_only=False):
        query = 'is:unread' if unread_only else ''
        results = self.service.users().messages().list(
            userId='me',
            q=query,
            maxResults=max_results
        ).execute()

        messages = []
        for msg in results.get('messages', []):
            detail = self.service.users().messages().get(
                userId='me',
                id=msg['id'],
                format='full'
            ).execute()

            headers = {
                h['name']: h['value']
                for h in detail['payload']['headers']
            }
            body = self._extract_body(detail['payload'])

            messages.append({
                'id': msg['id'],
                'thread_id': detail.get('threadId'),
                'from': headers.get('From', ''),
                'subject': headers.get('Subject', ''),
                'body': body,
                'received_at': datetime.utcnow().isoformat()
            })

        return messages

    def send_reply(self, to_email, subject, body, thread_id=None):
        message = MIMEMultipart()
        message['to'] = to_email
        message['subject'] = (
            subject if subject.startswith('Re:') 
            else f'Re: {subject}'
        )
        message.attach(MIMEText(body, 'plain'))

        raw = base64.urlsafe_b64encode(
            message.as_bytes()
        ).decode('utf-8')

        payload = {'raw': raw}
        if thread_id:
            payload['threadId'] = thread_id

        result = self.service.users().messages().send(
            userId='me',
            body=payload
        ).execute()

        return {'message_id': result['id'], 'status': 'sent'}

    def mark_as_read(self, message_id):
        self.service.users().messages().modify(
            userId='me',
            id=message_id,
            body={'removeLabelIds': ['UNREAD']}
        ).execute()
        return True

    def _extract_body(self, payload):
        if 'body' in payload and payload['body'].get('data'):
            return base64.urlsafe_b64decode(
                payload['body']['data']
            ).decode('utf-8', errors='ignore')
        if 'parts' in payload:
            for part in payload['parts']:
                if part.get('mimeType') == 'text/plain':
                    if part['body'].get('data'):
                        return base64.urlsafe_b64decode(
                            part['body']['data']
                        ).decode('utf-8', errors='ignore')
        return ''

    def _extract_email(self, from_header):
        match = re.search(r'<(.+?)>', from_header)
        return match.group(1) if match else from_header
