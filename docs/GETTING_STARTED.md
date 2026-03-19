# 🚀 GETTING STARTED - Sharia Stock Screener

## ⚡ Fastest Way to Start

```bash
cd /Users/rfaturriza/Documents/PIDI/project
./start.sh
```

That's it! The script will:

1. ✅ Create virtual environment
2. ✅ Install all dependencies
3. ✅ Setup configuration
4. ✅ Run tests
5. ✅ Start the server

Then open: **http://localhost:8000/docs**

---

## 📋 What You Need

### Required

- Python 3.9 or higher
- Internet connection (for stock data)

### Optional (for AI features)

- Anthropic API Key (get free at https://console.anthropic.com/)

---

## 🎯 Quick Test

### 1. Screen a Stock

```bash
curl -X POST "http://localhost:8000/screen/TLKM"
```

### 2. Search Stocks

```bash
curl "http://localhost:8000/search?q=telkom"
```

### 3. Screen Portfolio

```bash
curl -X POST "http://localhost:8000/screen/portfolio" \
  -H "Content-Type: application/json" \
  -d '{"tickers": ["TLKM", "ASII", "UNVR"]}'
```

### 4. Ask AI (requires API key)

```bash
curl -X POST "http://localhost:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is income purification?"}'
```

---

## 📚 Documentation

| Document                                 | Purpose                    |
| ---------------------------------------- | -------------------------- |
| [README.md](README.md)                   | Project overview           |
| [API_GUIDE.md](API_GUIDE.md)             | Complete API documentation |
| [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) | Feature summary & roadmap  |
| [ARCHITECTURE.md](ARCHITECTURE.md)       | System design & flow       |
| [examples.py](examples.py)               | Python code examples       |

---

## 🧪 Run Tests

```bash
# Quick test
./run_tests.sh

# Or manual
pytest tests/ -v
```

---

## 🔧 Configuration

Edit `.env` file:

```env
# Required for AI features
ANTHROPIC_API_KEY=sk-ant-your-key-here

# Optional
REDIS_HOST=localhost
DATABASE_URL=postgresql://...
```

---

## 📊 Example Output

### Single Stock Screening

```json
{
  "ticker": "TLKM.JK",
  "company_name": "Telkom Indonesia Tbk",
  "compliance_decision": "compliant",
  "summary": "✓ Sharia Compliant - Passes all screening criteria. Requires 2.30% dividend purification.",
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
    "percentage": 2.3
  }
}
```

---

## 🎓 Understanding Results

### Compliance Decisions

- **✅ compliant** - Safe to invest
- **❌ non_compliant** - Avoid investing
- **⚠️ doubtful** - Requires scholar consultation
- **⚠️ insufficient_data** - Need more data

### AAOIFI Thresholds

- Debt ratio < 33%
- Liquid assets < 33%
- Receivables < 45%
- Non-compliant income < 5%

### Purification

If non-compliant income is ≤ 5%, you can invest but must donate the proportionate percentage of dividends to charity.

**Example:**

- Stock has 3% non-compliant income
- You receive Rp 1,000,000 dividend
- Donate Rp 30,000 (3%) to charity
- Keep Rp 970,000

---

## 🌟 Key Features Demo

### 1. Business Activity Screening

Automatically detects prohibited sectors:

- ❌ Conventional banking
- ❌ Alcohol production
- ❌ Tobacco
- ❌ Gambling
- ❌ Pork products
- ✅ Telecommunications (allowed)
- ✅ Technology (allowed)
- ✅ Healthcare (allowed)

### 2. Financial Ratio Analysis

Checks 4 AAOIFI ratios with clear pass/fail status

### 3. OJK ISSI Validation

Cross-references with official Indonesian Sharia stock list

### 4. AI Explanations

Ask questions like:

- "Why is this stock compliant?"
- "What is the 33% debt threshold?"
- "How do I calculate purification?"

---

## 🐛 Troubleshooting

### Stock Not Found

```
Error: Stock XXXX not found
```

**Fix:** Use correct IDX ticker or add .JK suffix (e.g., BBCA.JK)

### AI Not Working

```
Error: AI service not available
```

**Fix:** Add ANTHROPIC_API_KEY to .env file

### Tests Failing

```bash
# Check Python version
python --version  # Should be 3.9+

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

---

## 📞 Need Help?

1. Check [API_GUIDE.md](API_GUIDE.md) for detailed documentation
2. Review [examples.py](examples.py) for code samples
3. Check API docs at http://localhost:8000/docs
4. Run tests to verify installation: `./run_tests.sh`

---

## ⚠️ Important Disclaimer

**This tool provides automated screening but is NOT a formal Islamic ruling (fatwa).**

- Consult qualified Islamic scholars for final investment decisions
- Screening is based on publicly available data which may be incomplete
- Different scholars may have varying interpretations
- Regular re-screening is advised as company activities change

---

## 🎯 Next Steps

1. ✅ Get the server running
2. ✅ Try the example API calls above
3. ✅ Explore API docs at /docs
4. ✅ Run examples.py for Python integration
5. ✅ Read API_GUIDE.md for advanced usage
6. ✅ Get Anthropic API key for AI features

---

## 📈 Production Checklist

Before deploying to production:

- [ ] Add authentication/authorization
- [ ] Implement rate limiting
- [ ] Use HTTPS
- [ ] Set up proper Redis/PostgreSQL
- [ ] Configure logging
- [ ] Add monitoring
- [ ] Secure API keys
- [ ] Update OJK ISSI list regularly

---

**Built with ❤️ for the Muslim investor community**

_May Allah bless all halal investments - Barakallahu fiikum_ 🤲
