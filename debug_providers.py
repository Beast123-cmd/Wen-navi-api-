import os, json
from pathlib import Path
from dotenv import load_dotenv
import httpx

load_dotenv(dotenv_path=Path(".env"))
rf = os.getenv("RAINFOREST_API_KEY")
sp = os.getenv("SERPAPI_KEY")
print("RAINFOREST_API_KEY loaded?", bool(rf))
print("SERPAPI_KEY loaded?       ", bool(sp))

# Test Rainforest (amazon.in)
if rf:
    try:
        url = "https://api.rainforestapi.com/request"
        params = {"api_key": rf, "type": "search", "amazon_domain": "amazon.in", "search_term": "true wireless earbuds"}
        data = httpx.get(url, params=params, timeout=30).json()
        results = (data or {}).get("search_results") or []
        print("Rainforest returned items:", len(results))
        if results:
            print("Sample:", results[0].get("title"))
    except Exception as e:
        print("Rainforest error:", e)

# Test SerpAPI (Google Shopping)
if sp:
    try:
        url = "https://serpapi.com/search"
        params = {"engine": "google_shopping", "q": "true wireless earbuds", "gl": "in", "hl": "en", "location": "India", "api_key": sp}
        data = httpx.get(url, params=params, timeout=30).json()
        items = (data or {}).get("shopping_results") or []
        print("SerpAPI returned items:", len(items))
        if items:
            print("Sample:", items[0].get("title"))
    except Exception as e:
        print("SerpAPI error:", e)
