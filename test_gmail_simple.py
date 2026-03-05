"""
Simple Gmail test script - Run this directly from the project root.
This will open a browser window for Gmail authentication.
"""
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import base64
import os

SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.modify'
]

CREDENTIALS_FILE = 'credentials.json'
TOKEN_FILE = 'token.json'

def main():
    print("=" * 60)
    print("GMAIL API CONNECTION TEST")
    print("=" * 60)
    
    creds = None
    
    # Load existing token
    if os.path.exists(TOKEN_FILE):
        print("\n[INFO] Found existing token.json, loading...")
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    
    # If no valid credentials, login
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("[INFO] Refreshing expired token...")
            creds.refresh(Request())
        else:
            print("\n[INFO] No valid credentials found. Starting OAuth flow...")
            print("[INFO] A browser window should open shortly.")
            print("[INFO] Please sign in with your Gmail account and allow access.")
            
            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_FILE, SCOPES
            )
            creds = flow.run_local_server(port=0, open_browser=True)
        
        # Save token for next time
        with open(TOKEN_FILE, 'w') as f:
            f.write(creds.to_json())
        print("\n[OK] token.json saved successfully")
    
    # Build Gmail service
    print("\n[INFO] Building Gmail service...")
    service = build('gmail', 'v1', credentials=creds)
    
    # Get email address
    profile = service.users().getProfile(userId='me').execute()
    email = profile['emailAddress']
    print(f"[OK] Gmail connected as: {email}")
    
    # Test: Fetch emails
    print("\n" + "-" * 60)
    print("TEST 1: Fetching last 5 emails...")
    print("-" * 60)
    results = service.users().messages().list(
        userId='me', maxResults=5
    ).execute()
    
    messages = results.get('messages', [])
    if messages:
        for i, msg in enumerate(messages, 1):
            detail = service.users().messages().get(
                userId='me', id=msg['id'], format='metadata'
            ).execute()
            headers = {h['name']: h['value'] for h in detail['payload']['headers']}
            print(f"\n  {i}. Subject: {headers.get('Subject', 'No Subject')}")
            print(f"     From: {headers.get('From', 'Unknown')}")
    else:
        print("  [INFO] No emails found")
    
    # Test: Send email to self
    print("\n" + "-" * 60)
    print("TEST 2: Sending test email to yourself...")
    print("-" * 60)
    
    message = MIMEMultipart()
    message['to'] = email
    message['subject'] = 'FTE Test Email'
    body = 'This is a test from your Customer Success FTE system. Gmail integration is working!'
    message.attach(MIMEText(body, 'plain'))
    
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
    result = service.users().messages().send(
        userId='me', body={'raw': raw}
    ).execute()
    
    print(f"[OK] Email sent! Message ID: {result['id']}")
    
    print("\n" + "=" * 60)
    print("[SUCCESS] ALL TESTS PASSED - Gmail is fully connected!")
    print("=" * 60)
    print(f"\nNext steps:")
    print(f"  - Check your inbox at {email} for the test email")
    print(f"  - The token.json file will be reused for future connections")
    print(f"  - You can now use src/channels/gmail_handler.py in your app")

if __name__ == '__main__':
    main()
