# HVAC Procurement Agent

> AI-powered multi-vendor HVAC parts lookup with interchangeability analysis

---

## Problem Statement

HVAC procurement is fragmented across dozens of vendors, with inconsistent part numbering across OEM and aftermarket suppliers. A technician searching for `HH18HA499` (a Carrier control board) may find it under different SKUs, at wildly different prices, with varying stock levels — or may need a compatible aftermarket replacement entirely. This tool unifies that search across multiple vendors, scores each result for match quality, and uses AI only where deterministic rules are insufficient.

---

## Architecture

### Current Implementation

```
User Input (part number + optional manufacturer)
         │
         ▼
   Normalize part number          ← AI-assisted (Groq Llama)
         │
         ▼
   Fan out to vendors             ← Concurrent threads
   ┌────────────┬────────────┬────────────┐
   │  Grainger  │SupplyHouse │  Ferguson  │  (pluggable adapters)
   └────────────┴────────────┴────────────┘
         │
         ▼
   Aggregate + deduplicate        ← Deterministic, partial failures tolerated
         │
         ▼
   OEM exact match check          ← Deterministic (normalized string match)
         │
         ▼
   AI interchangeability          ← Groq Llama (non-exact matches only)
         │
         ▼
   Confidence scoring             ← Deterministic rules + AI signal
         │
         ▼
   Rank vendors                   ← Sort by confidence → price → availability
         │
         ▼
   Structured JSON response
         │
         ▼
   Streamlit UI
```

### Future-State Architecture (with n8n Orchestration Layer)

```
   Streamlit UI  ──────────────────────────────────────────────────────┐
         │                                                              │
         ▼                                                              ▼
   FastAPI /lookup                                             n8n Orchestration
         │                                                              │
         ▼                                              ┌───────────────┼───────────────┐
   [Retrieval & Reasoning Engine]                       │               │               │
   Vendor scraping                                 Slack alerts   Google Sheets    Email/ERP
   Interchangeability AI                           (real-time)    (price log)     (approvals)
   Confidence scoring                                   │               │               │
   Ranked results                                  Scheduled      Watchlist       Approval
                                                   monitoring     tracking        routing
```

I saw n8n as an excellent orchestration layer for this system, but considered it a second-order concern for this exercise. My focus was on solving the core procurement problem first: reliably retrieving vendor data, identifying exact and interchangeable parts, and ranking results with explainable confidence scores. Given another week, n8n would be my preferred approach for alerts, scheduled monitoring, approval workflows, and downstream integrations. The retrieval and reasoning engine stays focused on part matching; n8n handles everything operational around it.

---

## Technology Choices

| Component | Technology | Reason |
|---|---|---|
| Backend API | FastAPI | Async-ready, typed, minimal overhead |
| Scraping | requests + BeautifulSoup | Lightweight, no headless browser needed |
| Concurrency | ThreadPoolExecutor | I/O-bound vendor calls; avoids asyncio complexity |
| Retries | tenacity | Declarative retry logic, exponential backoff |
| AI | Groq API (Llama 3 8B) | Free tier, fast inference, no local GPU required |
| Frontend | Streamlit | Simple, fast to build, meets brief |
| Validation | Pydantic | Schema enforcement on API boundary |

---

## AI Usage Philosophy

> "I intentionally used deterministic orchestration with selective AI-assisted reasoning instead of a fully autonomous agent architecture because procurement workflows prioritize reliability, explainability, and structured outputs over open-ended autonomous behavior."

AI is used in exactly two places:

1. **Part number normalization** — stripping formatting variants, inferring manufacturer from context. This is ambiguous and benefits from language model reasoning.
2. **Interchangeability analysis** — determining whether a candidate part with a different SKU is a safe replacement. This requires domain knowledge that would be brittle to encode as rules.

Everything else — HTTP requests, scraping, price comparison, ranking, error handling — is fully deterministic. This means the system is debuggable, testable, and predictable even when the AI calls fail.

---

## Confidence Scoring

| Match Type | Score | Logic |
|---|---|---|
| OEM Exact Match | 0.95–0.99 | Normalized part numbers match exactly |
| Manufacturer Match | 0.70–0.80 | Same brand, description overlap |
| AI Compatible | 0.50–0.85 | Groq returns interchangeable=true with confidence |
| Possible Match | 0.40–0.50 | Partial match, AI returned interchangeable=false |

Scores are combined: deterministic baseline + AI signal capped at the baseline if AI disagrees.

---

## Reliability Considerations

- **Vendor failure isolation**: each vendor runs in its own thread with `_safe_search`. A vendor raising an exception contributes zero results, not a crash.
- **Timeouts**: all HTTP calls have explicit timeouts (10s per request). ThreadPoolExecutor futures have a 15s timeout.
- **Retries**: `tenacity` retries failed requests up to 2 times with exponential backoff.
- **Partial results**: the API always returns whatever results were gathered, plus a `vendor_errors` list.
- **AI failure graceful degradation**: if Groq is unavailable, normalization falls back to the raw input, and interchangeability defaults to `false` with a low confidence score.
- **Schema enforcement**: Pydantic validates input; missing fields return 422 with a clear message.

---

## Tradeoffs

| Decision | Chosen | Alternative | Why |
|---|---|---|---|
| Scraping vs API | Scraping (with retry) | Paid vendor APIs | Free tier; real APIs cost money and require agreements |
| Sync threads vs asyncio | ThreadPoolExecutor | httpx async | Simpler code; I/O-bound tasks don't need full async |
| Groq Llama 3 8B vs GPT-4 | Groq free tier | OpenAI | No cost; sufficient for JSON extraction tasks |
| Streamlit vs React | Streamlit | Custom frontend | Assignment says "simple UI is great" |
| Single agent vs multi-agent | Single orchestrator | LangGraph / CrewAI | Reliability >> complexity; no need for autonomy |

---

## Future Improvements

### What I'd Build Next Week — n8n Orchestration Layer

In a production environment, I would introduce n8n as an orchestration layer sitting alongside the FastAPI backend. This keeps the retrieval and reasoning engine focused on what it does well — part matching, vendor analysis, and confidence scoring — while delegating operational workflows to a purpose-built tool.

Concrete n8n workflows I would build:

- **Scheduled price monitoring** — nightly cron reads a watchlist from Google Sheets, calls `/lookup` for each part, detects price drops or back-in-stock events, and fires Slack/email alerts
- **Procurement approval routing** — when a lookup returns a result above a cost threshold, n8n routes an approval request to a manager via Slack before a PO is raised
- **Inventory alerts** — webhook-triggered notifications when a previously out-of-stock OEM part becomes available
- **Google Sheets price log** — every lookup automatically appended to a shared sheet for historical tracking and trend analysis
- **ERP/CRM integration** — push confirmed part selections into downstream systems (QuickBooks, Salesforce, etc.) without touching the core Python codebase

The key architectural benefit: the FastAPI backend exposes a clean `/lookup` endpoint, and n8n consumes it like any other API. Adding new workflow automations requires zero changes to the Python code.

### Other Improvements

- **Vendor API integrations** — replace scraping with official APIs (Grainger has one) for reliability
- **Part number cross-reference database** — a lightweight SQLite table of known equivalent SKUs
- **Caching** — Redis or disk cache for part number lookups (HVAC part prices change weekly, not hourly)
- **Manufacturer page scraping** — add Carrier, Trane, Lennox direct pages
- **Confidence calibration** — collect feedback loop on whether AI interchangeability calls were correct
- **CAPTCHA handling** — Playwright fallback for JavaScript-rendered pages

---

## Setup Instructions

```bash
# 1. Clone and install
git clone <repo>
cd hvac-procurement-agent
pip install -r requirements.txt

# 2. Configure environment
cp .env.example .env
# Add your GROQ_API_KEY to .env

# 3. Start backend
uvicorn backend.main:app --reload --port 8000

# 4. Start frontend (separate terminal)
streamlit run frontend/app.py
```

---

## Example Output

```json
{
  "part_number": "HH18HA499",
  "manufacturer": "Carrier",
  "normalization": "Stripped trailing space, confirmed Carrier part",
  "vendor_errors": [],
  "matches": [
    {
      "vendor": "Grainger",
      "part_number": "HH18HA499",
      "description": "Carrier OEM Control Board",
      "match_type": "OEM Exact Match",
      "price": "$118.00",
      "availability": "In Stock",
      "confidence": 0.98,
      "confidence_reason": "Part numbers match exactly",
      "url": "https://www.grainger.com/..."
    },
    {
      "vendor": "SupplyHouse",
      "part_number": "ICM123",
      "description": "ICM Compatible Replacement Board for Carrier HH18HA499",
      "match_type": "Compatible Replacement",
      "price": "$94.00",
      "availability": "In Stock",
      "confidence": 0.87,
      "confidence_reason": "Same electrical specs and form factor confirmed by AI analysis",
      "url": "https://www.supplyhouse.com/..."
    }
  ],
  "best_price_vendor": "SupplyHouse",
  "best_price": "$94.00",
  "best_oem_vendor": "Grainger"
}
```

---

## Interview Talking Points

1. **Why not LangGraph/AutoGPT?** Procurement needs determinism. A technician ordering a wrong part costs real money. Every decision in this pipeline is auditable and testable.

2. **How does the vendor abstraction layer work?** Each vendor implements `VendorAdapter.search()`. Adding a new vendor is a single file — no changes to the orchestrator.

3. **What happens when Groq is down?** Normalization falls back to raw input. Interchangeability defaults to `false`. The system returns partial results with a warning, never an unhandled exception.

4. **How is confidence scored?** It's a tiered deterministic ruleset — exact part number match scores highest, manufacturer match is mid-tier, AI-inferred compatible parts are lower. AI can raise a score but can't override a deterministic exact match.

5. **Why threads instead of async?** The vendor calls are I/O-bound HTTP requests. `ThreadPoolExecutor` gives concurrency without the complexity of async/await, and Streamlit's execution model plays nicer with sync code.

6. **What would you do next?** Swap scraping for official vendor APIs to eliminate fragility. Add a SQLite cross-reference table for known equivalent parts. Cache results with a 1-hour TTL. And introduce n8n as an orchestration layer — I deliberately kept it out of this submission to stay focused on the core problem, but in a real deployment it's exactly the right tool for alerts, scheduled monitoring, approval routing, and ERP integrations. The `/lookup` endpoint is already a clean API contract that n8n can consume without any changes to the Python codebase.
