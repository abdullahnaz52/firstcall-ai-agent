from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, field_validator
from typing import Optional

from .agent import run_lookup

app = FastAPI(
    title="HVAC Procurement Agent",
    description="Multi-vendor HVAC parts lookup with AI-assisted interchangeability analysis",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten in production
    allow_methods=["*"],
    allow_headers=["*"],
)


class LookupRequest(BaseModel):
    part_number: str
    manufacturer: Optional[str] = None

    @field_validator("part_number")
    @classmethod
    def part_number_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("part_number must not be empty")
        return v.strip()


class LookupResponse(BaseModel):
    part_number: str
    manufacturer: Optional[str]
    normalization: Optional[str]
    vendor_errors: list[str]
    matches: list[dict]
    best_price_vendor: Optional[str]
    best_price: Optional[str]
    best_oem_vendor: Optional[str]


@app.post("/lookup", response_model=LookupResponse)
def lookup(req: LookupRequest):
    """
    Look up a part number across all configured vendors.
    Always returns partial results — never fails entirely due to a single vendor outage.
    """
    result = run_lookup(req.part_number, req.manufacturer)
    return result


@app.get("/health")
def health():
    """Simple health check."""
    return {"status": "ok"}
