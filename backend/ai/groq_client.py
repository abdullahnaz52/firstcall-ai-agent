import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

_client = Groq(api_key=os.environ.get("GROQ_API_KEY", ""))
MODEL = "llama3-8b-8192"


def normalize_part_number(raw: str, manufacturer: str | None) -> dict:
    """
    Normalize a part number using AI.
    Returns: {"normalized": str, "manufacturer": str | None, "notes": str}
    Falls back to raw input if AI call fails.
    """
    prompt = f"""You are a procurement assistant for HVAC equipment.
Normalize this part number for database lookup. Strip extra spaces, fix casing, expand known abbreviations.

Input part number: "{raw}"
Manufacturer hint: "{manufacturer or 'unknown'}"

Return ONLY valid JSON with no markdown fences, no explanation, no extra text:
{{"normalized": "<cleaned part number>", "manufacturer": "<inferred manufacturer or null>", "notes": "<one brief sentence explaining what was changed>"}}"""

    try:
        resp = _client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_tokens=150,
        )
        text = resp.choices[0].message.content.strip()
        return json.loads(text)
    except Exception:
        return {
            "normalized": raw.strip().upper(),
            "manufacturer": manufacturer,
            "notes": "AI normalization unavailable; used raw input",
        }


def analyze_interchangeability(
    target_pn: str,
    target_mfr: str | None,
    candidate_pn: str,
    candidate_vendor: str,
    candidate_desc: str,
) -> dict:
    """
    Determine if a candidate part is interchangeable with the target.
    Returns: {"interchangeable": bool, "confidence": float, "reason": str}
    Defaults to non-interchangeable on failure.
    """
    prompt = f"""You are a senior HVAC parts specialist. Determine whether these two parts are interchangeable.

Target part:    {target_pn}  (manufacturer: {target_mfr or 'unknown'})
Candidate part: {candidate_pn} from {candidate_vendor}
Candidate description: "{candidate_desc}"

Consider: electrical specifications, physical form factor, functional equivalence, known aftermarket compatibility.
Be conservative — only mark interchangeable if you are reasonably confident.

Return ONLY valid JSON with no markdown fences, no explanation, no extra text:
{{"interchangeable": true_or_false, "confidence": 0.0_to_1.0, "reason": "<one sentence explanation>"}}"""

    try:
        resp = _client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_tokens=200,
        )
        text = resp.choices[0].message.content.strip()
        result = json.loads(text)
        # Clamp confidence to valid range
        result["confidence"] = max(0.0, min(1.0, float(result.get("confidence", 0.0))))
        return result
    except Exception:
        return {
            "interchangeable": False,
            "confidence": 0.0,
            "reason": "AI interchangeability analysis unavailable",
        }
