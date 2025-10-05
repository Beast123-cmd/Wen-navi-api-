# providers/rainforest_provider.py
import os
from typing import List, Dict, Any
import httpx
from agents.schemas import ParsedQuery, ExtractedProduct

def _make_query(parsed: ParsedQuery) -> str:
    parts = [parsed.product_keyword or ""]
    parts += (parsed.must_have or [])
    parts += (parsed.brands or [])
    return " ".join([p for p in parts if p]).strip() or "product"

def _num(x):
    try: return float(x)
    except Exception: return None

def _parse_result(it: Dict[str, Any]) -> ExtractedProduct:
    title = it.get("title") or ""
    url = (it.get("link") or it.get("url") or "")
    price = None
    if it.get("price") and isinstance(it["price"], dict):
        price = _num(it["price"].get("value"))
    rating = _num(it.get("rating"))
    reviews = it.get("ratings_total")
    try:
        reviews = int(reviews) if reviews is not None else None
    except Exception:
        reviews = None
    image = None
    if it.get("image"):
        image = it["image"]
    elif it.get("images"):
        image = it["images"][0]
    return ExtractedProduct(
        title=title,
        price=price,
        rating=rating,
        reviews_count=reviews,
        url=url,
        image=image,
        source="amazon.in",
        raw=it,
    )

def search_amazon_in(parsed: ParsedQuery) -> List[ExtractedProduct]:
    RAINFOREST_KEY = os.getenv("RAINFOREST_API_KEY")  # <-- fetch at call time
    if not RAINFOREST_KEY:
        print("WARN: RAINFOREST_API_KEY missing – skipping Rainforest provider.")
        return []
    q = _make_query(parsed)
    params = {
        "api_key": RAINFOREST_KEY,
        "type": "search",
        "amazon_domain": "amazon.in",
        "search_term": q,
        "page": 1,
    }
    url = "https://api.rainforestapi.com/request"
    try:
        with httpx.Client(timeout=30) as client:
            r = client.get(url, params=params)
            data = r.json()
    except Exception as e:
        print(f"WARN: Rainforest request failed: {e}")
        return []
    if isinstance(data, dict) and data.get("request_info", {}).get("success") is False:
        print(f"WARN: Rainforest error: {data.get('request_info')}")
        return []
    results = (data or {}).get("search_results") or []
    if not results:
        print("INFO: Rainforest returned 0 search_results.")
    out = [_parse_result(it) for it in results if it.get("title")]
    print(f"INFO: Rainforest items: {len(out)}")
    return out
