"""
Test the FastAPI application endpoints.
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def print_section(title):
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)

def test_health():
    """Test 1: Health check"""
    print_section("TEST 1: Health Check")
    
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=10)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
        print("\n[PASS] Health check passed!")
        return True
        
    except Exception as e:
        print(f"[FAIL] Health check failed: {e}")
        return False


def test_web_form():
    """Test 2: Web form endpoint"""
    print_section("TEST 2: Web Form Endpoint")
    
    payload = {
        "name": "John Customer",
        "email": "john@test.com",
        "subject": "Password help",
        "message": "I forgot my password and need help resetting it please. I've checked my spam folder but didn't receive any reset email."
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/webhooks/web_form",
            json=payload,
            timeout=30
        )
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Response: {json.dumps(result, indent=2)[:500]}...")
            print(f"\nTicket ID: {result.get('ticket_id')}")
            print(f"Escalated: {result.get('escalated')}")
            print(f"Response preview: {result.get('response', '')[:200]}...")
            print("\n[PASS] Web form test passed!")
            return True
        else:
            print(f"Error: {response.text}")
            return False
        
    except Exception as e:
        print(f"[FAIL] Web form test failed: {e}")
        return False


def test_process():
    """Test 3: Test process endpoint"""
    print_section("TEST 3: Test Process Endpoint")
    
    payload = {
        "channel": "email",
        "customer_email": "test@example.com",
        "customer_name": "Test User",
        "subject": "Team Members",
        "message": "How do I add team members to my workspace?"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/test/process",
            json=payload,
            timeout=30
        )
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Response: {json.dumps(result, indent=2)[:600]}...")
            print(f"\nTicket ID: {result.get('ticket_id')}")
            print(f"Channel: {result.get('channel')}")
            print(f"Escalated: {result.get('escalated')}")
            print(f"Sentiment: {result.get('sentiment')}")
            print(f"Processing Time: {result.get('processing_time_ms', 0):.0f}ms")
            print("\n[PASS] Test process test passed!")
            return True
        else:
            print(f"Error: {response.text}")
            return False
        
    except Exception as e:
        print(f"[FAIL] Test process test failed: {e}")
        return False


def test_metrics():
    """Test 4: Metrics endpoint"""
    print_section("TEST 4: Metrics Endpoint")
    
    try:
        response = requests.get(f"{BASE_URL}/metrics", timeout=10)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        assert response.status_code == 200
        print("\n[PASS] Metrics test passed!")
        return True
        
    except Exception as e:
        print(f"[FAIL] Metrics test failed: {e}")
        return False


def test_mock_gmail():
    """Test 5: Mock Gmail webhook"""
    print_section("TEST 5: Mock Gmail Webhook")
    
    params = {
        "from_email": "sarah@techstartup.io",
        "from_name": "Sarah Chen",
        "subject": "Slack integration help",
        "body": "Hi, I'm trying to connect our Slack workspace to FlowSync but keep getting an authentication error. Can you help?"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/test/mock/gmail",
            params=params,
            timeout=30
        )
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Webhook Created: {result.get('webhook_created')}")
            print(f"Result channel: {result.get('result', {}).get('channel')}")
            print(f"Result escalated: {result.get('result', {}).get('escalated')}")
            print(f"Response preview: {result.get('result', {}).get('response', '')[:200]}...")
            print("\n[PASS] Mock Gmail test passed!")
            return True
        else:
            print(f"Error: {response.text}")
            return False
        
    except Exception as e:
        print(f"[FAIL] Mock Gmail test failed: {e}")
        return False


def test_mock_whatsapp():
    """Test 6: Mock WhatsApp webhook"""
    print_section("TEST 6: Mock WhatsApp Webhook")
    
    params = {
        "from_number": "+15551234567",
        "body": "hey how do i add team members"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/test/mock/whatsapp",
            params=params,
            timeout=30
        )
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Webhook Created: {result.get('webhook_created')}")
            print(f"Result channel: {result.get('result', {}).get('channel')}")
            print(f"Result escalated: {result.get('result', {}).get('escalated')}")
            print(f"Response preview: {result.get('result', {}).get('response', '')[:200]}...")
            print("\n[PASS] Mock WhatsApp test passed!")
            return True
        else:
            print(f"Error: {response.text}")
            return False
        
    except Exception as e:
        print(f"[FAIL] Mock WhatsApp test failed: {e}")
        return False


def main():
    """Run all API tests."""
    print("\n" + "=" * 70)
    print("  FlowSync FastAPI Application Test Suite")
    print("=" * 70)
    
    # Wait for server to be ready
    print("\nWaiting for server to be ready...")
    time.sleep(3)
    
    results = []
    
    # Run tests
    results.append(("Health Check", test_health()))
    results.append(("Web Form", test_web_form()))
    results.append(("Test Process", test_process()))
    results.append(("Metrics", test_metrics()))
    results.append(("Mock Gmail", test_mock_gmail()))
    results.append(("Mock WhatsApp", test_mock_whatsapp()))
    
    # Summary
    print_section("TEST SUMMARY")
    
    passed = sum(1 for _, r in results if r)
    failed = sum(1 for _, r in results if not r)
    total = len(results)
    
    for name, result in results:
        status = "PASS" if result else "FAIL"
        symbol = "✓" if result else "✗"
        print(f"  [{status}] {symbol} {name}")
    
    print(f"\n  Total: {total} tests, {passed} passed, {failed} failed")
    print(f"  Pass Rate: {passed/total*100:.1f}%")
    print("=" * 70)
    
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    exit(main())
