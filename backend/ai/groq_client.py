import os
import json
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

# Force load .env from project root — works in VS Code, CMD, PowerShell, anywhere
_root = Path(__file__).resolve().parent.parent.parent
load_dotenv(dotenv_path=_root / ".env", override=True)

_API_KEY = os.environ.get("GROQ_API_KEY", "").strip()
_client = Groq(api_key=_API_KEY) if _API_KEY else None
MODEL = "llama-3.1-8b-instant"


def normalize_part_number(raw: str, manufacturer: str | None) -> dict:
    if not _client:
        return {
            "normalized": raw.strip().upper(),
            "manufacturer": manufacturer,
            "notes": "AI normalization unavailable; used raw input",
        }
    try:
        prompt = f"""You are a procurement assistant for HVAC equipment.
Normalize this part number for database lookup. Strip extra spaces, fix casing, expand known abbreviations.

Input part number: "{raw}"
Manufacturer hint: "{manufacturer or 'unknown'}"

Return ONLY valid JSON with no markdown fences, no explanation, no extra text:
{{"normalized": "<cleaned part number>", "manufacturer": "<inferred manufacturer or null>", "notes": "<one brief sentence explaining what was changed>"}}"""

        resp = _client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_tokens=150,
        )
        text = resp.choices[0].message.content.strip()
        text = text.replace("```json", "").replace("```", "").strip()
        return json.loads(text)
    except Exception as e:
        return {
            "normalized": raw.strip().upper(),
            "manufacturer": manufacturer,
            "notes": f"AI normalization failed: {str(e)[:80]}",
        }


def analyze_interchangeability(
    target_pn: str,
    target_mfr: str | None,
    candidate_pn: str,
    candidate_vendor: str,
    candidate_desc: str,
) -> dict:
    if not _client:
        return {
            "interchangeable": False,
            "confidence": 0.0,
            "reason": "AI interchangeability analysis unavailable",
        }
    try:
        prompt = f"""You are a senior HVAC parts specialist. Determine whether these two parts are interchangeable.

Target part:    {target_pn}  (manufacturer: {target_mfr or 'unknown'})
Candidate part: {candidate_pn} from {candidate_vendor}
Candidate description: "{candidate_desc}"

Consider: electrical specifications, physical form factor, functional equivalence, known aftermarket compatibility.
Be conservative — only mark interchangeable if you are reasonably confident.

Return ONLY valid JSON with no markdown fences, no explanation, no extra text:
{{"interchangeable": true, "confidence": 0.85, "reason": "one sentence explanation"}}"""

        resp = _client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_tokens=200,
        )
        text = resp.choices[0].message.content.strip()
        text = text.replace("```json", "").replace("```", "").strip()
        result = json.loads(text)
        result["confidence"] = max(0.0, min(1.0, float(result.get("confidence", 0.0))))
        return result
    except Exception as e:
        return {
            "interchangeable": False,
            "confidence": 0.0,
            "reason": f"AI analysis failed: {str(e)[:80]}",
        }
