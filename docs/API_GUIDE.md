# API Usage Guide

## Quick Start

### 1. Install Dependencies

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy example env file
cp .env.example .env

# Edit .env and add your Anthropic API key
# ANTHROPIC_API_KEY=your_key_here
```

### 3. Run the Server

```bash
# Quick start (runs tests and starts server)
./start.sh

# Or manually
uvicorn api.main:app --reload
```

### 4. Access API Documentation

Open your browser: `http://localhost:8000/docs`

---

## API Endpoints

### 1. Screen Single Stock

**Endpoint:** `POST /screen/{ticker}`

**Example:**

```bash
curl -X POST "http://localhost:8000/screen/TLKM"
```

**Response:**

```json
{
  "success": true,
  "data": {
    "ticker": "TLKM.JK",
    "company_name": "Telkom Indonesia Tbk",
    "compliance_decision": "compliant",
    "summary": "✓ Sharia Compliant - Passes all screening criteria.",
    "business_activity": {
      "status": "compliant",
      "summary": "Business activity appears Sharia-compliant"
    },
    "financial_ratios": {
      "status": "compliant",
      "ratios": {
        "debt_ratio": { "percentage": 28.5, "status": "pass" },
        "non_compliant_income_ratio": { "percentage": 2.3, "status": "pass" }
      }
    },
    "income_purification": {
      "requires_purification": true,
      "percentage": 2.3,
      "message": "Purification required: 2.30% of dividends must be donated to charity"
    }
  }
}
```

### 2. Quick Screen

**Endpoint:** `GET /screen/{ticker}/quick`

Returns only essential compliance information (faster response).

**Example:**

```bash
curl "http://localhost:8000/screen/BBCA/quick"
```

### 3. Screen Portfolio

**Endpoint:** `POST /screen/portfolio`

**Example:**

```bash
curl -X POST "http://localhost:8000/screen/portfolio" \
  -H "Content-Type: application/json" \
  -d '{
    "tickers": ["TLKM", "ASII", "UNVR", "ICBP"],
    "use_cache": true
  }'
```

**Response:**

```json
{
  "success": true,
  "total_stocks": 4,
  "compliant_count": 3,
  "non_compliant_count": 1,
  "doubtful_count": 0,
  "summary": {
    "compliance_rate": 75.0,
    "breakdown": {
      "compliant": 3,
      "non_compliant": 1,
      "doubtful": 0
    }
  },
  "results": [...]
}
```

### 4. Portfolio Summary

**Endpoint:** `POST /screen/portfolio/summary`

Returns simplified portfolio summary without detailed screening results.

### 5. Search Stocks

**Endpoint:** `GET /search?q={query}`

**Example:**

```bash
curl "http://localhost:8000/search?q=telkom&limit=5"
```

**Response:**

```json
{
  "success": true,
  "query": "telkom",
  "results": [
    {
      "ticker": "TLKM",
      "name": "Telkom Indonesia Tbk",
      "ticker_full": "TLKM.JK"
    }
  ],
  "count": 1
}
```

### 6. Get OJK ISSI List

**Endpoint:** `GET /search/issi?page=1&page_size=50`

Returns paginated list of OJK Sharia-compliant stocks.

### 7. Check ISSI Status

**Endpoint:** `GET /search/issi/{ticker}`

**Example:**

```bash
curl "http://localhost:8000/search/issi/TLKM"
```

### 8. Ask AI (Phase 2)

**Endpoint:** `POST /ask`

Ask questions about Sharia compliance.

**Example:**

```bash
curl -X POST "http://localhost:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is income purification and why is it required?",
    "ticker": "TLKM"
  }'
```

**Response:**

```json
{
  "success": true,
  "question": "What is income purification...",
  "answer": "Income purification is the process of...",
  "model": "claude-3-5-sonnet-20241022"
}
```

### 9. Explain Screening Result

**Endpoint:** `POST /explain`

Get AI explanation for a screening result.

**Example:**

```bash
curl -X POST "http://localhost:8000/explain" \
  -H "Content-Type: application/json" \
  -d '{
    "screening_result": {...},
    "specific_question": "Why does this stock require purification?"
  }'
```

### 10. Check AI Status

**Endpoint:** `GET /status`

Check if AI service is available.

---

## Python SDK Examples

### Screen a Stock

```python
import httpx
import asyncio

async def screen_stock(ticker: str):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"http://localhost:8000/screen/{ticker}"
        )
        return response.json()

result = asyncio.run(screen_stock("TLKM"))
print(result)
```

### Screen Portfolio

```python
import httpx

def screen_portfolio(tickers: list):
    response = httpx.post(
        "http://localhost:8000/screen/portfolio",
        json={"tickers": tickers}
    )
    return response.json()

portfolio = ["TLKM", "ASII", "UNVR", "ICBP", "KLBF"]
result = screen_portfolio(portfolio)

print(f"Compliance Rate: {result['summary']['compliance_rate']}%")
print(f"Compliant: {result['compliant_count']}")
print(f"Non-Compliant: {result['non_compliant_count']}")
```

### Ask AI

```python
import httpx

def ask_ai(question: str, ticker: str = None):
    response = httpx.post(
        "http://localhost:8000/ask",
        json={
            "question": question,
            "ticker": ticker
        }
    )
    return response.json()

result = ask_ai(
    "Explain the 33% debt threshold in AAOIFI standards",
    ticker="TLKM"
)
print(result['answer'])
```

---

## Understanding Screening Results

### Compliance Decisions

- **compliant**: Stock passes all Sharia compliance tests
- **non_compliant**: Stock fails business activity or financial ratio tests
- **doubtful**: Requires further investigation or scholar consultation
- **insufficient_data**: Unable to complete screening due to missing data

### Financial Ratios (AAOIFI Standards)

1. **Debt Ratio**: Total Debt / Market Cap < 33%
2. **Liquid Assets**: (Cash + Interest-bearing securities) / Market Cap < 33%
3. **Receivables**: Accounts Receivable / Total Assets < 45%
4. **Non-Compliant Income**: Non-compliant Income / Total Revenue < 5%

### Income Purification

When a company has some non-compliant income (≤ 5%), shareholders must purify their dividends by donating the proportionate amount to charity.

**Example:**

- Company has 3% non-compliant income
- You receive Rp 10,000,000 in dividends
- Purification amount: Rp 300,000 (3% × 10M)
- Amount to keep: Rp 9,700,000

---

## Testing

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_business_activity.py -v

# Run with coverage
pytest tests/ --cov=core --cov-report=html
```

---

## Common Issues

### 1. Stock Not Found

**Error:** `Stock XXXX not found`

**Solution:**

- Ensure ticker is valid IDX stock code
- Try with .JK suffix (e.g., "BBCA.JK")
- Use search endpoint to find correct ticker

### 2. AI Service Unavailable

**Error:** `AI service not available`

**Solution:**

- Check ANTHROPIC_API_KEY in .env file
- Get API key from https://console.anthropic.com/
- Verify API key is valid

### 3. Insufficient Data

**Decision:** `insufficient_data`

**Reason:** yfinance may not have complete financial data for some stocks

**Solution:**

- Try again later (data may be updated)
- Check company's latest financial reports
- Use manual calculation for missing ratios

---

## Rate Limits & Performance

### Caching

Results are cached by default:

- Stock data: 1 hour
- Screening results: 30 minutes
- Search results: 2 hours

To bypass cache: `use_cache=false` in request

### Rate Limits

- yfinance: ~2000 requests/hour
- Anthropic Claude: Depends on your plan
- No rate limits on API itself

### Best Practices

1. Use portfolio screening for multiple stocks
2. Enable caching for repeated queries
3. Use quick screen endpoint for simple checks
4. Batch AI questions when possible

---

## Production Deployment

### Environment Variables

```env
API_HOST=0.0.0.0
API_PORT=8000
ANTHROPIC_API_KEY=sk-ant-xxx
REDIS_HOST=redis-server
DATABASE_URL=postgresql://user:pass@db/sharia_screener
```

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Scaling Considerations

- Use Redis for distributed caching
- PostgreSQL for persistent storage
- Consider rate limiting middleware
- Monitor yfinance API usage
- Cache OJK ISSI list in database

---

## Support & Resources

- **AAOIFI Standards**: https://aaoifi.com/
- **OJK**: https://www.ojk.go.id/
- **IDX**: https://www.idx.co.id/
- **yfinance**: https://github.com/ranaroussi/yfinance
- **Anthropic Claude**: https://www.anthropic.com/

---

## License

MIT License - See LICENSE file for details
