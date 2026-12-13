"""Orchestrate normalization, deduplication, scoring and eligibility."""

from __future__ import annotations

from typing import Any

from .dedupe import deduplicate_records
from .eligibility import apply_eligibility
from .normalize import normalize_record
from .scoring import score_prospect


def run_pipeline(
    records: list[dict[str, Any]],
    icp: dict[str, Any],
    scoring_config: dict[str, Any],
) -> tuple[list[dict[str, Any]], int]:
    normalized = [normalize_record(record) for record in records]
    deduplicated, duplicate_count = deduplicate_records(normalized)
    scored = [score_prospect(row, icp, scoring_config) for row in deduplicated]
    qualified = [apply_eligibility(row, icp, scoring_config) for row in scored]
    return qualified, duplicate_count
