"""
Gmail Auth using Authorization Code
This method doesn't require redirect URI configuration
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
    print("GMAIL API AUTHENTICATION (Manual Code Method)")
    print("=" * 60)
    print()
    
    # Delete existing token for fresh auth
    if os.path.exists(TOKEN_FILE):
        print("[INFO] Deleting existing token.json for fresh auth...")
        os.remove(TOKEN_FILE)
    
    print("[INFO] Loading credentials...")
    
    with open(CREDENTIALS_FILE, 'r') as f:
        client_config = json.load(f)
    
    # Get the client config (handle both 'installed' and 'web' types)
    if 'installed' in client_config:
        client_config = client_config['installed']
    elif 'web' in client_config:
        client_config = client_config['web']
    
    print("[INFO] Generating authorization URL...")
    print()
    
    from google_auth_oauthlib.flow import Flow
    flow = Flow.from_client_config(
        client_config=client_config,
        scopes=SCOPES,
        redirect_uri='urn:ietf:wg:oauth:2.0:oob'
    )
    
    authorization_url, state = flow.authorization_url(
        access_type='offline',
        include_granted_scopes='true',
        prompt='consent'
    )
    
    print("STEP 1: Copy and paste this URL into your browser:")
    print()
    print("=" * 60)
    print(authorization_url)
    print("=" * 60)
    print()
    print("STEP 2: Sign in with your Gmail account")
    print("STEP 3: Click 'Allow' to grant permissions")
    print("STEP 4: You will see a page with an authorization code")
    print("        (It will say 'Copy this code' or show a code like '4/0A...')")
    print()
    
    code = input("STEP 5: Paste the authorization code here: ").strip()
    
    if not code:
        print("[ERROR] No code provided. Exiting.")
        return
    
    print()
    print("[INFO] Exchanging code for tokens...")
    
    try:
        flow.fetch_token(code=code)
        creds = flow.credentials
        
        if creds is None:
            print("[ERROR] Failed to get credentials")
            return
        
        # Save token
        with open(TOKEN_FILE, 'w', encoding='utf-8') as f:
            f.write(creds.to_json())
        
        print("[OK] token.json saved successfully!")
        print()
        
        # Test connection
        print("[INFO] Testing Gmail connection...")
        service = build('gmail', 'v1', credentials=creds)
        profile = service.users().getProfile(userId='me').execute()
        
        print()
        print("=" * 60)
        print("[SUCCESS] Gmail connected as: {}".format(profile['emailAddress']))
        print("=" * 60)
        print()
        print("Authentication complete! You can now use Gmail API.")
        print("Run: python src/channels/test_gmail.py")
        
    except Exception as e:
        print("[ERROR] Authentication failed: {}".format(e))
        print()
        print("Make sure you:")
        print("1. Copied the entire authorization code")
        print("2. Didn't include any extra spaces")
        print("3. Completed the auth within 10 minutes")

if __name__ == '__main__':
    main()
