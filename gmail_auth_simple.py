"""
Gmail Simple Auth Script - Run this and follow the prompts
"""
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import os
import sys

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
    
    creds = None
    
    # Load existing token
    if os.path.exists(TOKEN_FILE):
        print("[INFO] Found existing token.json, deleting for fresh auth...")
        os.remove(TOKEN_FILE)
    
    print("[INFO] Starting OAuth flow...")
    print()
    print("A browser window will open in 2 seconds...")
    print("If it doesn't open, press Ctrl+C and I'll give you a manual URL.")
    print()
    
    try:
        flow = InstalledAppFlow.from_client_secrets_file(
            CREDENTIALS_FILE, SCOPES
        )
        
        # This will open browser and wait for callback
        creds = flow.run_local_server(port=8080, open_browser=True)
        
    except KeyboardInterrupt:
        print("\n[INFO] Browser didn't open? Let's do it manually...")
        print()
        
        flow = InstalledAppFlow.from_client_secrets_file(
            CREDENTIALS_FILE, SCOPES
        )
        
        auth_url, _ = flow.authorization_url(prompt='consent')
        
        print("Open this URL in your browser:")
        print()
        print(auth_url)
        print()
        print("After you allow access, the browser will show a 404 error - that's OK!")
        print("Just copy the entire URL from the address bar and paste it below:")
        print()
        
        redirect_url = input("Redirect URL: ").strip()
        
        # Extract code from URL
        if 'code=' in redirect_url:
            import urllib.parse
            parsed = urllib.parse.urlparse(redirect_url)
            params = urllib.parse.parse_qs(parsed.query)
            code = params.get('code', [None])[0]
            
            if code:
                flow.fetch_token(code=code)
                creds = flow.credentials
    
    if creds is None:
        print("[ERROR] Authentication failed")
        return
    
    # Save token
    with open(TOKEN_FILE, 'w') as f:
        f.write(creds.to_json())
    
    print()
    print("[OK] token.json saved successfully!")
    print()
    
    # Test the connection
    print("[INFO] Testing Gmail connection...")
    service = build('gmail', 'v1', credentials=creds)
    profile = service.users().getProfile(userId='me').execute()
    
    print()
    print("=" * 60)
    print("[SUCCESS] Gmail connected as: {}".format(profile['emailAddress']))
    print("=" * 60)
    print()
    print("Now you can run: python src/channels/test_gmail.py")

if __name__ == '__main__':
    main()
