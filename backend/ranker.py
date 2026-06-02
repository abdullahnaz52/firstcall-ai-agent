from .vendors.base import VendorResult

_HIGH_PRICE_SENTINEL = 999_999_999  # used when price is unknown, to sort to the end


def rank(results: list[VendorResult]) -> dict:
    """
    Pure deterministic ranking — no AI involved.
    Returns ranked results plus best_price and best_oem recommendations.
    """
    in_stock = [r for r in results if r.availability == "In Stock"]
    in_stock_priced = [r for r in in_stock if r.price_cents is not None]

    # Best price: cheapest in-stock result with a known price
    best_price_result = (
        min(in_stock_priced, key=lambda r: r.price_cents)
        if in_stock_priced else None
    )

    # Best OEM: cheapest exact-match result
    oem_exact = [r for r in results if r.match_type == "OEM Exact Match"]
    best_oem_result = (
        min(oem_exact, key=lambda r: r.price_cents or _HIGH_PRICE_SENTINEL)
        if oem_exact else None
    )

    # Sort all results: highest confidence first, then cheapest price
    sorted_results = sorted(
        results,
        key=lambda r: (
            -r.confidence,
            r.price_cents if r.price_cents is not None else _HIGH_PRICE_SENTINEL,
        ),
    )

    return {
        "results":           sorted_results,
        "best_price_vendor": best_price_result.vendor if best_price_result else None,
        "best_price":        best_price_result.price  if best_price_result else None,
        "best_oem_vendor":   best_oem_result.vendor   if best_oem_result  else None,
    }
