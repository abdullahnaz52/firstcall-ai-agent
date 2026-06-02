from .vendors.base import VendorResult


def score(result: VendorResult, target_pn: str, target_mfr: str | None) -> VendorResult:
    """
    Assigns match_type, confidence, and confidence_reason deterministically.
    AI interchangeability scores are merged in agent.py AFTER this step.
    """
    pn_match = _normalize(result.part_number) == _normalize(target_pn)

    mfr_match = bool(
        target_mfr
        and target_mfr.lower() in result.description.lower()
    )

    desc_match = _normalize(target_pn) in _normalize(result.description)

    if pn_match:
        result.match_type        = "OEM Exact Match"
        result.confidence        = 0.98
        result.confidence_reason = "Part numbers match exactly after normalization"
    elif mfr_match and desc_match:
        result.match_type        = "Manufacturer Match"
        result.confidence        = 0.75
        result.confidence_reason = "Same manufacturer and part number found in description"
    elif mfr_match:
        result.match_type        = "Manufacturer Match"
        result.confidence        = 0.65
        result.confidence_reason = "Same manufacturer; description partially matches"
    elif desc_match:
        result.match_type        = "Description Match"
        result.confidence        = 0.55
        result.confidence_reason = "Part number found in product description"
    else:
        result.match_type        = "Possible Match"
        result.confidence        = 0.40
        result.confidence_reason = "Partial match only — requires AI validation"

    return result


def _normalize(value: str) -> str:
    """Strip formatting for comparison: uppercase, remove dashes/spaces."""
    return value.upper().replace("-", "").replace(" ", "").strip()
