from typing import Optional
from .base import VendorAdapter, VendorResult

# SupplyHouse — typically cheaper, carries more aftermarket/compatible parts
MOCK_DB = {
    "DP3075C5015": [
        VendorResult(
            vendor="SupplyHouse", part_number="DP3075C5015",
            description="Resideo 75A 3-Pole Definite Purpose Contactor 208/240V",
            price="$74.99", price_cents=7499, availability="In Stock",
            url="https://www.supplyhouse.com/search?q=DP3075C5015",
            match_type="", confidence=0.0, confidence_reason="",
        ),
        VendorResult(
            vendor="SupplyHouse", part_number="AMP-2P3075-208",
            description="Amperite Compatible 3-Pole 75A Definite Purpose Contactor 240V — fits Honeywell DP3075C5015",
            price="$51.00", price_cents=5100, availability="In Stock",
            url="https://www.supplyhouse.com/search?q=AMP-2P3075-208",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
    "DP2030A1004": [
        VendorResult(
            vendor="SupplyHouse", part_number="DP2030A1004",
            description="Resideo 30A 2-Pole Definite Purpose Contactor 24V Coil",
            price="$54.50", price_cents=5450, availability="In Stock",
            url="https://www.supplyhouse.com/search?q=DP2030A1004",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
    "HH18HA499": [
        VendorResult(
            vendor="SupplyHouse", part_number="HH18HA499",
            description="Carrier High Pressure Switch R-410A — OEM Replacement",
            price="$94.00", price_cents=9400, availability="In Stock",
            url="https://www.supplyhouse.com/search?q=HH18HA499",
            match_type="", confidence=0.0, confidence_reason="",
        ),
        VendorResult(
            vendor="SupplyHouse", part_number="PS-HH18HA499-AF",
            description="Aftermarket High Pressure Switch Compatible with Carrier HH18HA499",
            price="$67.00", price_cents=6700, availability="In Stock",
            url="https://www.supplyhouse.com/search?q=PS-HH18HA499-AF",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
    "HK06WC079": [
        VendorResult(
            vendor="SupplyHouse", part_number="HK06WC079",
            description="Carrier Defrost Control Board — OEM",
            price="$128.75", price_cents=12875, availability="In Stock",
            url="https://www.supplyhouse.com/search?q=HK06WC079",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
    "CES0130074-01": [
        VendorResult(
            vendor="SupplyHouse", part_number="CES0130074-01",
            description="Carrier Inducer Motor Assembly OEM",
            price="$289.00", price_cents=28900, availability="In Stock",
            url="https://www.supplyhouse.com/search?q=CES013007401",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
    "47-102685-03": [
        VendorResult(
            vendor="SupplyHouse", part_number="47-102685-03",
            description="Rheem Ruud IFC Integrated Furnace Control Board",
            price="$179.99", price_cents=17999, availability="In Stock",
            url="https://www.supplyhouse.com/search?q=47-102685-03",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
    "B1370738": [
        VendorResult(
            vendor="SupplyHouse", part_number="B1370738",
            description="Goodman Amana OEM Circuit Board",
            price="$209.50", price_cents=20950, availability="In Stock",
            url="https://www.supplyhouse.com/search?q=B1370738",
            match_type="", confidence=0.0, confidence_reason="",
        ),
        VendorResult(
            vendor="SupplyHouse", part_number="PCBBF132S",
            description="Emerson Aftermarket Board Compatible with Goodman B1370738",
            price="$164.00", price_cents=16400, availability="In Stock",
            url="https://www.supplyhouse.com/search?q=PCBBF132S",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
    "024-25103-000": [
        VendorResult(
            vendor="SupplyHouse", part_number="024-25103-000",
            description="York Johnson Controls Hot Surface Igniter OEM",
            price="$58.25", price_cents=5825, availability="In Stock",
            url="https://www.supplyhouse.com/search?q=024-25103-000",
            match_type="", confidence=0.0, confidence_reason="",
        ),
        VendorResult(
            vendor="SupplyHouse", part_number="HSI-101",
            description="Universal Hot Surface Igniter — Compatible with York 024-25103-000",
            price="$34.99", price_cents=3499, availability="In Stock",
            url="https://www.supplyhouse.com/search?q=HSI-101",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
    "LH33WP003A": [
        VendorResult(
            vendor="SupplyHouse", part_number="LH33WP003A",
            description="Carrier OEM Pressure Switch LH33WP003A",
            price="$79.50", price_cents=7950, availability="Out of Stock",
            url="https://www.supplyhouse.com/search?q=LH33WP003A",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
    "50A55-743": [
        VendorResult(
            vendor="SupplyHouse", part_number="50A55-743",
            description="White-Rodgers Universal HSI Integrated Furnace Control Board",
            price="$159.00", price_cents=15900, availability="In Stock",
            url="https://www.supplyhouse.com/search?q=50A55-743",
            match_type="", confidence=0.0, confidence_reason="",
        ),
    ],
}


class SupplyHouseAdapter(VendorAdapter):
    name = "SupplyHouse"

    def search(self, part_number: str, manufacturer: Optional[str]) -> list[VendorResult]:
        key = _normalize(part_number)
        for db_key, results in MOCK_DB.items():
            if _normalize(db_key) == key:
                return results
        return []


def _normalize(pn: str) -> str:
    return pn.upper().replace("-", "").replace(" ", "").strip()
