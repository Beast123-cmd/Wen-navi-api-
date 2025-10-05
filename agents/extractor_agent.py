from typing import List
import os
from agents.schemas import ExtractedProduct, ParsedQuery
from providers.serpapi_provider import search_google_shopping
from providers.rainforest_provider import search_amazon_in

def _filter_by_constraints(items: List[ExtractedProduct], parsed: ParsedQuery) -> List[ExtractedProduct]:
    """Keep only price-respecting items; features are handled softly in ranker."""
    out = []
    lo, hi = parsed.min_price, parsed.max_price
    for p in items:
        if p.price is not None:
            if lo is not None and p.price < lo:
                continue
            if hi is not None and p.price > hi:
                continue
        out.append(p)
    return out

def extract_via_providers(parsed: ParsedQuery) -> List[ExtractedProduct]:
    items: List[ExtractedProduct] = []
    sites = set(parsed.target_sites or ["amazon.in","flipkart.com"])

    # Google Shopping (broad coverage)
    if "flipkart.com" in sites or "amazon.in" in sites:
        s_items = search_google_shopping(parsed)
        print(f"DEBUG: After SerpAPI, items={len(s_items)}")
        items.extend(s_items)

    # Amazon.in (dedicated)
    if "amazon.in" in sites:
        a_items = search_amazon_in(parsed)
        print(f"DEBUG: After Rainforest, items={len(a_items)}")
        items.extend(a_items)

    # De-dup by URL/title
    seen = set()
    uniq: List[ExtractedProduct] = []
    for p in items:
        key = (p.url or p.title)[:180]
        if key and key not in seen:
            uniq.append(p); seen.add(key)

    uniq = _filter_by_constraints(uniq, parsed)

    # Optional fallback so you can see the pipeline even if APIs return 0
    if not uniq and os.getenv("DEMO_MODE", "0") == "1":
        print("INFO: DEMO_MODE active – returning sample products.")
        samples = [
            ExtractedProduct(title="boAt Airdopes 141 ANC TWS", price=1999, rating=4.2, reviews_count=120000, url="https://example.com/boat-141-anc", image=None, source="demo", raw={}),
            ExtractedProduct(title="OnePlus Nord Buds 2r", price=1999, rating=4.4, reviews_count=80000, url="https://example.com/nord-buds-2r", image=None, source="demo", raw={}),
            ExtractedProduct(title="realme Buds Air 5 (ANC, Low Latency)", price=3999, rating=4.5, reviews_count=60000, url="https://example.com/realme-air-5", image=None, source="demo", raw={}),
            ExtractedProduct(title="JBL Wave Beam", price=4999, rating=4.3, reviews_count=5000, url="https://example.com/jbl-wave-beam", image=None, source="demo", raw={}),
            ExtractedProduct(title="Noise Buds VS404", price=2299, rating=4.1, reviews_count=30000, url="https://example.com/noise-vs404", image=None, source="demo", raw={}),
        ]
        uniq = _filter_by_constraints(samples, parsed)

    print(f"DEBUG: Total unique items after filtering={len(uniq)}")
    return uniq
