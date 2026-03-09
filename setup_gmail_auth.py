"""
Gmail OAuth2 Authentication Setup Script
Run this to authenticate your Gmail account
"""

import os
import pickle
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

# Scopes for Gmail API
SCOPES = [
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.readonly'
]

def authenticate():
    """Authenticate with Gmail and save token"""
    creds = None
    credentials_path = 'credentials.json'
    token_path = 'token.json'
    
    # Load existing token
    if os.path.exists(token_path):
        with open(token_path, 'rb') as token:
            creds = pickle.load(token)
    
    # Refresh or get new credentials
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("Refreshing token...")
            creds.refresh(Request())
        else:
            if not os.path.exists(credentials_path):
                print("❌ credentials.json not found!")
                print("Download it from Google Cloud Console")
                return False
            
            print("Starting OAuth2 flow...")
            print("A browser window will open for authentication")
            print("Accept the permissions and return here\n")
            
            flow = InstalledAppFlow.from_client_secrets_file(
                credentials_path,
                scopes=SCOPES
            )
            creds = flow.run_local_server(port=8080)
            
            # Save token for future use
            with open(token_path, 'wb') as token:
                pickle.dump(creds, token)
            
            print("\n✓ Authentication successful!")
            print(f"✓ Token saved to: {token_path}")
            return True
    
    print("✓ Already authenticated!")
    return True

if __name__ == "__main__":
    print("=" * 60)
    print("FlowSync Gmail OAuth2 Setup")
    print("=" * 60)
    print()
    
    if authenticate():
        print("\n✓ Gmail is now configured!")
        print("You can now send emails via Gmail API")
    else:
        print("\n✗ Authentication failed")
