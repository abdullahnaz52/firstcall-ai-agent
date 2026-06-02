from typing import Optional
from .base import VendorAdapter, VendorResult

# Real HVAC parts from test dataset — Grainger pricing (typically higher, OEM focused)
MOCK_DB = {
    "DP3075C5015": [
        VendorResult(
            vendor="Grainger", part_number="DP3075C5015",
            description="Honeywell/Resideo 75A 3-pole Definite Purpose Contactor, 208/240V Coil",
            price="$87.50", price_cents=8750, availability="In Stock",
            url="https://www.grainger.com/search?searchQuery=DP3075C5015",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
    "DP2030A1004": [
        VendorResult(
            vendor="Grainger", part_number="DP2030A1004",
            description="Honeywell/Resideo 30A 2-pole Definite Purpose Contactor, 24V Coil",
            price="$64.20", price_cents=6420, availability="In Stock",
            url="https://www.grainger.com/search?searchQuery=DP2030A1004",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
    "HH18HA499": [
        VendorResult(
            vendor="Grainger", part_number="HH18HA499",
            description="Carrier High-Pressure Switch for R-410A Rooftop Units",
            price="$118.00", price_cents=11800, availability="In Stock",
            url="https://www.grainger.com/search?searchQuery=HH18HA499",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
    "HK06WC079": [
        VendorResult(
            vendor="Grainger", part_number="HK06WC079",
            description="Carrier OEM Defrost Control Board",
            price="$143.00", price_cents=14300, availability="In Stock",
            url="https://www.grainger.com/search?searchQuery=HK06WC079",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
    "CES0130074-01": [
        VendorResult(
            vendor="Grainger", part_number="CES0130074-01",
            description="Carrier Inducer Motor Assembly",
            price="$312.00", price_cents=31200, availability="In Stock",
            url="https://www.grainger.com/search?searchQuery=CES013007401",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
    "47-102685-03": [
        VendorResult(
            vendor="Grainger", part_number="47-102685-03",
            description="Rheem/Ruud Integrated Furnace Control Board (IFC)",
            price="$198.50", price_cents=19850, availability="Out of Stock",
            url="https://www.grainger.com/search?searchQuery=47-102685-03",
            match_type="", confidence=0.0, confidence_reason="",
        ),
        VendorResult(
            vendor="Grainger", part_number="ICM2807",
            description="ICM Controls Compatible Replacement for Rheem 47-102685-03 IFC Board",
            price="$154.00", price_cents=15400, availability="In Stock",
            url="https://www.grainger.com/search?searchQuery=ICM2807",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
    "B1370738": [
        VendorResult(
            vendor="Grainger", part_number="B1370738",
            description="Goodman/Amana OEM Circuit Board",
            price="$224.00", price_cents=22400, availability="In Stock",
            url="https://www.grainger.com/search?searchQuery=B1370738",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
    "024-25103-000": [
        VendorResult(
            vendor="Grainger", part_number="024-25103-000",
            description="York/Johnson Controls Hot Surface Igniter",
            price="$67.80", price_cents=6780, availability="In Stock",
            url="https://www.grainger.com/search?searchQuery=024-25103-000",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
    "LH33WP003A": [
        VendorResult(
            vendor="Grainger", part_number="LH33WP003A",
            description="Carrier OEM Pressure Switch",
            price="$89.00", price_cents=8900, availability="In Stock",
            url="https://www.grainger.com/search?searchQuery=LH33WP003A",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
    "50A55-743": [
        VendorResult(
            vendor="Grainger", part_number="50A55-743",
            description="White-Rodgers Universal HSI Integrated Furnace Control",
            price="$178.00", price_cents=17800, availability="In Stock",
            url="https://www.grainger.com/search?searchQuery=50A55-743",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
}


class GraingerAdapter(VendorAdapter):
    name = "Grainger"

    def search(self, part_number: str, manufacturer: Optional[str]) -> list[VendorResult]:
        # Normalize for lookup
        key = _normalize(part_number)
        for db_key, results in MOCK_DB.items():
            if _normalize(db_key) == key:
                return results
        return []


def _normalize(pn: str) -> str:
    return pn.upper().replace("-", "").replace(" ", "").strip()
