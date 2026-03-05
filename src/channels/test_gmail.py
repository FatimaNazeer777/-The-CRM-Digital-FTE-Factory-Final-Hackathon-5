import sys
import os
sys.path.insert(0, os.path.abspath(
    os.path.join(os.path.dirname(__file__), '..', '..')
))

from src.channels.gmail_handler import GmailHandler
import webbrowser

def run_test():
    print("=" * 50)
    print("GMAIL CONNECTION TEST")
    print("=" * 50)
    print()
    print("Step 1: Starting Gmail auth...")
    print("A browser window will open shortly.")
    print("If it doesn't open, copy the URL from the terminal below.")
    print()

    try:
        handler = GmailHandler(
            credentials_file='credentials.json',
            token_file='token.json'
        )
        print("[OK] Connected!")
    except Exception as e:
        print("[ERROR] Connection failed: {}".format(e))
        return

    print()
    print("Step 2: Fetching last 3 emails...")
    try:
        messages = handler.get_messages(
            max_results=3, 
            unread_only=False
        )
        if messages:
            for i, msg in enumerate(messages, 1):
                print("  {}. From: {}".format(i, msg['from']))
                print("     Subject: {}".format(msg['subject']))
                print()
        else:
            print("  No emails found")
    except Exception as e:
        print("[ERROR] Fetch failed: {}".format(e))
        return

    print("Step 3: Sending test email to yourself...")
    try:
        profile = handler.service.users().getProfile(
            userId='me'
        ).execute()
        my_email = profile['emailAddress']

        result = handler.send_reply(
            to_email=my_email,
            subject='FTE Test Email',
            body='Gmail integration is working!'
        )
        print("[OK] Email sent! ID: {}".format(result['message_id']))
    except Exception as e:
        print("[ERROR] Send failed: {}".format(e))
        return

    print()
    print("=" * 50)
    print("[SUCCESS] ALL TESTS PASSED - Gmail fully connected!")
    print("=" * 50)

if __name__ == '__main__':
    run_test()
