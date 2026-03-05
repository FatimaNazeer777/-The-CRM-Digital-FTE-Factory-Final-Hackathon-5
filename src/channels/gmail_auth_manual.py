from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import os
import json

SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.modify'
]

CREDENTIALS_FILE = 'credentials.json'
TOKEN_FILE = 'token.json'

def get_gmail_service():
    creds = None
    
    # Load existing token
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    
    # If no valid credentials, login
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_FILE, SCOPES
            )
            # Use console mode for manual authorization code entry
            creds = flow.run_console()
        
        # Save token for next time
        with open(TOKEN_FILE, 'w') as f:
            f.write(creds.to_json())
        print(f"[OK] token.json saved successfully")
    
    service = build('gmail', 'v1', credentials=creds)
    
    # Get email address
    profile = service.users().getProfile(userId='me').execute()
    print(f"[OK] Gmail connected as: {profile['emailAddress']}")
    
    return service

if __name__ == '__main__':
    service = get_gmail_service()
