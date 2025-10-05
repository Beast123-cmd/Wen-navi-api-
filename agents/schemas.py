from typing import List, Optional, Dict, Any
from pydantic import BaseModel

class UserQuery(BaseModel):
    text: str

class ParsedQuery(BaseModel):
    product_keyword: str
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    brands: List[str] = []
    must_have: List[str] = []
    target_sites: List[str] = []  # e.g., ['amazon.in', 'flipkart.com']

class ExtractedProduct(BaseModel):
    title: str
    price: Optional[float] = None
    rating: Optional[float] = None  # 0-5
    reviews_count: Optional[int] = None
    url: str
    image: Optional[str] = None
    source: str  # 'amazon.in' or 'google_shopping' etc.
    raw: Dict[str, Any] = {}

class RankedProduct(ExtractedProduct):
    score: float
    score_breakdown: Dict[str, float]

class ComparisonTable(BaseModel):
    columns: List[str]
    rows: List[Dict[str, str]]

class FinalAnswer(BaseModel):
    parsed: ParsedQuery
    top_products: List[RankedProduct]
    comparison: ComparisonTable
    summary: str
