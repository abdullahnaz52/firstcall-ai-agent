import streamlit as st
import requests
import pandas as pd

API_URL = "http://localhost:8000/lookup"

st.set_page_config(
    page_title="HVAC Parts Lookup",
    page_icon="🔧",
    layout="wide",
)

st.title("🔧 HVAC Procurement Agent")
st.caption("Search across Grainger, SupplyHouse, and Ferguson for pricing, availability, and interchangeable parts.")

# ── Input form ──────────────────────────────────────────────────────────────
with st.form("lookup_form"):
    col1, col2, col3 = st.columns([3, 2, 1])
    part_number  = col1.text_input("Part Number *", placeholder="e.g. HH18HA499")
    manufacturer = col2.text_input("Manufacturer (optional)", placeholder="e.g. Carrier")
    col3.markdown("<br>", unsafe_allow_html=True)
    submitted = col3.form_submit_button("🔍 Search", use_container_width=True)

if submitted and not part_number.strip():
    st.error("Please enter a part number.")
    st.stop()

if submitted and part_number.strip():
    with st.spinner("Searching vendors — this may take 10–20 seconds…"):
        try:
            resp = requests.post(
                API_URL,
                json={"part_number": part_number.strip(), "manufacturer": manufacturer.strip() or None},
                timeout=35,
            )
            resp.raise_for_status()
            data = resp.json()
        except requests.exceptions.ConnectionError:
            st.error("Cannot connect to backend. Make sure the FastAPI server is running on port 8000.")
            st.stop()
        except requests.exceptions.Timeout:
            st.error("Request timed out after 35 seconds. Try again.")
            st.stop()
        except requests.exceptions.HTTPError as e:
            st.error(f"Backend error {e.response.status_code}: {e.response.text}")
            st.stop()
        except Exception as e:
            st.error(f"Unexpected error: {e}")
            st.stop()

    # ── Summary metrics ──────────────────────────────────────────────────────
    st.divider()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Part Number",       data["part_number"])
    c2.metric("Manufacturer",      data.get("manufacturer") or "—")
    c3.metric("Best Price Vendor", data.get("best_price_vendor") or "—",
              delta=data.get("best_price") or None)
    c4.metric("Best OEM Vendor",   data.get("best_oem_vendor") or "—")

    # ── Normalization note ───────────────────────────────────────────────────
    if data.get("normalization"):
        st.info(f"ℹ️ Normalization: {data['normalization']}")

    # ── Vendor errors ────────────────────────────────────────────────────────
    if data.get("vendor_errors"):
        with st.expander(f"⚠️ {len(data['vendor_errors'])} vendor(s) had issues (partial results shown)"):
            for err in data["vendor_errors"]:
                st.warning(err)

    # ── Results table ────────────────────────────────────────────────────────
    st.subheader("Vendor Results")

    if not data["matches"]:
        st.warning("No results found across all vendors. Try a different part number or check for typos.")
    else:
        rows = []
        for m in data["matches"]:
            rows.append({
                "Vendor":       m["vendor"],
                "Part #":       m["part_number"],
                "Match Type":   m["match_type"],
                "Price":        m["price"] or "—",
                "Availability": m["availability"],
                "Confidence":   f"{int(m['confidence'] * 100)}%",
                "Reason":       m["confidence_reason"],
            })

        df = pd.DataFrame(rows)

        # Color-code match types
        def highlight_match(val):
            mapping = {
                "OEM Exact Match":        "background-color: #d4edda; color: #155724",
                "Compatible Replacement": "background-color: #fff3cd; color: #856404",
                "Manufacturer Match":     "background-color: #cce5ff; color: #004085",
                "Description Match":      "background-color: #e2d9f3; color: #4a0e8f",
                "Possible Match":         "background-color: #f8d7da; color: #721c24",
            }
            return mapping.get(val, "")

        # Color-code availability
        def highlight_avail(val):
            if val == "In Stock":
                return "color: #155724; font-weight: 500"
            if val == "Out of Stock":
                return "color: #721c24"
            return "color: #856404"

        styled = (
            df.style
            .applymap(highlight_match, subset=["Match Type"])
            .applymap(highlight_avail, subset=["Availability"])
        )

        st.dataframe(styled, use_container_width=True, hide_index=True)

        # ── Detail cards for top 3 ───────────────────────────────────────────
        st.subheader("Top Matches — Detail")
        for m in data["matches"][:3]:
            match_icon = {
                "OEM Exact Match":        "✅",
                "Compatible Replacement": "🔄",
                "Manufacturer Match":     "🔵",
            }.get(m["match_type"], "❓")

            with st.expander(f"{match_icon} {m['vendor']} — {m['part_number']} | {m['price'] or 'Price unknown'} | {m['availability']}"):
                dc1, dc2 = st.columns(2)
                dc1.write(f"**Description:** {m['description'] or '—'}")
                dc1.write(f"**Match type:** {m['match_type']}")
                dc1.write(f"**Confidence:** {int(m['confidence'] * 100)}%")
                dc2.write(f"**Reasoning:** {m['confidence_reason']}")
                dc2.write(f"**Availability:** {m['availability']}")
                st.markdown(f"[View on {m['vendor']} →]({m['url']})")

# ── Footer ───────────────────────────────────────────────────────────────────
st.divider()
st.caption(
    "Results are aggregated from live vendor searches. "
    "Prices and availability may change. "
    "AI interchangeability analysis is advisory — always verify compatibility before ordering."
)
