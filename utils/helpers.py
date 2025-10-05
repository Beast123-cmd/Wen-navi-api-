import re
from typing import Optional

def parse_price(text: str) -> Optional[float]:
    if not text: return None
    t = text.replace(",", "").replace("₹", "").strip()
    m = re.search(r"(\d+(?:\.\d+)?)", t)
    return float(m.group(1)) if m else None

def parse_rating(text: str) -> Optional[float]:
    if not text: return None
    m = re.search(r"(\d(?:\.\d)?)\s*(?:/\s*5|out of 5|stars)?", text, flags=re.I)
    try:
        x = float(m.group(1)) if m else None
        return x if (x is None or 0 <= x <= 5) else None
    except Exception:
        return None

def parse_reviews(text: str) -> Optional[int]:
    if not text: return None
    m = re.search(r"(\d[\d,\.]+)\s*(?:ratings|reviews)?", text, flags=re.I)
    if not m: return None
    try:
        return int(m.group(1).replace(",", "").split(".")[0])
    except Exception:
        return None
