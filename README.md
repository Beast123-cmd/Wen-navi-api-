# AI Shopping Agent (API-based, No Scraping)

This is a **clean, standalone** version of the shopping agent that avoids Playwright/Selenium.
It fetches structured product data from **Google Shopping (via SerpAPI)** and **Amazon.in (via Rainforest API)**,
then ranks products and prints a comparison + summary.

## Features
- Robust natural language parsing (price ranges, site directives like *only on flipkart*, features like *ANC*, *120Hz*).
- Providers:
  - **SerpAPI** (Google Shopping) — broad coverage across Indian retailers.
  - **Rainforest API** — reliable Amazon.in search (title, price, rating, reviews, links).
- Ranking factors: rating, reviews, price-fit (vs. your max/band), optional brand bonus.
- Output: parsed JSON, ranked list, comparison table (JSON), summary.

## Quickstart

```bash
# 1) Create and activate a venv (recommended)
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 2) Install dependencies
pip install -r requirements.txt

# 3) Set your API keys
cp .env.example .env
# edit .env and fill SERPAPI_KEY and RAINFOREST_API_KEY

# 4) Run
python run.py
# then type: true wireless earbuds under 5k with ANC low latency
```

> If you only have one key for now (e.g., just SerpAPI), it will still work; the agent aggregates whichever providers are available.

## Environment Variables
- `SERPAPI_KEY` — your SerpAPI key (for Google Shopping).
- `RAINFOREST_API_KEY` — your Rainforest API key (for Amazon.in).
- *(optional)* `BRAND_BONUS` — add a small positive bonus (default: 0.05) if product title contains a desired brand.
- *(optional)* `TOP_N` — how many products to return (default: 5).

## Example Queries
- `true wireless earbuds under 5k with ANC low latency`
- `smartphone between 15000 and 22000 with AMOLED 120Hz only on flipkart`
- `laptop under 70k with 16GB RAM brands Asus Lenovo on amazon`

## Notes
- This project **does not** perform scraping. It calls official/third-party APIs that return JSON.
- If you want to add more providers (eBay, Flipkart affiliate feeds, etc.), drop a new provider in `providers/` and update `extractor_agent.py`.
