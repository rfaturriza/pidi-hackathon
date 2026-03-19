# System Architecture

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Client / User                            │
│                    (Browser, Mobile App, API Client)             │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTP/REST
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│                      FastAPI Application                         │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │  API Routes                                               │  │
│  │  • /screen/{ticker}     - Single stock screening          │  │
│  │  • /screen/portfolio    - Portfolio screening             │  │
│  │  • /search              - Stock search                    │  │
│  │  • /ask                 - AI Q&A                          │  │
│  └───────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│                      Core Business Logic                         │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────┐  │
│  │   Screener       │  │   Data Layer     │  │  AI Agent    │  │
│  │                  │  │                  │  │              │  │
│  │ • Business       │  │ • IDX Fetcher    │  │ • Claude     │  │
│  │   Activity       │  │ • OJK Validator  │  │   API        │  │
│  │ • Ratio Calc     │  │ • Cache Manager  │  │ • Prompts    │  │
│  │ • Purification   │  │                  │  │ • Q&A        │  │
│  │ • Result Builder │  │                  │  │              │  │
│  └──────────────────┘  └──────────────────┘  └──────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│                      External Services                           │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────────┐    │
│  │  yfinance    │  │  OJK ISSI    │  │  Anthropic Claude  │    │
│  │  (Yahoo)     │  │  Data        │  │  API               │    │
│  └──────────────┘  └──────────────┘  └────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow - Stock Screening

```
1. User Request
   │
   ├─→ POST /screen/TLKM
   │
2. API Layer (screening.py)
   │
   ├─→ Check Cache
   │   └─→ If found: return cached result
   │
3. Data Fetching (idx_fetcher.py)
   │
   ├─→ yfinance: Get stock data
   │   ├─→ Company info (sector, industry)
   │   ├─→ Financial statements
   │   └─→ Market data
   │
4. Screening Pipeline
   │
   ├─→ Business Activity Check (business_activity.py)
   │   ├─→ Check prohibited sectors
   │   ├─→ Analyze business description
   │   └─→ Status: compliant/non-compliant/doubtful
   │
   ├─→ Financial Ratios (ratio_calculator.py)
   │   ├─→ Debt ratio < 33%
   │   ├─→ Liquid assets < 33%
   │   ├─→ Receivables < 45%
   │   ├─→ Non-compliant income < 5%
   │   └─→ Status: pass/fail
   │
   ├─→ Income Purification (purification.py)
   │   ├─→ Calculate non-compliant %
   │   └─→ Purification guidance
   │
   └─→ OJK Validation (ojk_validator.py)
       ├─→ Check ISSI list
       └─→ Status: listed/not listed
   │
5. Result Building (result_builder.py)
   │
   ├─→ Combine all checks
   ├─→ Make final decision
   ├─→ Generate recommendations
   └─→ Create structured response
   │
6. Cache & Return
   │
   ├─→ Store in cache
   └─→ Return to client
```

## AI Integration Flow

```
1. User asks question
   │
   ├─→ POST /ask
   │   {
   │     "question": "Why is this stock compliant?",
   │     "ticker": "TLKM"
   │   }
   │
2. AI Route (ai.py)
   │
   ├─→ Load screening result (if ticker provided)
   │
3. Claude Agent (claude_agent.py)
   │
   ├─→ Build context from screening result
   ├─→ Add system prompt (Islamic finance expert)
   ├─→ Call Anthropic Claude API
   │
4. Claude API
   │
   ├─→ Process question with context
   ├─→ Generate explanation
   │   • Why compliant/non-compliant
   │   • AAOIFI standards explanation
   │   • Islamic finance principles
   │   • Actionable recommendations
   │
5. Return Response
   │
   └─→ Natural language explanation
```

## Component Interactions

```
┌─────────────────────────────────────────────────────────────┐
│                    screening.py                             │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  screen_stock(ticker)                                │  │
│  │    1. fetch_stock_data()        [idx_fetcher]       │  │
│  │    2. screen_business_activity() [business_activity]│  │
│  │    3. calculate_ratios()        [ratio_calculator]  │  │
│  │    4. calculate_purification()  [purification]      │  │
│  │    5. validate_issi()           [ojk_validator]     │  │
│  │    6. build_result()            [result_builder]    │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## Caching Strategy

```
┌────────────────────────────────────────────┐
│         Cache Manager (cache.py)           │
│                                            │
│  ┌────────────────────────────────────┐   │
│  │  Stock Data Cache (1h TTL)         │   │
│  │  Key: "stock_data:TICKER"          │   │
│  │  Value: Company info + financials  │   │
│  └────────────────────────────────────┘   │
│                                            │
│  ┌────────────────────────────────────┐   │
│  │  Screening Cache (30m TTL)         │   │
│  │  Key: "screening:TICKER"           │   │
│  │  Value: Full screening result      │   │
│  └────────────────────────────────────┘   │
│                                            │
│  ┌────────────────────────────────────┐   │
│  │  Search Cache (2h TTL)             │   │
│  │  Key: "search:QUERY"               │   │
│  │  Value: Search results             │   │
│  └────────────────────────────────────┘   │
└────────────────────────────────────────────┘
```

## Decision Tree - Compliance Determination

```
Start: Screen Stock
    │
    ├─→ Business Activity Check
    │   ├─→ Prohibited Sector? ──YES──→ NON-COMPLIANT ✗
    │   └─→ NO ↓
    │
    ├─→ Financial Ratios
    │   ├─→ Debt > 33%? ──YES──→ NON-COMPLIANT ✗
    │   ├─→ Liquid Assets > 33%? ──YES──→ NON-COMPLIANT ✗
    │   ├─→ Receivables > 45%? ──YES──→ NON-COMPLIANT ✗
    │   ├─→ Non-compliant income > 5%? ──YES──→ NON-COMPLIANT ✗
    │   └─→ All PASS ↓
    │
    ├─→ Additional Checks
    │   ├─→ Business doubtful? ──YES──→ DOUBTFUL ⚠
    │   ├─→ Not in OJK ISSI? ──YES──→ DOUBTFUL ⚠
    │   ├─→ Missing data? ──YES──→ INSUFFICIENT DATA ⚠
    │   └─→ All OK ↓
    │
    └─→ COMPLIANT ✓
        └─→ Calculate purification if needed
```

## Error Handling

```
┌─────────────────────────────────────────────────┐
│         Error Handling Flow                     │
│                                                 │
│  Request → API Route                            │
│     │                                           │
│     ├─→ Try: Process request                   │
│     │   │                                       │
│     │   ├─→ Success → Return result            │
│     │   │                                       │
│     │   └─→ Exception:                         │
│     │       ├─→ Stock not found (404)          │
│     │       ├─→ Invalid input (400)            │
│     │       ├─→ AI service error (503)         │
│     │       └─→ Internal error (500)           │
│     │                                           │
│     └─→ Log error + Return structured response │
└─────────────────────────────────────────────────┘
```

## Scalability Considerations

```
Current (MVP):
- In-memory cache
- Direct yfinance calls
- Single instance

Future (Production):
┌─────────────────────────────────────────┐
│  Load Balancer                          │
│     │                                   │
│     ├─→ API Instance 1 ┐               │
│     ├─→ API Instance 2 ├─→ Redis Cache │
│     └─→ API Instance N ┘               │
│              │                          │
│              ├─→ PostgreSQL DB          │
│              └─→ Message Queue          │
└─────────────────────────────────────────┘
```

## Technology Stack Summary

| Layer             | Technology         | Purpose                  |
| ----------------- | ------------------ | ------------------------ |
| **API Framework** | FastAPI            | REST API, async support  |
| **AI**            | Claude (Anthropic) | Natural language Q&A     |
| **Data Source**   | yfinance           | Stock market data        |
| **Caching**       | In-memory (MVP)    | Performance optimization |
| **Testing**       | pytest             | Unit & integration tests |
| **Async**         | asyncio            | Concurrent operations    |
| **Validation**    | Pydantic           | Request/response models  |

## Performance Metrics (Estimated)

| Operation      | Cold (no cache) | Warm (cached) |
| -------------- | --------------- | ------------- |
| Single screen  | 2-5 sec         | < 100 ms      |
| Portfolio (5)  | 10-20 sec       | < 500 ms      |
| Search         | 100-500 ms      | < 50 ms       |
| AI explanation | 3-8 sec         | N/A           |
| ISSI check     | < 10 ms         | < 5 ms        |
