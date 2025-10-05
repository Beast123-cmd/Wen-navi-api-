from typing import List, Protocol
from agents.schemas import ParsedQuery, ExtractedProduct

class Provider(Protocol):
    def search_products(self, parsed: ParsedQuery) -> List[ExtractedProduct]: ...
