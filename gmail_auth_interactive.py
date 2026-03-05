"""
Gmail Interactive Auth Script
Run this from the project root to authenticate and generate token.json
"""
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import os
import webbrowser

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
        print("[INFO] Found existing token.json")
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    
    # If no valid credentials, login
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("[INFO] Refreshing expired token...")
            creds.refresh(Request())
        else:
            print("[INFO] Starting OAuth flow...")
            print()
            
            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_FILE, SCOPES
            )
            
            # Get authorization URL
            auth_url, _ = flow.authorization_url(prompt='consent')
            
            print("STEP 1: Open this URL in your browser:")
            print("-" * 60)
            print(auth_url)
            print("-" * 60)
            print()
            print("STEP 2: Sign in with your Gmail account and click Allow")
            print()
            
            # Try to open browser automatically
            try:
                webbrowser.open(auth_url)
                print("[INFO] Browser opened. If not, copy the URL above.")
            except:
                pass
            
            print()
            print("STEP 3: After allowing access, you'll be redirected to a localhost URL")
            print("        Copy that entire URL from your browser's address bar")
            print("        and paste it below:")
            print()
            
            redirect_response = input("Paste the redirect URL here: ").strip()
            
            if not redirect_response:
                print("[ERROR] No URL provided. Exiting.")
                return
            
            # Exchange the code for tokens
            flow.fetch_token(code=redirect_response.split('code=')[1].split('&')[0] if 'code=' in redirect_response else None)
            creds = flow.credentials
            
            if creds is None:
                # Try parsing the full redirect URL
                import urllib.parse
                parsed = urllib.parse.urlparse(redirect_response)
                params = urllib.parse.parse_qs(parsed.query)
                if 'code' in params:
                    flow.fetch_token(code=params['code'][0])
                    creds = flow.credentials
            
            if creds is None:
                print("[ERROR] Failed to get credentials. Make sure you pasted the full redirect URL.")
                return
        
        # Save token for next time
        with open(TOKEN_FILE, 'w') as f:
            f.write(creds.to_json())
        print()
        print("[OK] token.json saved successfully")
    
    # Build Gmail service
    print()
    print("[INFO] Building Gmail service...")
    service = build('gmail', 'v1', credentials=creds)
    
    # Get email address
    profile = service.users().getProfile(userId='me').execute()
    print("[OK] Gmail connected as: {}".format(profile['emailAddress']))
    print()
    print("=" * 60)
    print("[SUCCESS] Authentication complete!")
    print("=" * 60)
    print()
    print("You can now run: python src/channels/test_gmail.py")

if __name__ == '__main__':
    main()
