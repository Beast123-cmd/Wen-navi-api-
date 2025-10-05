import re
from typing import List, Optional, Tuple
from agents.schemas import ParsedQuery

_MULT = {"k": 1000, "thousand": 1000, "lakh": 100000, "lac": 100000, "l": 100000, "cr": 10000000, "crore": 10000000}
CONTROL_TOKENS = {"search","only","on","from","via","amazon","flipkart"}
SITE_PAT = re.compile(r'(?i)\b(?:only\s+)?(?:on|from|via|search(?:\s+only)?\s+on)\s+(amazon(?:\.in)?|flipkart(?:\.com)?)\b')

def _to_number(tok: str) -> Optional[float]:
    if not tok: return None
    t = tok.replace(",", "").replace("₹", "").strip()
    m = re.match(r"(?i)^\s*(\d+(?:\.\d+)?)(?:\s*(k|thousand|lakh|lac|l|cr|crore))?\s*$", t)
    if m:
        val = float(m.group(1)); mult = m.group(2)
        return val * _MULT.get((mult or '').lower(), 1) if mult else val
    m2 = re.search(r"(\d+(?:\.\d+)?)", t)
    return float(m2.group(1)) if m2 else None

def _extract_price_range(text: str):
    t = text.lower()
    m = re.search(r"between\s+([^\s]+)\s+(and|to|-)\s+([^\s]+)", t)
    if m:
        a, b = _to_number(m.group(1)), _to_number(m.group(3))
        if a and b:
            lo, hi = sorted([a, b]); return lo, hi
    m = re.search(r"(under|below|less than|<=|up to)\s+([^\s]+)", t)
    if m:
        hi = _to_number(m.group(2)); return None, hi
    m = re.search(r"(around|about|approx)\s+([^\s]+)", t)
    if m:
        c = _to_number(m.group(2)); 
        if c: return 0.8*c, 1.2*c
    m = re.search(r"([^\s]+)\s+(to|-)\s+([^\s]+)", t)
    if m:
        a, b = _to_number(m.group(1)), _to_number(m.group(3))
        if a and b:
            lo, hi = sorted([a, b]); return lo, hi
    m = re.search(r"(\d[\d,\.]*\s*(k|thousand|lakh|lac|l|cr|crore)?)", t)
    if m:
        hi = _to_number(m.group(1)); return None, hi
    return None, None

def _detect_sites_and_clean_text(text: str):
    sites = set()
    def _norm(site: str) -> str:
        s = site.lower()
        if "amazon" in s: return "amazon.in"
        if "flipkart" in s: return "flipkart.com"
        return s
    for m in SITE_PAT.finditer(text):
        sites.add(_norm(m.group(1)))
    cleaned = SITE_PAT.sub(" ", text)
    cleaned = re.sub(r'(?i)\b(search|only|on|from|via)\b\s+(amazon(?:\.in)?|flipkart(?:\.com)?)', ' ', cleaned)
    cleaned = re.sub(r'(?i)\b(search|only|on|from|via)\b', ' ', cleaned)
    return (sorted(sites) if sites else ["amazon.in","flipkart.com"]), cleaned

def _extract_quoted_phrases(text: str):
    phrases = re.findall(r'"([^"]+)"', text)
    stripped = re.sub(r'"[^"]+"', " ", text)
    return [p.strip() for p in phrases if p.strip()], stripped

def _extract_brands(text: str) -> List[str]:
    m = re.search(r"(?i)\bbrands?\s+(.+)$", text)
    if not m: return []
    raw = m.group(1)
    raw = re.split(r"(?i)\b(search|only|on|amazon|flipkart)\b", raw)[0]
    parts = re.split(r"[,\s]+", raw.strip())
    return [p for p in parts if p and p.lower() != "brands"]

def _extract_features(text: str, extra_phrases: List[str]) -> List[str]:
    m = re.search(r"(?i)\bwith\s+(.+?)(?:\s+brands?\b|$)", text)
    feats: List[str] = []
    if m:
        feats = re.split(r"[,\s]+", m.group(1).strip())
    feats = [f for f in feats if f and f.lower() not in CONTROL_TOKENS]
    feats.extend(extra_phrases)
    return [f.strip() for f in feats if f.strip()]

def _guess_keyword(text: str) -> str:
    cutoff = re.split(r"(?i)\b(with|under|below|between|around|about|brands?)\b", text)[0]
    cutoff = re.sub(r"(?i)\b(find|show|search|suggest|give|get|recommend)\b", "", cutoff).strip()
    words = [w for w in re.findall(r"[A-Za-z0-9\-\+]+", cutoff) if not w.isdigit()]
    return " ".join(words[:3]) if words else text.strip()

def quick_parse_text(user_text: str) -> ParsedQuery:
    target_sites, cleaned = _detect_sites_and_clean_text(user_text)
    quoted, cleaned2 = _extract_quoted_phrases(cleaned)
    lo, hi = _extract_price_range(cleaned2)
    brands = _extract_brands(cleaned2)
    feats = _extract_features(cleaned2, quoted)
    keyword = _guess_keyword(cleaned2)
    feats = [t for t in (feats or []) if t and t.lower() not in CONTROL_TOKENS]
    return ParsedQuery(
        product_keyword=keyword or cleaned2.strip(),
        min_price=lo,
        max_price=hi,
        brands=brands,
        must_have=feats,
        target_sites=target_sites,
    )
