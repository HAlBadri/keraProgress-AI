"""Extract selected Pentacam report fields from text (PDF text layer or OCR)."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

import fitz  # PyMuPDF


@dataclass
class ExtractionResult:
    """Structured output for one document."""

    source: Path
    asti_dpt: str | None = None
    asti_raw: str | None = None
    duennste_stelle_um: str | None = None
    duennste_raw: str | None = None
    k_max_vorderfl_d: str | None = None
    k_max_vorderfl_raw: str | None = None
    kmax_topometric_d: str | None = None
    kmax_topometric_raw: str | None = None
    patient_id: str | None = None
    birth_date: str | None = None
    measurement_date: str | None = None
    age_years: int | None = None
    notes: list[str] = field(default_factory=list)
    text_sample: str | None = None

    def summary_lines(self) -> list[str]:
        lines = [f"Quelle: {self.source}"]
        
        if self.patient_id:
            lines.append(f"Patient ID: {self.patient_id}")
        if self.birth_date:
            age_str = f" (Alter: {self.age_years} Jahre)" if self.age_years is not None else ""
            lines.append(f"Geburtsdatum: {self.birth_date}{age_str}")
        if self.measurement_date:
            lines.append(f"Untersuchungsdatum: {self.measurement_date}")
        
        if self.asti_dpt is not None:
            lines.append(f"Asti (Cornea Vorderfläche): {self.asti_dpt} Dpt")
        elif self.asti_raw:
            lines.append(f"Asti (roh): {self.asti_raw}")
        else:
            lines.append("Asti (Cornea Vorderfläche): nicht gefunden")

        k_ant = self.kmax_anterior_dpt()
        if k_ant is not None:
            src = "Topometric" if self.kmax_topometric_d else "Vorderfl."
            lines.append(f"Kmax (anterior, {src}): {k_ant} D")
        elif self.kmax_topometric_raw or self.k_max_vorderfl_raw:
            lines.append(
                f"Kmax (anterior, roh): {self.kmax_topometric_raw or self.k_max_vorderfl_raw}"
            )
        else:
            lines.append("Kmax (anterior): nicht gefunden")

        if self.duennste_stelle_um is not None:
            lines.append(f"Dünnste Stelle: {self.duennste_stelle_um} µm")
        elif self.duennste_raw:
            lines.append(f"Dünnste Stelle (roh): {self.duennste_raw}")
        else:
            lines.append("Dünnste Stelle: nicht gefunden")

        for n in self.notes:
            lines.append(f"Hinweis: {n}")
        return lines

    def kmax_anterior_dpt(self) -> str | None:
        """Prefer Topometric 'Kmax (Front)' / Km; else Cornea Vorderfläche K Max."""
        if self.kmax_topometric_d is not None:
            return self.kmax_topometric_d
        return self.k_max_vorderfl_d


def _normalize_decimal(s: str) -> str:
    return s.replace(",", ".").strip()


def _pdf_text(path: Path) -> str:
    doc = fitz.open(path)
    parts: list[str] = []
    try:
        for page in doc:
            parts.append(page.get_text("text"))
    finally:
        doc.close()
    return "\n".join(parts)


def _ocr_image(path: Path, lang: str = "deu+eng") -> str:
    try:
        import pytesseract
        from PIL import Image
    except ImportError as e:
        raise RuntimeError(
            "OCR-Anforderungen fehlen. Installieren Sie das Extra: pip install '.[ocr]' "
            "und stellen Sie sicher, dass Tesseract (https://github.com/tesseract-ocr/tesseract) installiert ist."
        ) from e

    img = Image.open(path)
    return pytesseract.image_to_string(img, lang=lang)


def _ocr_pdf_page_images(path: Path, lang: str = "deu+eng", dpi: int = 200) -> str:
    """Rasterize PDF pages and OCR (for scans without a text layer)."""
    try:
        import pytesseract
    except ImportError as e:
        raise RuntimeError(
            "OCR-Anforderungen fehlen. pip install '.[ocr]' und Tesseract-Systempaket."
        ) from e

    doc = fitz.open(path)
    parts: list[str] = []
    try:
        mat = fitz.Matrix(dpi / 72, dpi / 72)
        for page in doc:
            pix = page.get_pixmap(matrix=mat, alpha=False)
            from PIL import Image
            import io

            img = Image.open(io.BytesIO(pix.tobytes("png")))
            parts.append(pytesseract.image_to_string(img, lang=lang))
    finally:
        doc.close()
    return "\n".join(parts)


_VORDERFLAECH_MARKERS = (
    "cornea vorderfläche",
    "cornea vorderflache",
    "vorderfläche",
    "vorderflache",
)

_RUECK_MARKERS = (
    "cornea rückfläche",
    "cornea rueckflache",
    "rückfläche",
    "rueckflache",
    "hinterfläche",
    "hinterflache",
    "belin",
    "4 maps refractive",
    "scheimpflug",
)


def _slice_vorderflaeche_block(text: str) -> str | None:
    lower = text.lower()
    start = -1
    for m in _VORDERFLAECH_MARKERS:
        i = lower.find(m)
        if i != -1 and (start == -1 or i < start):
            start = i
    if start == -1:
        return None
    tail = text[start:]
    lower_tail = tail.lower()
    end_rel = len(tail)
    for marker in _RUECK_MARKERS:
        j = lower_tail.find(marker, 1)
        if j != -1:
            end_rel = min(end_rel, j)
    return tail[:end_rel]


_ASTI_PATTERNS = (
    # "Asti" or "Ast" near diopter value - handle OCR brackets
    re.compile(r"\bAsti?\b\s*[:\.]?\s*\[?\s*([+-]?\d+[,.]?\d*)\s*\]?\s*(?:D|dpt|Dpt)?", re.IGNORECASE),
    re.compile(r"\bAst\b\s*[:\.]?\s*\[?\s*([+-]?\d+[,.]?\d*)\s*\]?\s*(?:D|dpt|Dpt)?", re.IGNORECASE),
    re.compile(r"Astigmatismus\s*[:\.]?\s*\[?\s*([+-]?\d+[,.]?\d*)\s*\]?", re.IGNORECASE),
    # Standalone value followed by dpt in Vorderfläche context
    re.compile(r"(?:^|\n)\s*([+-]?\d+[,.]?\d*)\s+dpt", re.IGNORECASE | re.MULTILINE),
)


def _extract_asti_from_block(block: str) -> tuple[str | None, str | None]:
    for pat in _ASTI_PATTERNS:
        m = pat.search(block)
        if m:
            raw = m.group(1)
            return _normalize_decimal(raw), raw
    return None, None


_DUENNSTE_PATTERNS = (
    re.compile(
        r"Dünnste\s*Stelle\s*[:\.]?\s*\[?\s*([0-9]+[,.]?[0-9]*)\s*\]?\s*(?:µm|um|μm|pm)?",
        re.IGNORECASE,
    ),
    re.compile(
        r"Dunnste\s*Stelle\s*[:\.]?\s*\[?\s*([0-9]+[,.]?[0-9]*)\s*\]?\s*(?:µm|um|μm|pm)?",
        re.IGNORECASE,
    ),
    # OCR error: "E17" instead of "517" - handle [E17um pattern
    re.compile(
        r"Dünnste\s*Stelle\s*[:\.]?\s*[©®]?\s*\[?\s*[EeS]?([0-9]{2,3})\s*\]?\s*(?:µm|um|μm|pm)?",
        re.IGNORECASE,
    ),
    re.compile(
        r"Thinnest\s*(?:location|point|Pachy)?\s*[:\.]?\s*\[?\s*([0-9]+[,.]?[0-9]*)\s*\]?\s*(?:µm|um|μm|pm)?",
        re.IGNORECASE,
    ),
    # Standalone value with pm/um (OCR error for µm)
    re.compile(
        r"\[?\s*([45][0-9]{2})\s*\]?\s*(?:µm|um|μm|pm)\b",
        re.IGNORECASE,
    ),
)


def _extract_duennste(text: str) -> tuple[str | None, str | None]:
    # First try to find OCR error pattern like "E17um" which should be "517um"
    ocr_error_pat = re.compile(
        r"Dünnste\s*Stelle\s*[:\.]?\s*[©®]?\s*\[?\s*[EeS]([0-9]{2})\s*\]?\s*(?:µm|um|μm|pm)?",
        re.IGNORECASE,
    )
    m = ocr_error_pat.search(text)
    if m:
        # Prepend "5" to fix OCR error (E17 -> 517)
        raw = "5" + m.group(1)
        return raw, raw
    
    for pat in _DUENNSTE_PATTERNS:
        m = pat.search(text)
        if m:
            raw = m.group(1)
            return _normalize_decimal(raw), raw
    return None, None


# K Max (Vorderfl.): anchored patterns safe on full document - handle OCR brackets and spaces
_K_MAX_VORDERFL_ANCHORED = (
    # Handle "K Max (Vorderfl): 55.6 apt" - standard format with parentheses
    re.compile(
        r"K\s*Max\s*\(\s*Vorderfl[^)]*\)\s*[:\.]?\s*([+-]?\d+[,.]?\d*)\s*(?:D|dpt|Dpt|apt)",
        re.IGNORECASE,
    ),
    # Handle "K Max [Vorderfl.}: 57.5 dpt" - OCR may have } instead of :
    re.compile(
        r"K\s*Max\s*\[?\s*\(?Vorderfl[^\]]*\.?\]?\s*\}?\s*:?\s*([+-]?\d+[,.]?\d*)\s*(?:D|dpt|Dpt|apt)",
        re.IGNORECASE,
    ),
    re.compile(
        r"K\s*Max\s+Vorderfl\.?\s*[:\.\}]?\s*\[?\s*([+-]?\d+[,.]?\d*)\s*\]?\s*(?:D|dpt|Dpt|apt)?",
        re.IGNORECASE,
    ),
    re.compile(
        r"Kmax\s*\[?\s*\(?Vorderfl[^\]]*\.?\]?\s*\}?\s*:?\s*([+-]?\d+[,.]?\d*)\s*(?:D|dpt|Dpt|apt)",
        re.IGNORECASE,
    ),
)

# Looser: only inside Cornea-Vorderfläche block (avoids posterior K Max on full page)
_K_MAX_IN_VORDERFL_BLOCK = (
    re.compile(
        r"\bK\s*Max\b\s*[:\.\}]?\s*\[?\s*([+-]?\d+[,.]?\d*)\s*\]?\s*(?:D|dpt|Dpt)?",
        re.IGNORECASE,
    ),
)


_TOPOMETRIC_START = (
    "topometric",
    "topometrie",
    "topography",
)

_TOPOMETRIC_END = (
    "cornea vorderfläche",
    "cornea vorderflache",
    "scheimpflug",
    "belin",
    "pachymetry",
    "pachymetrie",
    "4 maps",
    "zernike",
)


def _slice_topometric_block(text: str) -> str | None:
    lower = text.lower()
    start = -1
    for m in _TOPOMETRIC_START:
        i = lower.find(m)
        if i != -1 and (start == -1 or i < start):
            start = i
    if start == -1:
        return None
    tail = text[start:]
    lower_tail = tail.lower()
    end_rel = len(tail)
    for marker in _TOPOMETRIC_END:
        j = lower_tail.find(marker, 1)
        if j != -1:
            end_rel = min(end_rel, j)
    return tail[:end_rel]


# Topometric / English exports: Kmax (Front), Km (careful), K max front
_KMAX_FRONT_TOPOMETRIC = (
    re.compile(
        r"K\s*max\s*\(\s*Front\s*\)\s*[:\.]?\s*([+-]?\d+[,.]?\d*)\s*(?:D|dpt)?",
        re.IGNORECASE,
    ),
    re.compile(
        r"Kmax\s*\(\s*Front\s*\)\s*[:\.]?\s*([+-]?\d+[,.]?\d*)\s*(?:D|dpt)?",
        re.IGNORECASE,
    ),
    re.compile(
        r"K\s*max\s*Front\s*[:\.]?\s*([+-]?\d+[,.]?\d*)\s*(?:D|dpt)?",
        re.IGNORECASE,
    ),
    # "Km" as label (short) — require digit after to reduce false positives
    re.compile(
        r"\bKm\b\s*[:\.]?\s*([+-]?\d+[,.]?\d*)\s*(?:D|dpt)?",
        re.IGNORECASE,
    ),
)


def _extract_kmax_front_topometric(block: str | None, full_text: str) -> tuple[str | None, str | None]:
    if block:
        for pat in _KMAX_FRONT_TOPOMETRIC:
            m = pat.search(block)
            if m:
                raw = m.group(1)
                return _normalize_decimal(raw), raw
    for pat in _KMAX_FRONT_TOPOMETRIC:
        m = pat.search(full_text)
        if m:
            raw = m.group(1)
            return _normalize_decimal(raw), raw
    return None, None


def _extract_k_max_vorderfl(block: str | None, full_text: str) -> tuple[str | None, str | None]:
    if block:
        for pat in _K_MAX_VORDERFL_ANCHORED:
            m = pat.search(block)
            if m:
                raw = m.group(1)
                return _normalize_decimal(raw), raw
        for pat in _K_MAX_IN_VORDERFL_BLOCK:
            m = pat.search(block)
            if m:
                raw = m.group(1)
                return _normalize_decimal(raw), raw
    for pat in _K_MAX_VORDERFL_ANCHORED:
        m = pat.search(full_text)
        if m:
            raw = m.group(1)
            return _normalize_decimal(raw), raw
    return None, None


# Patient metadata patterns
_PATIENT_ID_PATTERN = re.compile(r"ID\s*[:\.]?\s*\[?\s*([0-9]+)\s*\]?", re.IGNORECASE)
_BIRTH_DATE_PATTERN = re.compile(r"Geb\.?\s*Datum\s*[:\.]?\s*\[?\s*(\d{1,2}\.\d{1,2}\.\d{4})\s*\]?", re.IGNORECASE)
_MEASUREMENT_DATE_PATTERN = re.compile(r"Unt\.?\s*Datum\s*[:\.]?\s*\[?\s*(\d{1,2}\.\d{1,2}\.\d{4})\s*\]?", re.IGNORECASE)


def _extract_patient_id(text: str) -> str | None:
    """Extract patient ID from text."""
    m = _PATIENT_ID_PATTERN.search(text)
    if m:
        return m.group(1).strip()
    return None


def _extract_birth_date(text: str) -> str | None:
    """Extract birth date (Geb. Datum) from text."""
    m = _BIRTH_DATE_PATTERN.search(text)
    if m:
        return m.group(1).strip()
    return None


def _extract_measurement_date(text: str) -> str | None:
    """Extract measurement date (Unt. Datum) from text."""
    m = _MEASUREMENT_DATE_PATTERN.search(text)
    if m:
        return m.group(1).strip()
    return None


def _calculate_age(birth_date_str: str, measurement_date_str: str) -> int | None:
    """Calculate age in years from birth date to measurement date (DD.MM.YYYY format)."""
    try:
        from datetime import datetime
        birth = datetime.strptime(birth_date_str, "%d.%m.%Y")
        measurement = datetime.strptime(measurement_date_str, "%d.%m.%Y")
        age = measurement.year - birth.year
        # Adjust if birthday hasn't occurred yet this year
        if (measurement.month, measurement.day) < (birth.month, birth.day):
            age -= 1
        return age
    except (ValueError, AttributeError):
        return None


def extract_from_text(text: str, source: Path | None = None) -> ExtractionResult:
    src = source or Path("-")
    res = ExtractionResult(source=src)
    
    # Extract patient metadata
    res.patient_id = _extract_patient_id(text)
    res.birth_date = _extract_birth_date(text)
    res.measurement_date = _extract_measurement_date(text)
    
    # Calculate age if both dates are available
    if res.birth_date and res.measurement_date:
        res.age_years = _calculate_age(res.birth_date, res.measurement_date)
    
    block = _slice_vorderflaeche_block(text)
    if block:
        ad, ar = _extract_asti_from_block(block)
        res.asti_dpt, res.asti_raw = ad, ar
    if res.asti_dpt is None:
        # fallback: whole document
        ad, ar = _extract_asti_from_block(text)
        res.asti_dpt, res.asti_raw = ad, ar

    km, kmr = _extract_k_max_vorderfl(block, text)
    res.k_max_vorderfl_d, res.k_max_vorderfl_raw = km, kmr

    topo = _slice_topometric_block(text)
    kt, ktr = _extract_kmax_front_topometric(topo, text)
    res.kmax_topometric_d, res.kmax_topometric_raw = kt, ktr

    du, dr = _extract_duennste(text)
    res.duennste_stelle_um, res.duennste_raw = du, dr

    if not text.strip():
        res.notes.append(
            "Kein erkennbarer Text — gescannte PDF/JPEG: in der Web-Oberfläche 'OCR erzwingen' aktivieren."
        )
    return res


def load_text(
    path: Path,
    *,
    force_ocr: bool = False,
    ocr_lang: str = "deu+eng",
) -> tuple[str, list[str]]:
    """Return (text, notes)."""
    notes: list[str] = []
    suffix = path.suffix.lower()
    if suffix in {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp", ".webp"}:
        text = _ocr_image(path, lang=ocr_lang)
        notes.append("Eingabe war Bilddatei — OCR verwendet.")
        return text, notes

    if suffix == ".pdf":
        text = _pdf_text(path)
        if force_ocr or (len(text.strip()) < 80):
            if force_ocr:
                notes.append("PDF mit erzwungenem OCR neu eingelesen (Raster+OCR).")
            else:
                notes.append("Wenig Text in PDF — automatisch OCR auf Raster ausgeführt.")
            text = _ocr_pdf_page_images(path, lang=ocr_lang)
        return text, notes

    raise ValueError(f"Nicht unterstütztes Format: {suffix}")


def extract_file(
    path: Path,
    *,
    force_ocr: bool = False,
    ocr_lang: str = "deu+eng",
    debug_text: bool = False,
    text_max_chars: int = 4000,
) -> ExtractionResult:
    text, notes = load_text(path, force_ocr=force_ocr, ocr_lang=ocr_lang)
    r = extract_from_text(text, source=path.resolve())
    r.notes.extend(notes)
    if debug_text:
        sample = text.strip().replace("\r", "")
        if len(sample) > text_max_chars:
            sample = sample[:text_max_chars] + "\n… [gekürzt]"
        r.text_sample = sample
    return r


def extract_paths(paths: Iterable[Path], **kwargs) -> list[ExtractionResult]:
    return [extract_file(p, **kwargs) for p in paths]


def parse_optional_float(s: str | None) -> float | None:
    if s is None or not str(s).strip():
        return None
    try:
        return float(str(s).replace(",", ".").strip())
    except ValueError:
        return None


def extraction_to_metrics(r: ExtractionResult) -> dict[str, float | None]:
    """Normalized scalars for progression math (None if missing)."""
    return {
        "kmax_front_d": parse_optional_float(r.kmax_anterior_dpt()),
        "asti_dpt": parse_optional_float(r.asti_dpt),
        "pachy_um": parse_optional_float(r.duennste_stelle_um),
    }
