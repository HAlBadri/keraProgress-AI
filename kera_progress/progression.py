"""Orchestrate four-slot extraction and post-confirm deltas + G-BA."""

from __future__ import annotations

from pathlib import Path

from kera_progress.deltas import compute_deltas
from kera_progress.extract import extract_file
from kera_progress.g_ba import evaluate_progression
from kera_progress.models import (
    AnalysisResponse,
    ConfirmRequest,
    ConfirmResponse,
    EyeConfirmResult,
    EyePairPayload,
    extraction_result_to_payload,
)
from kera_progress.validation import FourSlotPaths, validate_four_slots


def analyze_four_slots(
    paths: FourSlotPaths,
    *,
    force_ocr: bool = False,
    ocr_lang: str = "deu+eng",
    include_text_sample: bool = False,
) -> AnalysisResponse:
    errors, warnings = validate_four_slots(paths)
    out = AnalysisResponse(warnings=warnings, errors=list(errors))
    if errors:
        return out

    slots: list[tuple[str, str, Path]] = []
    if paths.od_baseline:
        slots.append(("od", "baseline", paths.od_baseline))
    if paths.od_followup:
        slots.append(("od", "followup", paths.od_followup))
    if paths.os_baseline:
        slots.append(("os", "baseline", paths.os_baseline))
    if paths.os_followup:
        slots.append(("os", "followup", paths.os_followup))

    for eye, visit, p in slots:
        try:
            r = extract_file(
                p,
                force_ocr=force_ocr,
                ocr_lang=ocr_lang,
                debug_text=include_text_sample,
            )
            r.source = Path(p.name)
            pl = extraction_result_to_payload(r, include_text_sample=include_text_sample)
        except Exception as e:
            out.errors.append(f"{eye.upper()} {visit}: {e}")
            continue
        pair = out.eyes.setdefault(eye, EyePairPayload())
        if visit == "baseline":
            pair.baseline = pl
        else:
            pair.followup = pl

    return out


def confirm_analysis(req: ConfirmRequest) -> ConfirmResponse:
    """Recompute deltas and G-BA from user-confirmed values."""
    out = ConfirmResponse()
    for eye in ("od", "os"):
        cp = req.od if eye == "od" else req.os
        if cp is None or cp.baseline is None or cp.followup is None:
            continue
        bl, fu = cp.baseline, cp.followup
        d = compute_deltas(bl, fu)
        g = evaluate_progression(
            bl,
            fu,
            d,
            baseline_date_iso=req.baseline_date_iso,
            followup_date_iso=req.followup_date_iso,
        )
        out.eyes[eye] = EyeConfirmResult(deltas=d, g_ba=g)
    return out
