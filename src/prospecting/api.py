"""Optional FastAPI endpoint for a Clay HTTP/API handoff.

Install with: pip install -e '.[api]'
Run with: uvicorn prospecting.api:app --reload
"""

from __future__ import annotations

import os
import secrets
from typing import Any

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

from .accounts import aggregate_accounts
from .config import load_default_configs
from .pipeline import run_pipeline

app = FastAPI(
    title="Clay Prospect Scoring API",
    description="Scores prospect records and returns outbound eligibility. No email is sent.",
    version="1.0.0",
)


class ScoreRequest(BaseModel):
    records: list[dict[str, Any]]


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "prospect-scoring-api"}


@app.post("/score")
def score_records(
    request: ScoreRequest,
    x_api_key: str | None = Header(default=None),
) -> dict[str, Any]:
    if not request.records:
        raise HTTPException(status_code=422, detail="records must contain at least one prospect")
    if len(request.records) > 500:
        raise HTTPException(status_code=413, detail="A maximum of 500 records is allowed per request")

    expected_key = os.getenv("PIPELINE_API_KEY", "").strip()
    if not expected_key:
        raise HTTPException(status_code=503, detail="Set PIPELINE_API_KEY before enabling the scoring endpoint")
    if not secrets.compare_digest(x_api_key or "", expected_key):
        raise HTTPException(status_code=401, detail="Invalid or missing API key")

    icp, scoring_config = load_default_configs()
    scored, duplicate_count = run_pipeline(request.records, icp, scoring_config)
    ready = [row for row in scored if row["outbound_eligible"]]
    accounts = aggregate_accounts(scored)
    return {
        "input_count": len(request.records),
        "unique_count": len(scored),
        "duplicates_removed": duplicate_count,
        "account_count": len(accounts),
        "outbound_ready_count": len(ready),
        "accounts": accounts,
        "records": scored,
        "outbound_ready": ready,
    }
