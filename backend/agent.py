from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Optional

from .vendors.grainger    import GraingerAdapter
from .vendors.supplyhouse import SupplyHouseAdapter
from .vendors.ferguson    import FergusonAdapter
from .vendors.base        import VendorResult
from .ai.groq_client      import normalize_part_number, analyze_interchangeability
from .confidence          import score
from .ranker              import rank

ADAPTERS = [
    GraingerAdapter(),
    SupplyHouseAdapter(),
    FergusonAdapter(),
]

VENDOR_TIMEOUT = 15  # seconds per vendor future


def run_lookup(raw_part_number: str, manufacturer: Optional[str]) -> dict:
    """
    Main orchestration pipeline.
    Steps:
      1. Normalize part number via AI
      2. Fan out to all vendors concurrently
      3. Deterministic confidence scoring on every result
      4. AI interchangeability check on non-exact matches
      5. Rank and return structured response
    """

    # ── 1. Normalize ─────────────────────────────────────────────────────────
    norm = normalize_part_number(raw_part_number, manufacturer)
    part_number: str = norm["normalized"]
    mfr: Optional[str] = norm.get("manufacturer") or manufacturer

    # ── 2. Concurrent vendor search ──────────────────────────────────────────
    raw_results: list[VendorResult] = []
    vendor_errors: list[str] = []

    with ThreadPoolExecutor(max_workers=len(ADAPTERS)) as pool:
        future_to_name = {
            pool.submit(adapter._safe_search, part_number, mfr): adapter.name
            for adapter in ADAPTERS
        }

        for future in as_completed(future_to_name, timeout=VENDOR_TIMEOUT + 5):
            vendor_name = future_to_name[future]
            try:
                results = future.result(timeout=VENDOR_TIMEOUT)
                raw_results.extend(results)
            except Exception as exc:
                vendor_errors.append(f"{vendor_name}: {exc}")

    # ── 3. Deterministic confidence scoring ──────────────────────────────────
    scored: list[VendorResult] = [score(r, part_number, mfr) for r in raw_results]

    # ── 4. AI interchangeability for non-exact matches ────────────────────────
    for r in scored:
        if r.confidence < 0.90:  # skip exact matches — no AI needed
            ai = analyze_interchangeability(
                target_pn=part_number,
                target_mfr=mfr,
                candidate_pn=r.part_number,
                candidate_vendor=r.vendor,
                candidate_desc=r.description,
            )
            if ai["interchangeable"]:
                r.match_type = "Compatible Replacement"
                # AI can raise confidence, but can't exceed 0.92 (below exact-match tier)
                r.confidence = min(0.92, max(r.confidence, float(ai["confidence"])))
                r.confidence_reason = ai["reason"]
            else:
                # AI says not compatible — lower confidence
                r.confidence = min(r.confidence, float(ai["confidence"]))
                r.confidence_reason = ai["reason"]

    # ── 5. Rank ───────────────────────────────────────────────────────────────
    ranked = rank(scored)

    return {
        "part_number":       part_number,
        "manufacturer":      mfr,
        "normalization":     norm.get("notes"),
        "vendor_errors":     vendor_errors,
        "matches": [
            {
                "vendor":            r.vendor,
                "part_number":       r.part_number,
                "description":       r.description,
                "match_type":        r.match_type,
                "price":             r.price,
                "availability":      r.availability,
                "confidence":        round(r.confidence, 2),
                "confidence_reason": r.confidence_reason,
                "url":               r.url,
            }
            for r in ranked["results"]
        ],
        "best_price_vendor": ranked["best_price_vendor"],
        "best_price":        ranked["best_price"],
        "best_oem_vendor":   ranked["best_oem_vendor"],
    }
