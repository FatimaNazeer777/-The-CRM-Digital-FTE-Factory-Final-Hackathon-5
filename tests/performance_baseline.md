# FlowSync Customer Success FTE - Performance Baseline

## Test Configuration
- Date: 2026-03-01 21:34
- Users: 10 concurrent
- Duration: 30s
- Spawn Rate: 2 users/sec
- Environment: Development (Gemini free tier, local DB)

## Results

| Metric | Actual | Target | Status |
|--------|--------|--------|--------|
| Requests/sec | 2.2 | >= 5 | FAIL |
| Avg Response | 2216ms | < 5000ms | PASS |
| P95 Response | 5100ms | < 10000ms | PASS |
| Failure Rate | 0.0% | < 5% | PASS |
| Total Requests | 63 | - | - |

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
