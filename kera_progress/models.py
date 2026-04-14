"""Pydantic models for progression API and Streamlit."""

from __future__ import annotations

from typing import Any, Literal, Optional

from pydantic import BaseModel, Field


class VisitValues(BaseModel):
    """User-verified or extracted scalars for one Pentacam visit."""

    kmax_front_d: Optional[float] = None
    asti_dpt: Optional[float] = None
    pachy_um: Optional[float] = None


class VisitExtractionPayload(BaseModel):
    """One PDF slot after extraction (for verification UI)."""

    filename: Optional[str] = None
    kmax_front_d: Optional[float] = None
    kmax_front_raw: Optional[str] = None
    kmax_source: Literal["topometric", "vorderflaeche", "none"] = "none"
    asti_dpt: Optional[float] = None
    asti_raw: Optional[str] = None
    pachy_um: Optional[float] = None
    pachy_raw: Optional[str] = None
    notes: list[str] = Field(default_factory=list)
    text_sample: Optional[str] = None


class EyePairPayload(BaseModel):
    baseline: Optional[VisitExtractionPayload] = None
    followup: Optional[VisitExtractionPayload] = None


class AnalysisResponse(BaseModel):
    """JSON for Data Verification + downstream Confirm."""

    eyes: dict[str, EyePairPayload] = Field(
        default_factory=lambda: {"od": EyePairPayload(), "os": EyePairPayload()}
    )
    warnings: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)


class ConfirmEyePair(BaseModel):
    baseline: Optional[VisitValues] = None
    followup: Optional[VisitValues] = None


class ConfirmRequest(BaseModel):
    patient_id: Optional[str] = None
    od: Optional[ConfirmEyePair] = None
    os: Optional[ConfirmEyePair] = None
    baseline_date_iso: Optional[str] = None
    followup_date_iso: Optional[str] = None


class DeltaBlock(BaseModel):
    dkmax_d: Optional[float] = None
    dasti_dpt: Optional[float] = None
    dpachy_um: Optional[float] = None
    dpachy_pct: Optional[float] = None


class GBAResult(BaseModel):
    eligible: bool = False
    within_12_months: Optional[bool] = None
    criteria_met: list[str] = Field(default_factory=list)
    human_readable: list[str] = Field(default_factory=list)


class EyeConfirmResult(BaseModel):
    deltas: Optional[DeltaBlock] = None
    g_ba: Optional[GBAResult] = None


class ConfirmResponse(BaseModel):
    eyes: dict[str, EyeConfirmResult] = Field(default_factory=dict)
    stored_visit_ids: list[int] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


def extraction_result_to_payload(
    r: Any,
    *,
    include_text_sample: bool = False,
    text_max_chars: int = 1200,
) -> VisitExtractionPayload:
    """Map kera_progress.extract.ExtractionResult to VisitExtractionPayload."""
    from kera_progress.extract import ExtractionResult, parse_optional_float

    assert isinstance(r, ExtractionResult)
    src: Literal["topometric", "vorderflaeche", "none"] = "none"
    if r.kmax_topometric_d is not None:
        src = "topometric"
    elif r.k_max_vorderfl_d is not None:
        src = "vorderflaeche"
    ts = None
    if include_text_sample and r.text_sample:
        ts = r.text_sample[:text_max_chars]
    return VisitExtractionPayload(
        filename=str(r.source.name) if r.source else None,
        kmax_front_d=parse_optional_float(r.kmax_anterior_dpt()),
        kmax_front_raw=r.kmax_topometric_raw or r.k_max_vorderfl_raw,
        kmax_source=src,
        asti_dpt=parse_optional_float(r.asti_dpt),
        asti_raw=r.asti_raw,
        pachy_um=parse_optional_float(r.duennste_stelle_um),
        pachy_raw=r.duennste_raw,
        notes=list(r.notes),
        text_sample=ts,
    )
