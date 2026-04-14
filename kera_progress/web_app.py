"""FastAPI web UI for Pentacam PDF/image extraction."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from kera_progress.api_progression import router as progression_router
from kera_progress.extract import extract_file

_TEMPLATES = Path(__file__).resolve().parent / "templates"
templates = Jinja2Templates(directory=str(_TEMPLATES))

app = FastAPI(title="KeraProgress-AI", version="0.1.0")
app.include_router(progression_router)


@app.get("/", response_class=HTMLResponse)
async def index(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "result": None,
            "error": None,
            "filename": None,
        },
    )


@app.post("/extract", response_class=HTMLResponse)
async def extract(
    request: Request,
    file: UploadFile = File(...),
    force_ocr: bool = Form(False),
    show_debug_text: bool = Form(False),
    ocr_lang: str = Form("deu+eng"),
) -> HTMLResponse:
    raw_name = file.filename or "upload"
    suffix = Path(raw_name).suffix.lower()
    if suffix not in {
        ".pdf",
        ".jpg",
        ".jpeg",
        ".png",
        ".tif",
        ".tiff",
        ".bmp",
        ".webp",
    }:
        return templates.TemplateResponse(
            request,
            "index.html",
            {
                "result": None,
                "error": f"Dateityp nicht unterstützt: {suffix or '(leer)'}",
                "filename": raw_name,
            },
            status_code=400,
        )

    tmp_path: Optional[Path] = None
    try:
        body = await file.read()
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix or ".pdf") as tf:
            tf.write(body)
            tmp_path = Path(tf.name)
        r = extract_file(
            tmp_path,
            force_ocr=force_ocr,
            ocr_lang=ocr_lang.strip() or "deu+eng",
            debug_text=show_debug_text,
        )
        r.source = Path(raw_name)
        return templates.TemplateResponse(
            request,
            "index.html",
            {
                "result": r,
                "error": None,
                "filename": raw_name,
            },
        )
    except Exception as e:
        return templates.TemplateResponse(
            request,
            "index.html",
            {
                "result": None,
                "error": str(e),
                "filename": raw_name,
            },
            status_code=500,
        )
    finally:
        if tmp_path is not None:
            tmp_path.unlink(missing_ok=True)


def run() -> None:
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
