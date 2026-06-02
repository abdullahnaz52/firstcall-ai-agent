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
   Normalize part number          ← AI-assisted (Groq Llama )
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
Test Case Examples 
Part 1 — Clean Exact Tests (no spaces, correct format)
#	Part Number	Manufacturer
1	HH18HA499	Carrier
2	DP3075C5015	Honeywell
3	DP2030A1004	Honeywell
4	HK06WC079	Carrier
5	CES0130074-01	Carrier
6	47-102685-03	Rheem
7	B1370738	Goodman
8	024-25103-000	York
9	LH33WP003A	Carrier
10	50A55-743	White-Rodgers

Part 2 — AI Normalization Tests (messy input, tests AI cleaning)
#	Part Number	Manufacturer	What AI Should Fix
11	hh18ha499	carrier	Uppercase both
12	HH 18 HA 499	Carrier	Remove spaces
13	HH-18-HA-499	Carrier	Remove extra dashes
14	Carrier HH18HA499	(leave blank)	Split brand from part number
15	hk0 6wc 079	carrier	Uppercase + remove spaces
16	dp 3075 c5015	honeywell	Uppercase + remove spaces
17	ces0130074/01	Carrier	Fix slash to dash
18	47 102685 03	rheem	Uppercase + remove spaces
19	b 1370738	goodman	Uppercase + remove space
20	50a55 743	white-rodgers	Uppercase + remove space

Part 3 — Interchangeability Tests (should trigger AI compatible replacement analysis)
#	Part Number	Manufacturer	What to Look For
21	024-25103-000	York	HSI-101 universal igniter — AI explains compatibility
22	DP3075C5015	Honeywell	AMP-2P3075-208 aftermarket — AI explains same specs
23	HH18HA499	Carrier	PS-HH18HA499-AF aftermarket — AI explains R-410A match
24	47-102685-03	Rheem	ICM2807 replacement — AI explains IFC board compatibility
25	B1370738	Goodman	PCBBF132S aftermarket — AI explains circuit board match

Part 4 — Out of Stock Tests (tests graceful degradation)
#	Part Number	Manufacturer	Who is Out of Stock
26	LH33WP003A	Carrier	SupplyHouse OOS — Ferguson should win best price
27	47-102685-03	Rheem	Grainger OOS — SupplyHouse should win
28	CES0130074-01	Carrier	Ferguson OOS — SupplyHouse should win

Part 5 — No Manufacturer Tests (tests AI inferring manufacturer)
#	Part Number	Manufacturer	What Should Happen
29	HH18HA499	(leave blank)	AI infers Carrier from part number
30	B1370738	(leave blank)	AI infers Goodman/Amana
31	50A55-743	(leave blank)	AI infers White-Rodgers
32	47-102685-03	(leave blank)	AI infers Rheem/Ruud

Part 6 — Edge Cases (tests error handling)
#	Part Number	Manufacturer	What Should Happen
33	INVALIDPART123	(leave blank)	No results — warning message shown
34	HH18HA499 	Carrier	Strips whitespace — still finds results
35	HH18HA499	Wrong Brand	Still finds part — manufacturer mismatch noted
