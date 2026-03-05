"""
Gmail Auth - Shows URL first, then starts server
"""
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import os
import webbrowser
import time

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
    
    print("[INFO] Creating auth flow...")
    
    flow = InstalledAppFlow.from_client_secrets_file(
        CREDENTIALS_FILE, SCOPES
    )
    
    # Get authorization URL first
    auth_url, _ = flow.authorization_url(
        access_type='offline',
        include_granted_scopes='true',
        prompt='consent'
    )
    
    print()
    print("Opening browser in 3 seconds...")
    print("Or copy this URL:")
    print()
    print(auth_url)
    print()
    
    # Try to open browser
    try:
        webbrowser.open(auth_url)
        print("[INFO] Browser opened!")
    except Exception as e:
        print("[WARN] Could not open browser: {}".format(e))
    
    print()
    print("Starting local server to catch redirect...")
    print("Please complete auth in browser...")
    print()
    
    # Now run local server to catch the redirect
    creds = flow.run_local_server(host='localhost', port=8080, open_browser=False)
    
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
