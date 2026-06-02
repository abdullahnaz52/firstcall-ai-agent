from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class VendorResult:
    vendor: str
    part_number: str
    description: str
    price: Optional[str]         # raw string e.g. "$118.00"
    price_cents: Optional[int]   # parsed for sorting; None if unavailable
    availability: str            # "In Stock", "Out of Stock", "Unknown"
    url: str
    match_type: str              # set downstream by confidence scorer
    confidence: float            # set downstream
    confidence_reason: str       # set downstream
    error: Optional[str] = None


class VendorAdapter(ABC):
    name: str = "base"
    timeout: int = 10

    @abstractmethod
    def search(self, part_number: str, manufacturer: Optional[str]) -> list[VendorResult]:
        """Search vendor and return structured results. Never raises — returns empty list on failure."""
        ...

    def _safe_search(self, part_number: str, manufacturer: Optional[str]) -> list[VendorResult]:
        try:
            return self.search(part_number, manufacturer)
        except Exception:
            return []
