"""
Gmail Auth - Local Server Method
"""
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

def main():
    print("=" * 60)
    print("GMAIL API AUTHENTICATION")
    print("=" * 60)
    print()
    
    # Delete existing token for fresh auth
    if os.path.exists(TOKEN_FILE):
        print("[INFO] Deleting existing token.json...")
        os.remove(TOKEN_FILE)
    
    print("[INFO] Starting authentication...")
    print()
    print("A browser window will open.")
    print("Sign in with Gmail and click Allow.")
    print("The page may show a 404 error - that's OK, just wait for the terminal.")
    print()
    
    flow = InstalledAppFlow.from_client_secrets_file(
        CREDENTIALS_FILE, SCOPES
    )
    
    # Run local server on port 8080
    creds = flow.run_local_server(host='localhost', port=8080, open_browser=True)
    
    # Save token
    with open(TOKEN_FILE, 'w', encoding='utf-8') as f:
        f.write(creds.to_json())
    
    print()
    print("[OK] token.json saved!")
    print()
    
    # Test connection
    service = build('gmail', 'v1', credentials=creds)
    profile = service.users().getProfile(userId='me').execute()
    
    print("=" * 60)
    print("[SUCCESS] Gmail connected as: {}".format(profile['emailAddress']))
    print("=" * 60)

if __name__ == '__main__':
    main()
