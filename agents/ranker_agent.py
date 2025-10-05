from typing import List, Dict
from agents.schemas import ExtractedProduct, ParsedQuery, RankedProduct
import os

def _brand_bonus(title: str, brands: List[str]) -> float:
    if not brands or not title: return 0.0
    t = title.lower()
    for b in brands:
        if b and b.lower() in t:
            return float(os.getenv("BRAND_BONUS", "0.05"))
    return 0.0

def rank_products(products: List[ExtractedProduct], query: ParsedQuery, top_n: int = 5) -> List[RankedProduct]:
    if not products:
        return []
    scored: List[RankedProduct] = []
    price_target = None
    if query.max_price:
        price_target = float(query.max_price)
    else:
        prices = [p.price for p in products if p.price is not None]
        if prices:
            prices.sort()
            price_target = prices[len(prices)//2]

    def price_fit(p):
        if p.price is None or price_target is None: 
            return 0.7
        if p.price <= price_target: return 1.0
        diff = p.price - price_target
        return max(0.3, 1.0 - (diff / max(1000.0, price_target*1.5)))

    max_reviews = max([p.reviews_count or 0 for p in products]) or 1
    for it in products:
        r = (it.rating or 0.0) / 5.0
        rv = (it.reviews_count or 0) / max_reviews
        pf = price_fit(it)
        bb = _brand_bonus(it.title, query.brands or [])
        score = 0.5*r + 0.3*rv + 0.2*pf + bb
        scored.append(RankedProduct(
            **it.model_dump(),
            score=score,
            score_breakdown={"rating": 0.5*r, "reviews": 0.3*rv, "price_fit": 0.2*pf, "brand_bonus": bb}
        ))

    scored.sort(key=lambda x: x.score, reverse=True)
    return scored[:top_n]
