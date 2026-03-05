"""
FlowSync Customer Success FTE - Load Test Runner

Automates Locust load testing and generates performance reports.
Run: python tests/run_load_test.py
"""

import subprocess
import sys
import os
import time
import csv
import json
from datetime import datetime

# Add project root to path
sys.path.insert(0, os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))

# Test Configuration
BASE_URL = "http://localhost:8000"
RESULTS_DIR = "tests/load_test_results"
DURATION = "30s"
USERS = 10
SPAWN_RATE = 2


def start_server():
    """Start FastAPI server in background for testing."""
    print("[1/4] Starting FastAPI server...")
    
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn",
         "production.api.main:app",
         "--host", "0.0.0.0", "--port", "8000",
         "--log-level", "warning"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    
    # Wait for server to be ready
    time.sleep(4)
    
    # Verify server is up
    import httpx
    for attempt in range(10):
        try:
            r = httpx.get(f"{BASE_URL}/health", timeout=2)
            if r.status_code == 200:
                print("    Server is ready!")
                return proc
        except Exception:
            time.sleep(1)
    
    print("    WARNING: Server may not be ready")
    return proc


def run_locust():
    """Run Locust load test."""
    print(f"[2/4] Running load test ({USERS} users, {DURATION})...")
    
    os.makedirs(RESULTS_DIR, exist_ok=True)
    
    result = subprocess.run(
        [sys.executable, "-m", "locust",
         "-f", "tests/locustfile.py",
         "--headless",
         "-u", str(USERS),
         "-r", str(SPAWN_RATE),
         "--run-time", DURATION,
         "--host", BASE_URL,
         "--csv", f"{RESULTS_DIR}/results",
         "--csv-full-history",
         "--only-summary"],
        capture_output=True,
        text=True,
        timeout=120
    )
    
    if result.returncode != 0 and result.stderr:
        print(f"    Locust stderr: {result.stderr[-500:]}")
    
    return result


def parse_results():
    """Parse Locust CSV results."""
    stats_file = f"{RESULTS_DIR}/results_stats.csv"
    
    if not os.path.exists(stats_file):
        print(f"    Results file not found: {stats_file}")
        return None
    
    rows = []
    with open(stats_file, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    
    # Find aggregated row
    totals = next(
        (r for r in rows if r.get("Name") == "Aggregated"),
        rows[-1] if rows else None
    )
    
    if not totals:
        return None
    
    return {
        "total_requests": int(totals.get("Request Count", 0)),
        "failures": int(totals.get("Failure Count", 0)),
        "median_response_ms": float(totals.get("Median Response Time", 0)),
        "p95_response_ms": float(totals.get("95%", 0)),
        "p99_response_ms": float(totals.get("99%", 0)),
        "avg_response_ms": float(totals.get("Average Response Time", 0)),
        "rps": float(totals.get("Requests/s", 0)),
    }


def print_report(stats):
    """Print load test report."""
    print("\n" + "=" * 60)
    print("  LOAD TEST RESULTS")
    print("=" * 60)
    
    if not stats:
        print("  No results to display")
        return False
    
    failure_rate = (
        stats["failures"] / stats["total_requests"] * 100
        if stats["total_requests"] > 0 else 0
    )
    
    print(f"\n  Total Requests:    {stats['total_requests']}")
    print(f"  Requests/sec:      {stats['rps']:.1f}")
    print(f"  Failures:          {stats['failures']} ({failure_rate:.1f}%)")
    print(f"  Avg Response:      {stats['avg_response_ms']:.0f}ms")
    print(f"  Median Response:   {stats['median_response_ms']:.0f}ms")
    print(f"  P95 Response:      {stats['p95_response_ms']:.0f}ms")
    print(f"  P99 Response:      {stats['p99_response_ms']:.0f}ms")
    
    print(f"\n  PERFORMANCE TARGETS:")
    
    checks = [
        ("Failure rate < 5%", failure_rate < 5),
        ("Avg response < 5000ms", stats["avg_response_ms"] < 5000),
        ("P95 response < 10000ms", stats["p95_response_ms"] < 10000),
        ("Handled >= 5 req/sec", stats["rps"] >= 5),
    ]
    
    all_passed = True
    for name, passed in checks:
        symbol = "PASS" if passed else "FAIL"
        print(f"  [{symbol}] {name}")
        if not passed:
            all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("  RESULT: All performance targets met!")
    else:
        print("  RESULT: Some targets missed (expected in dev mode)")
    print("=" * 60)
    
    return all_passed


def save_baseline(stats):
    """Save results to performance_baseline.md"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    failure_rate = (
        stats["failures"] / stats["total_requests"] * 100
        if stats["total_requests"] > 0 else 0
    )
    
    content = f"""# FlowSync Customer Success FTE - Performance Baseline

## Test Configuration
- Date: {now}
- Users: {USERS} concurrent
- Duration: {DURATION}
- Spawn Rate: {SPAWN_RATE} users/sec
- Environment: Development (Gemini free tier, local DB)

## Results

| Metric | Actual | Target | Status |
|--------|--------|--------|--------|
| Requests/sec | {stats.get('rps', 0):.1f} | >= 5 | {'PASS' if stats.get('rps', 0) >= 5 else 'FAIL'} |
| Avg Response | {stats.get('avg_response_ms', 0):.0f}ms | < 5000ms | {'PASS' if stats.get('avg_response_ms', 0) < 5000 else 'FAIL'} |
| P95 Response | {stats.get('p95_response_ms', 0):.0f}ms | < 10000ms | {'PASS' if stats.get('p95_response_ms', 0) < 10000 else 'FAIL'} |
| Failure Rate | {failure_rate:.1f}% | < 5% | {'PASS' if failure_rate < 5 else 'FAIL'} |
| Total Requests | {stats.get('total_requests', 0)} | - | - |

## Endpoint Breakdown

| Endpoint | Requests | Avg Response | Failures |
|----------|----------|--------------|----------|
| /health | - | - | - |
| /webhooks/web_form | - | - | - |
| /test/process | - | - | - |
| /metrics | - | - | - |

## Notes
- Fallback mode active (Gemini API quota on free tier)
- Production with paid API key expected to be faster
- Target: 60% AI resolution rate (validated in unit tests)
- Target: <2s response with production API

## Recommendations
1. Enable Gemini API paid tier for production
2. Configure connection pooling for PostgreSQL
3. Add Redis caching for knowledge base searches
4. Scale workers horizontally based on queue depth
"""
    
    with open("tests/performance_baseline.md", "w", encoding='utf-8') as f:
        f.write(content)
    print(f"\n  Baseline saved to tests/performance_baseline.md")


def main():
    print("\n" + "=" * 60)
    print("  FlowSync Load Test Runner")
    print("=" * 60)
    
    server_proc = None
    try:
        server_proc = start_server()
        
        print("[2/4] Running Locust...")
        run_locust()
        
        print("[3/4] Parsing results...")
        stats = parse_results()
        
        print("[4/4] Generating report...")
        print_report(stats)
        
        if stats:
            save_baseline(stats)
    
    except subprocess.TimeoutExpired:
        print("\n  ERROR: Load test timed out")
    except Exception as e:
        print(f"\n  ERROR: {e}")
    finally:
        if server_proc:
            server_proc.terminate()
            print("\n  Server stopped.")


if __name__ == "__main__":
    main()
