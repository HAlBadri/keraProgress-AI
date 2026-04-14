"""JSON API for four-PDF progression analysis and confirm."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, File, Form, Query, UploadFile

from kera_progress.models import ConfirmRequest, ConfirmResponse
from kera_progress.progression import analyze_four_slots, confirm_analysis
from kera_progress.storage import save_confirm_request
from kera_progress.validation import FourSlotPaths

router = APIRouter(prefix="/api/v1", tags=["progression"])


async def _save_upload(upload: Optional[UploadFile], suffix: str) -> Optional[Path]:
    if upload is None or not upload.filename:
        return None
    data = await upload.read()
    if not data:
        return None
    suf = Path(upload.filename).suffix.lower() or suffix
    with tempfile.NamedTemporaryFile(delete=False, suffix=suf) as tf:
        tf.write(data)
        return Path(tf.name)


@router.post("/analyze")
async def api_analyze(
    od_baseline: Optional[UploadFile] = File(None),
    od_followup: Optional[UploadFile] = File(None),
    os_baseline: Optional[UploadFile] = File(None),
    os_followup: Optional[UploadFile] = File(None),
    force_ocr: bool = Form(False),
    ocr_lang: str = Form("deu+eng"),
    include_text_sample: bool = Form(False),
):
    paths_tmp: list[Path] = []
    try:
        p_od_bl = await _save_upload(od_baseline, ".pdf")
        p_od_fu = await _save_upload(od_followup, ".pdf")
        p_os_bl = await _save_upload(os_baseline, ".pdf")
        p_os_fu = await _save_upload(os_followup, ".pdf")
        for p in (p_od_bl, p_od_fu, p_os_bl, p_os_fu):
            if p is not None:
                paths_tmp.append(p)

        fp = FourSlotPaths(
            od_baseline=p_od_bl,
            od_followup=p_od_fu,
            os_baseline=p_os_bl,
            os_followup=p_os_fu,
        )
        result = analyze_four_slots(
            fp,
            force_ocr=force_ocr,
            ocr_lang=(ocr_lang or "deu+eng").strip(),
            include_text_sample=include_text_sample,
        )
        return result.model_dump()
    finally:
        for p in paths_tmp:
            p.unlink(missing_ok=True)


@router.post("/confirm", response_model=ConfirmResponse)
def api_confirm(
    body: ConfirmRequest,
    persist: bool = Query(False, description="If true, append visits to local SQLite"),
) -> ConfirmResponse:
    out = confirm_analysis(body)
    if persist:
        try:
            ids = save_confirm_request(body)
            out.stored_visit_ids = ids
        except Exception as e:
            out.warnings.append(f"SQLite speichern fehlgeschlagen: {e}")
    return out
