from typing import Optional
from .base import VendorAdapter, VendorResult

# Ferguson — mid-range pricing, strong OEM coverage, sometimes has exclusives
MOCK_DB = {
    "DP3075C5015": [
        VendorResult(
            vendor="Ferguson", part_number="DP3075C5015",
            description="Honeywell Resideo 75A 3-Pole Contactor 208/240V Coil",
            price="$81.00", price_cents=8100, availability="In Stock",
            url="https://www.ferguson.com/search/DP3075C5015",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
    "DP2030A1004": [
        VendorResult(
            vendor="Ferguson", part_number="DP2030A1004",
            description="Resideo 2-Pole 30A Definite Purpose Contactor 24V",
            price="$59.99", price_cents=5999, availability="In Stock",
            url="https://www.ferguson.com/search/DP2030A1004",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
    "HH18HA499": [
        VendorResult(
            vendor="Ferguson", part_number="HH18HA499",
            description="Carrier R-410A High Pressure Switch — Rooftop Unit OEM",
            price="$109.00", price_cents=10900, availability="In Stock",
            url="https://www.ferguson.com/search/HH18HA499",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
    "HK06WC079": [
        VendorResult(
            vendor="Ferguson", part_number="HK06WC079",
            description="Carrier Defrost Control Board HK06WC079",
            price="$136.00", price_cents=13600, availability="In Stock",
            url="https://www.ferguson.com/search/HK06WC079",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
    "CES0130074-01": [
        VendorResult(
            vendor="Ferguson", part_number="CES0130074-01",
            description="Carrier Inducer Motor Assembly CES0130074-01",
            price="$298.00", price_cents=29800, availability="Out of Stock",
            url="https://www.ferguson.com/search/CES013007401",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
    "47-102685-03": [
        VendorResult(
            vendor="Ferguson", part_number="47-102685-03",
            description="Rheem Ruud Integrated Furnace Control Board 47-102685-03",
            price="$187.00", price_cents=18700, availability="In Stock",
            url="https://www.ferguson.com/search/47-102685-03",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
    "B1370738": [
        VendorResult(
            vendor="Ferguson", part_number="B1370738",
            description="Goodman Amana Circuit Control Board B1370738 OEM",
            price="$218.00", price_cents=21800, availability="In Stock",
            url="https://www.ferguson.com/search/B1370738",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
    "024-25103-000": [
        VendorResult(
            vendor="Ferguson", part_number="024-25103-000",
            description="York Johnson Controls 024-25103-000 Hot Surface Igniter",
            price="$62.50", price_cents=6250, availability="In Stock",
            url="https://www.ferguson.com/search/024-25103-000",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
    "LH33WP003A": [
        VendorResult(
            vendor="Ferguson", part_number="LH33WP003A",
            description="Carrier Pressure Switch OEM LH33WP003A",
            price="$84.00", price_cents=8400, availability="In Stock",
            url="https://www.ferguson.com/search/LH33WP003A",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
    "50A55-743": [
        VendorResult(
            vendor="Ferguson", part_number="50A55-743",
            description="White-Rodgers 50A55-743 Universal HSI Furnace Control",
            price="$169.99", price_cents=16999, availability="In Stock",
            url="https://www.ferguson.com/search/50A55-743",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
}


class FergusonAdapter(VendorAdapter):
    name = "Ferguson"

    def search(self, part_number: str, manufacturer: Optional[str]) -> list[VendorResult]:
        key = _normalize(part_number)
        for db_key, results in MOCK_DB.items():
            if _normalize(db_key) == key:
                return results
        return []


def _normalize(pn: str) -> str:
    return pn.upper().replace("-", "").replace(" ", "").strip()
