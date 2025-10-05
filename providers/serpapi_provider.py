# providers/serpapi_provider.py
import os, urllib.parse
from typing import List, Dict, Any
import httpx
from agents.schemas import ParsedQuery, ExtractedProduct

def _make_query(parsed: ParsedQuery) -> str:
    parts = [parsed.product_keyword or ""]
    parts += (parsed.must_have or [])
    parts += (parsed.brands or [])
    q = " ".join([p for p in parts if p]).strip()
    return urllib.parse.quote_plus(q or "product")

def _num(x):
    try: return float(x)
    except Exception: return None

def _parse_item(it: Dict[str, Any]) -> ExtractedProduct:
    title = it.get("title")
    url = it.get("link") or it.get("product_link")
    price = _num(it.get("extracted_price"))
    rating = _num(it.get("rating"))
    reviews = it.get("reviews")
    try:
        reviews = int(reviews) if reviews is not None else None
    except Exception:
        reviews = None
    return ExtractedProduct(
        title=title or "",
        price=price,
        rating=rating,
        reviews_count=reviews,
        url=url or "",
        image=it.get("thumbnail"),
        source=(it.get("source") or "google_shopping"),
        raw=it,
    )

def search_google_shopping(parsed: ParsedQuery) -> List[ExtractedProduct]:
    SERPAPI_KEY = os.getenv("SERPAPI_KEY")  # <-- fetch at call time
    if not SERPAPI_KEY:
        print("WARN: SERPAPI_KEY missing – skipping SerpAPI provider.")
        return []
    q = _make_query(parsed)
    params = {
        "engine": "google_shopping",
        "q": q,
        "api_key": SERPAPI_KEY,
        "gl": "in",
        "hl": "en",
        "location": "India",
    }
    url = "https://serpapi.com/search"
    try:
        with httpx.Client(timeout=30) as client:
            r = client.get(url, params=params)
            data = r.json()
    except Exception as e:
        print(f"WARN: SerpAPI request failed: {e}")
        return []
    if isinstance(data, dict) and data.get("error"):
        print(f"WARN: SerpAPI error: {data.get('error')}")
        return []
    items = (data or {}).get("shopping_results") or []
    if not items:
        print("INFO: SerpAPI returned 0 shopping_results.")
    out = [_parse_item(it) for it in items if it.get("title") and it.get("link")]
    print(f"INFO: SerpAPI items: {len(out)}")
    return out
