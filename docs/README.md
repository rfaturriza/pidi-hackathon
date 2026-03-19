# Sharia Stock Screener Chatbot

AI-powered Sharia compliance screening for Indonesian stocks using AAOIFI standards.

## Features (MVP - Phase 1 & 2)

### Phase 1: Single Stock Screening

- Screen individual stocks against Sharia compliance criteria
- Business activity validation (sector exclusions)
- Financial ratio calculations (AAOIFI standards)
- Income purification percentage
- OJK ISSI list validation

### Phase 2: AI-Powered Explanations & Portfolio Screening

- Claude AI-powered explanations for compliance decisions
- Natural language Q&A about screening results
- Portfolio screening (multiple stocks at once)
- Stock search functionality

## Tech Stack

- **Backend**: FastAPI (Python)
- **AI**: Anthropic Claude API
- **Data Sources**: yfinance, IDX API, OJK ISSI list
- **Cache**: Redis/PostgreSQL (optional)

## Installation

1. Clone the repository:

```bash
git clone <repo-url>
cd project
```

1. Create virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

1. Install dependencies:

```bash
pip install -r requirements.txt
```

1. Configure environment:

```bash
cp .env.example .env
# Edit .env with your API keys
```

1. Run the application:

```bash
uvicorn api.main:app --reload
```

1. Access API documentation:

```
http://localhost:8000/docs
```

## API Endpoints

### POST /screen/{ticker}

Screen a single stock for Sharia compliance.

### POST /screen/portfolio

Screen multiple stocks in a portfolio.

### GET /search

Search for Indonesian stocks by name or ticker.

### POST /ask

Ask questions about screening results (AI-powered).

## AAOIFI Compliance Criteria

1. **Business Activity**: Excluded sectors (alcohol, gambling, tobacco, conventional finance, pork, etc.)
2. **Financial Ratios**:
   - Total debt / Market cap < 33%
   - Interest-bearing securities / Market cap < 33%
   - Non-compliant revenue / Total revenue < 5%
3. **Purification**: Calculate purification percentage for non-compliant income

## Project Structure

```
project/
├── api/                    # FastAPI routes
├── core/                   # Core business logic
│   ├── screener/          # Screening algorithms
│   ├── data/              # Data fetchers
│   └── ai/                # AI integration
├── data/                  # Static data files
└── tests/                 # Unit tests
```

## License

MIT

## Deployment

See `DEPLOYMENT.md` for free serverless deployment steps (Vercel backend + frontend).
