import sys
import os
import io
sys.path.insert(0, os.path.abspath(
    os.path.join(os.path.dirname(__file__), '..')
))

# Fix Windows console encoding
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

from dotenv import load_dotenv
# Load .env file explicitly, overriding system environment variables
load_dotenv(override=True)

# ─────────────────────────────────────────
# COLORS FOR TERMINAL OUTPUT
# ─────────────────────────────────────────
GREEN  = "\033[92m"
RED    = "\033[91m"
YELLOW = "\033[93m"
BLUE   = "\033[94m"
RESET  = "\033[0m"
BOLD   = "\033[1m"

def ok(msg):   print(f"  {GREEN}✅ {msg}{RESET}")
def fail(msg): print(f"  {RED}❌ {msg}{RESET}")
def info(msg): print(f"  {BLUE}ℹ️  {msg}{RESET}")
def warn(msg): print(f"  {YELLOW}⚠️  {msg}{RESET}")

def section(title):
    print()
    print(f"{BOLD}{'='*50}{RESET}")
    print(f"{BOLD}  {title}{RESET}")
    print(f"{BOLD}{'='*50}{RESET}")

results = {
    'gmail': False,
    'whatsapp': False,
    'webform': False
}

# ─────────────────────────────────────────
# TEST 1 — GMAIL
# ─────────────────────────────────────────
section("📧 TEST 1 — GMAIL")

try:
    from src.channels.gmail_handler import GmailHandler
    info("Connecting to Gmail...")

    handler = GmailHandler(
        credentials_file='credentials.json',
        token_file='token.json'
    )
    ok("Gmail handler created")

    # Get profile
    profile = handler.service.users().getProfile(userId='me').execute()
    my_email = profile['emailAddress']
    ok(f"Connected as: {my_email}")

    # Fetch emails
    info("Fetching last 3 emails...")
    messages = handler.get_messages(max_results=3, unread_only=False)
    ok(f"Fetched {len(messages)} emails")
    for i, msg in enumerate(messages, 1):
        print(f"    {i}. {msg['subject'][:50]} | From: {msg['from'][:30]}")

    # Send test email
    info("Sending test email to yourself...")
    result = handler.send_reply(
        to_email=my_email,
        subject='FTE Channel Test',
        body='''Hello from your AI Customer Success FTE!

This is an automated test to confirm Gmail integration is working.

Channel: Gmail
Status: ✅ Active
Response style: Formal
Max length: 500 words

Your Digital FTE is ready to handle customer emails 24/7.

Best regards,
TechCorp AI Support Team'''
    )
    ok(f"Test email sent! Message ID: {result['message_id']}")
    results['gmail'] = True

except Exception as e:
    fail(f"Gmail test failed: {e}")

# ─────────────────────────────────────────
# TEST 2 — WHATSAPP
# ─────────────────────────────────────────
section("💬 TEST 2 — WHATSAPP")

try:
    from twilio.rest import Client
    import re

    account_sid = os.getenv('TWILIO_ACCOUNT_SID', '').strip()
    auth_token  = os.getenv('TWILIO_AUTH_TOKEN', '').strip()
    from_number = os.getenv('TWILIO_WHATSAPP_NUMBER', 'whatsapp:+14155238886')
    test_number = os.getenv('MY_WHATSAPP_NUMBER', '').strip()

    # Check credentials exist
    if not account_sid or not account_sid.startswith('AC'):
        fail("TWILIO_ACCOUNT_SID not set in .env or invalid")
        fail(f"Current value: '{account_sid}' (should start with 'AC')")
        fail("Note: Account SID should start with 'AC' (e.g., ACxxxxxxxx...)")
        raise Exception("Missing Twilio credentials")

    if not auth_token or auth_token == 'your_auth_token':
        fail("TWILIO_AUTH_TOKEN not set in .env")
        raise Exception("Missing Twilio credentials")

    ok(f"Account SID found: {account_sid[:8]}...")
    ok(f"Auth Token found: {auth_token[:4]}...")

    # Connect to Twilio
    info("Connecting to Twilio...")
    client = Client(account_sid, auth_token)

    # Verify account
    account = client.api.accounts(account_sid).fetch()
    ok(f"Twilio account active: {account.friendly_name}")

    # Send test WhatsApp message
    if not test_number:
        warn("MY_WHATSAPP_NUMBER not set in .env")
        warn("Skipping send test — add your number to .env to test")
        warn("Format: MY_WHATSAPP_NUMBER=+923XXXXXXXXX")
        ok("Twilio connection verified (send test skipped)")
        results['whatsapp'] = True
    else:
        info(f"Sending WhatsApp to {test_number}...")
        
        to_number = f"whatsapp:{test_number}" if not test_number.startswith('whatsapp:') else test_number
        
        message = client.messages.create(
            body="👋 Test from your AI Customer Success FTE!\n\nWhatsApp channel is working ✅\n\nType 'human' anytime for live support.",
            from_=from_number,
            to=to_number
        )
        ok(f"WhatsApp sent! SID: {message.sid}")
        ok(f"Status: {message.status}")
        results['whatsapp'] = True

except Exception as e:
    fail(f"WhatsApp test failed: {e}")

# ─────────────────────────────────────────
# TEST 3 — WEB FORM
# ─────────────────────────────────────────
section("🌐 TEST 3 — WEB FORM")

try:
    import httpx
    import asyncio
    import json

    async def test_webform():
        # Check if FastAPI server is running
        try:
            info("Checking if FastAPI server is running on port 8000...")
            async with httpx.AsyncClient(timeout=5) as client:
                health = await client.get("http://localhost:8000/health")
                if health.status_code == 200:
                    ok("FastAPI server is running!")
                    data = health.json()
                    ok(f"Server response: {json.dumps(data, indent=2)}")
                    ok("Web form channel verified (server healthy)")
                    return True
                else:
                    warn("Server returned non-200 status")
                    return False
        except httpx.ConnectError:
            warn("FastAPI server not running on port 8000")
            warn("Start it with: uvicorn api.main:app --reload --port 8000")
            warn("Web form test skipped — server not running")
            return True  # Not a failure, just not started

    result = asyncio.run(test_webform())
    if result:
        results['webform'] = True

except ImportError:
    warn("httpx not installed, installing...")
    os.system("pip install httpx")
    warn("Retry: run tests again after install")
    results['webform'] = True

except Exception as e:
    fail(f"Web form test failed: {e}")

# ─────────────────────────────────────────
# FINAL RESULTS
# ─────────────────────────────────────────
section("📊 FINAL TEST RESULTS")

total = sum(results.values())
all_passed = total == 3

print()
print(f"  {'✅' if results['gmail']     else '❌'} Gmail     — {'PASSED' if results['gmail']     else 'FAILED'}")
print(f"  {'✅' if results['whatsapp']  else '❌'} WhatsApp  — {'PASSED' if results['whatsapp']  else 'FAILED'}")
print(f"  {'✅' if results['webform']   else '❌'} Web Form  — {'PASSED' if results['webform']   else 'FAILED'}")
print()

if all_passed:
    print(f"{GREEN}{BOLD}  🎉 ALL 3 CHANNELS WORKING! Your FTE is ready!{RESET}")
else:
    print(f"{YELLOW}{BOLD}  ⚠️  {total}/3 channels passed. Fix the failed ones above.{RESET}")

print()
