# 🕌 Sharia Stock Screener MVP - Phase 1 & 2 Complete

## Project Overview

A comprehensive AI-powered Sharia compliance screening system for Indonesian stocks (IDX) based on AAOIFI standards. The MVP includes:

### ✅ Phase 1: Core Screening Functionality

- Single stock Sharia compliance screening
- Business activity validation (prohibited sectors)
- AAOIFI financial ratio calculations (4 key ratios)
- Income purification calculation
- OJK ISSI list validation
- Stock search functionality
- Result caching for performance

### ✅ Phase 2: AI Integration & Portfolio Screening

- Claude AI-powered explanations
- Natural language Q&A about compliance
- Portfolio screening (multiple stocks)
- AI-assisted decision explanations
- Contextual recommendations

---

## 📁 Project Structure

```
project/
├── api/
│   ├── main.py                      # FastAPI application
│   └── routes/
│       ├── screening.py             # Single stock screening
│       ├── portfolio.py             # Portfolio screening
│       ├── search.py                # Stock search & ISSI
│       └── ai.py                    # AI Q&A & explanations
│
├── core/
│   ├── screener/
│   │   ├── business_activity.py     # Business screening logic
│   │   ├── ratio_calculator.py      # AAOIFI ratio engine
│   │   ├── purification.py          # Income purification
│   │   └── result_builder.py        # Result compilation
│   │
│   ├── data/
│   │   ├── idx_fetcher.py           # yfinance integration
│   │   ├── ojk_validator.py         # OJK ISSI validation
│   │   └── cache.py                 # Caching layer
│   │
│   └── ai/
│       ├── claude_agent.py          # Claude AI integration
│       └── prompts.py               # System prompts
│
├── data/
│   ├── ojk_issi_list.json          # OJK Sharia stock list
│   ├── sector_exclusions.json       # Prohibited sectors
│   └── idx_sector_map.json          # IDX sector mapping
│
├── tests/
│   ├── test_business_activity.py
│   ├── test_ratio_calculator.py
│   └── test_purification.py
│
├── requirements.txt                 # Python dependencies
├── .env.example                     # Environment template
├── start.sh                         # Quick start script
├── examples.py                      # Usage examples
├── README.md                        # Project documentation
└── API_GUIDE.md                    # Comprehensive API guide
```

---

## 🚀 Quick Start

### 1. Setup Environment

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add ANTHROPIC_API_KEY
```

### 2. Run Tests

```bash
pytest tests/ -v
```

### 3. Start Server

```bash
# Quick start (automated)
./start.sh

# Or manual start
uvicorn api.main:app --reload
```

### 4. Access API

- **API Documentation**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

---

## 🔑 Key Features Implemented

### 1. Business Activity Screening

- ✅ Prohibited sector detection (banking, alcohol, tobacco, gambling, pork)
- ✅ Keyword-based business description analysis
- ✅ Compliance status: compliant/non-compliant/doubtful

### 2. AAOIFI Financial Ratios

- ✅ Debt ratio: Total Debt / Market Cap < 33%
- ✅ Liquid assets: (Cash + Securities) / Market Cap < 33%
- ✅ Receivables: Receivables / Assets < 45%
- ✅ Non-compliant income: Non-compliant / Revenue < 5%

### 3. Income Purification

- ✅ Automatic purification percentage calculation
- ✅ Dividend purification calculator
- ✅ Clear guidance on charitable donation amounts

### 4. OJK ISSI Integration

- ✅ Validation against official Sharia stock list
- ✅ ISSI list browsing
- ✅ Individual stock ISSI status check

### 5. AI Assistant (Claude)

- ✅ Explain screening results in natural language
- ✅ Answer questions about Sharia compliance
- ✅ Context-aware responses
- ✅ Educational content about Islamic finance

### 6. Portfolio Management

- ✅ Screen multiple stocks simultaneously
- ✅ Portfolio compliance summary
- ✅ Batch processing with error handling

### 7. Data & Performance

- ✅ yfinance integration for real-time data
- ✅ Multi-level caching (stock data, screening, search)
- ✅ Efficient data fetching
- ✅ Cache invalidation strategies

---

## 📊 API Endpoints

### Screening

- `POST /screen/{ticker}` - Screen single stock
- `GET /screen/{ticker}/quick` - Quick compliance check
- `POST /screen/portfolio` - Screen portfolio
- `POST /screen/portfolio/summary` - Portfolio summary

### Search

- `GET /search?q={query}` - Search stocks
- `GET /search/issi` - Browse OJK ISSI list
- `GET /search/issi/{ticker}` - Check ISSI status

### AI Assistant

- `POST /ask` - Ask Sharia compliance questions
- `POST /explain` - Explain screening results
- `GET /status` - Check AI availability

### System

- `GET /` - API information
- `GET /health` - Health check

---

## 🧪 Testing Coverage

### Unit Tests

- ✅ Business activity screening
- ✅ Financial ratio calculations
- ✅ Income purification logic
- ✅ Multiple compliance scenarios

### Test Scenarios

- ✅ Compliant stocks (passing all tests)
- ✅ Non-compliant stocks (failed ratios/sectors)
- ✅ Doubtful cases (require investigation)
- ✅ Insufficient data handling
- ✅ Purification calculations

---

## 🎯 AAOIFI Compliance

### Standards Implemented

**1. Business Activity Screen**

- Prohibited sectors identification
- Primary business analysis
- Revenue source verification

**2. Financial Ratios**

- All 4 AAOIFI standard ratios
- Proper threshold enforcement
- Clear pass/fail indicators

**3. Income Purification**

- Percentage calculation
- Dividend purification guidance
- Charity donation amounts

**4. Documentation**

- Clear explanations
- Islamic finance terminology
- Scholar consultation recommendations

---

## 📚 Data Sources

### Real-time Data

- **yfinance**: Stock prices, financials, company info
- **Manual fallback**: For missing data points

### Reference Data

- **OJK ISSI List**: Sample of 10 stocks (demo)
- **Sector Exclusions**: AAOIFI-based prohibited activities
- **IDX Sector Map**: Indonesian stock exchange sectors

### Note on Production

⚠️ For production use:

- Integrate official OJK API
- Use IDX official data feeds
- Implement real-time ISSI updates
- Add more comprehensive stock database

---

## 🔐 Security & Configuration

### Environment Variables

```env
ANTHROPIC_API_KEY=your_key_here  # Required for AI features
REDIS_HOST=localhost              # Optional for distributed cache
DATABASE_URL=postgresql://...     # Optional for persistence
```

### API Security Considerations

- ⚠️ Add authentication in production
- ⚠️ Implement rate limiting
- ⚠️ Use HTTPS in production
- ⚠️ Protect API keys

---

## 🎓 Educational Features

### Built-in Knowledge

- AAOIFI standards explanation
- Islamic finance principles
- Purification guidance
- Ratio interpretation

### AI Assistant Capabilities

- Answer questions about compliance
- Explain complex financial ratios
- Provide contextual recommendations
- Cite Islamic finance sources

---

## 📈 Performance

### Caching Strategy

- Stock data: 1 hour TTL
- Screening results: 30 minutes TTL
- Search results: 2 hours TTL

### Response Times (estimated)

- Cached screening: < 100ms
- Fresh screening: 2-5 seconds
- Portfolio (5 stocks): 10-20 seconds
- AI explanations: 3-8 seconds

---

## 🚧 Future Enhancements (Post-MVP)

### Phase 3 (Recommended)

- [ ] User authentication & portfolios
- [ ] Saved watchlists
- [ ] Email alerts for compliance changes
- [ ] Historical compliance tracking
- [ ] PDF report generation

### Phase 4 (Advanced)

- [ ] WebSocket real-time updates
- [ ] Advanced charting
- [ ] Social features (share screens)
- [ ] Mobile app
- [ ] Multi-language support (Arabic, Indonesian)

### Data Enhancements

- [ ] Official OJK API integration
- [ ] IDX real-time data feed
- [ ] Multiple Islamic scholar opinions
- [ ] Company news integration

---

## 🤝 Contributing

### Code Style

- Python: PEP 8
- Formatting: Black
- Type hints encouraged
- Docstrings for all functions

### Testing

- Write tests for new features
- Maintain >80% coverage
- Test edge cases

---

## ⚖️ Disclaimer

**Important Notes:**

1. **Not a Fatwa**: This tool provides automated screening based on AAOIFI standards but is NOT a formal Islamic ruling (fatwa).

2. **Consult Scholars**: For final investment decisions, especially large investments, consult qualified Islamic scholars.

3. **Data Accuracy**: Screening is based on publicly available data which may be incomplete or outdated.

4. **Continuous Monitoring**: Company activities and finances change - regular re-screening is advised.

5. **Different Opinions**: Islamic scholars may have varying interpretations. This tool follows AAOIFI standards but other valid methodologies exist.

6. **Due Diligence**: Investors should conduct their own research and due diligence.

---

## 📞 Support

For issues, questions, or contributions:

- Check API_GUIDE.md for detailed documentation
- Review examples.py for usage patterns
- Run tests to verify installation
- Consult AAOIFI standards for compliance details

---

## 📄 License

MIT License - Free for personal and commercial use

---

## 🙏 Acknowledgments

- **AAOIFI** - Sharia standards
- **OJK** - Indonesian stock oversight
- **IDX** - Indonesia Stock Exchange
- **Anthropic** - Claude AI
- **yfinance** - Stock data API

---

**Built with ❤️ for the Muslim investor community**

_May Allah bless all halal investments and guide us to what is lawful and good (halal wa tayyib)_
