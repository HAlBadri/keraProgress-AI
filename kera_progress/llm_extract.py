"""Extract Pentacam fields using LLM vision APIs for better accuracy."""

from __future__ import annotations

import base64
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import fitz  # PyMuPDF


@dataclass
class LLMExtractionResult:
    """Structured output from LLM extraction."""
    patient_id: str | None = None
    birth_date: str | None = None
    age_years: int | None = None
    exam_date: str | None = None
    eye: str | None = None
    asti_dpt: str | None = None
    duennste_stelle_um: str | None = None
    k_max_vorderfl_d: str | None = None
    raw_response: str | None = None
    error: str | None = None
    
    def summary_lines(self) -> list[str]:
        lines = []
        if self.patient_id:
            lines.append(f"ID: {self.patient_id}")
        if self.birth_date:
            lines.append(f"Geb. Datum: {self.birth_date}")
        if self.age_years is not None:
            lines.append(f"Alter: {self.age_years} Jahre")
        if self.exam_date:
            lines.append(f"Unt. Datum: {self.exam_date}")
        if self.eye:
            lines.append(f"Auge: {self.eye}")
        if self.asti_dpt:
            lines.append(f"Asti: {self.asti_dpt} dpt")
        if self.duennste_stelle_um:
            lines.append(f"Dünnste Stelle: {self.duennste_stelle_um} µm")
        if self.k_max_vorderfl_d:
            lines.append(f"K Max (Vorderfl.): {self.k_max_vorderfl_d} dpt")
        if self.error:
            lines.append(f"Error: {self.error}")
        return lines
    
    def to_table(self) -> str:
        """Return a formatted table of the extracted values."""
        rows = [
            ("Field", "Value"),
            ("Patient ID", self.patient_id or "Not found"),
            ("Date of Birth", self.birth_date or "Not found"),
            (
                "Age (years)",
                str(self.age_years) if self.age_years is not None else "Not found",
            ),
            ("Eye", self.eye or "Not found"),
            ("Examination Date", self.exam_date or "Not found"),
            ("Corneal Astigmatism", f"{self.asti_dpt} dpt" if self.asti_dpt else "Not found"),
            ("Thinnest Point", f"{self.duennste_stelle_um} µm" if self.duennste_stelle_um else "Not found"),
            ("K Max (Vorderfl.)", f"{self.k_max_vorderfl_d} dpt" if self.k_max_vorderfl_d else "Not found"),
        ]
        
        # Calculate column widths
        col1_width = max(len(row[0]) for row in rows)
        col2_width = max(len(row[1]) for row in rows)
        
        # Build table
        lines = []
        lines.append(f"| {'Field'.ljust(col1_width)} | {'Value'.ljust(col2_width)} |")
        lines.append(f"|{'-' * (col1_width + 2)}|{'-' * (col2_width + 2)}|")
        for field, value in rows[1:]:
            lines.append(f"| {field.ljust(col1_width)} | {value.ljust(col2_width)} |")
        
        return "\n".join(lines)


EXTRACTION_PROMPT = """You are analyzing a Pentacam corneal topography scan report. 
Extract the following 7 fields from the image. Look for the German labels:

1. Patient ID (ID): A numeric identifier, usually 8 digits
2. Date of Birth (Geb. Datum): In DD.MM.YYYY format
3. Eye (Auge): Either "Links" (Left) or "Rechts" (Right)
4. Examination Date (Unt. Datum): In DD.MM.YYYY format
5. Corneal Astigmatism (Asti): IMPORTANT - Look in the "Cornea Vorderfläche" (anterior surface) section on the LEFT side of the document. Find the row with "Asti" label and extract the value in dpt. Do NOT use the value from "Cornea Rückfläche" (posterior surface) section.
6. Thinnest Point (Dünnste Stelle): Value in µm (micrometers), usually around 400-600
7. K Max (Vorderfl.): Maximum curvature of anterior surface, labeled "K Max (Vorderfl.)" or "K Max Vorderfl", value in dpt

IMPORTANT for Asti: The document has TWO Asti values - one for Vorderfläche (anterior/front) and one for Rückfläche (posterior/back). You MUST extract the Asti from "Cornea Vorderfläche" section only. This is typically a value between 1-10 dpt.

Return ONLY a JSON object with these exact keys (no markdown, no explanation):
{
  "patient_id": "value or null",
  "birth_date": "DD.MM.YYYY or null",
  "exam_date": "DD.MM.YYYY or null",
  "eye": "Links or Rechts or null",
  "asti_dpt": "numeric value or null",
  "duennste_stelle_um": "numeric value or null",
  "k_max_vorderfl_d": "numeric value or null"
}"""


def pdf_to_base64_image(pdf_path: Path, dpi: int = 200) -> str:
    """Convert first page of PDF to base64-encoded PNG image."""
    doc = fitz.open(pdf_path)
    page = doc[0]
    mat = fitz.Matrix(dpi / 72, dpi / 72)
    pix = page.get_pixmap(matrix=mat, alpha=False)
    img_bytes = pix.tobytes("png")
    doc.close()
    return base64.b64encode(img_bytes).decode("utf-8")


def extract_with_openai(pdf_path: Path, api_key: str | None = None) -> LLMExtractionResult:
    """Extract fields using OpenAI GPT-4 Vision API."""
    api_key = api_key or os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return LLMExtractionResult(error="OPENAI_API_KEY not set")
    
    try:
        import openai
    except ImportError:
        return LLMExtractionResult(error="openai package not installed. Run: pip install openai")
    
    client = openai.OpenAI(api_key=api_key)
    
    # Convert PDF to image
    img_base64 = pdf_to_base64_image(pdf_path)
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": EXTRACTION_PROMPT},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{img_base64}",
                                "detail": "high"
                            }
                        }
                    ]
                }
            ],
            max_tokens=500
        )
        
        raw_text = response.choices[0].message.content
        return _parse_llm_response(raw_text)
        
    except Exception as e:
        return LLMExtractionResult(error=f"OpenAI API error: {str(e)}")


def extract_with_anthropic(pdf_path: Path, api_key: str | None = None) -> LLMExtractionResult:
    """Extract fields using Anthropic Claude Vision API."""
    api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return LLMExtractionResult(error="ANTHROPIC_API_KEY not set")
    
    try:
        import anthropic
    except ImportError:
        return LLMExtractionResult(error="anthropic package not installed. Run: pip install anthropic")
    
    client = anthropic.Anthropic(api_key=api_key)
    
    # Convert PDF to image
    img_base64 = pdf_to_base64_image(pdf_path)
    
    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=500,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": "image/png",
                                "data": img_base64
                            }
                        },
                        {
                            "type": "text",
                            "text": EXTRACTION_PROMPT
                        }
                    ]
                }
            ]
        )
        
        raw_text = response.content[0].text
        return _parse_llm_response(raw_text)
        
    except Exception as e:
        return LLMExtractionResult(error=f"Anthropic API error: {str(e)}")


def extract_with_openai_compat(
    pdf_path: Path,
    max_retries: int = 3,
    api_key: str | None = None,
    base_url: str | None = None,
) -> LLMExtractionResult:
    """Extract fields via an OpenAI-SDK-compatible HTTP API (custom base URL).

    Configure with ``OPENAI_COMPAT_API_KEY`` and ``OPENAI_COMPAT_BASE_URL``,
    or pass ``api_key`` / ``base_url`` explicitly. The base URL must match what
    your gateway expects (often includes a ``/v1/`` or similar path suffix).
    """
    import time

    api_key = api_key or os.environ.get("OPENAI_COMPAT_API_KEY")
    if not api_key:
        return LLMExtractionResult(error="OPENAI_COMPAT_API_KEY not set")

    base_url = base_url or os.environ.get("OPENAI_COMPAT_BASE_URL")
    if not base_url:
        return LLMExtractionResult(error="OPENAI_COMPAT_BASE_URL not set")

    try:
        import openai
    except ImportError:
        return LLMExtractionResult(error="openai package not installed. Run: pip install openai")

    client = openai.OpenAI(api_key=api_key, base_url=base_url)
    
    # Convert PDF to image
    img_base64 = pdf_to_base64_image(pdf_path)
    
    last_error = None
    for attempt in range(max_retries):
        try:
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": EXTRACTION_PROMPT},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{img_base64}",
                                    "detail": "high"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=500,
                timeout=60.0  # 60 second timeout
            )
            
            # Check if we got a valid response
            if response.choices and response.choices[0].message.content:
                raw_text = response.choices[0].message.content
                result = _parse_llm_response(raw_text)
                if not result.error:
                    return result
                last_error = result.error
            else:
                last_error = "Empty response from API"
            
            # Wait before retry
            if attempt < max_retries - 1:
                time.sleep(2)
                
        except Exception as e:
            last_error = f"OpenAI-compatible API error: {str(e)}"
            if attempt < max_retries - 1:
                time.sleep(2)

    return LLMExtractionResult(error=f"Failed after {max_retries} attempts. Last error: {last_error}")


def _parse_llm_response(raw_text: str) -> LLMExtractionResult:
    """Parse JSON response from LLM."""
    result = LLMExtractionResult(raw_response=raw_text)
    
    # Handle empty response
    if not raw_text or not raw_text.strip():
        result.error = "Empty response from LLM API"
        return result
    
    try:
        # Try to extract JSON from response (handle markdown code blocks)
        text = raw_text.strip()
        if text.startswith("```"):
            # Remove markdown code block
            lines = text.split("\n")
            text = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
        
        # Try to find JSON object in the response
        json_start = text.find("{")
        json_end = text.rfind("}") + 1
        if json_start != -1 and json_end > json_start:
            text = text[json_start:json_end]
        
        data = json.loads(text)
        
        result.patient_id = data.get("patient_id")
        result.birth_date = data.get("birth_date")
        result.exam_date = data.get("exam_date")
        result.eye = data.get("eye")
        result.asti_dpt = data.get("asti_dpt")
        result.duennste_stelle_um = data.get("duennste_stelle_um")
        result.k_max_vorderfl_d = data.get("k_max_vorderfl_d")
        
    except json.JSONDecodeError as e:
        result.error = f"Failed to parse JSON response: {e}. Raw: {raw_text[:200]}"
    
    return result


def extract_with_llm(pdf_path: Path, provider: str = "auto") -> LLMExtractionResult:
    """
    Extract fields using available LLM provider.

    Args:
        pdf_path: Path to the PDF file
        provider: ``"compat"`` (OpenAI-compatible gateway), ``"openai"``,
            ``"anthropic"``, or ``"auto"``. The alias ``"bayer"`` is accepted
            for ``"compat"``. For ``"auto"``, the first available configuration
            wins: OpenAI-compatible env pair, then ``OPENAI_API_KEY``, then
            ``ANTHROPIC_API_KEY``.
    """
    p = (provider or "auto").strip().lower()

    if p == "openai":
        return extract_with_openai(pdf_path)
    if p == "anthropic":
        return extract_with_anthropic(pdf_path)
    if p in ("compat", "bayer"):
        return extract_with_openai_compat(pdf_path)
    if p == "auto":
        if os.environ.get("OPENAI_COMPAT_API_KEY") and os.environ.get("OPENAI_COMPAT_BASE_URL"):
            return extract_with_openai_compat(pdf_path)
        if os.environ.get("OPENAI_API_KEY"):
            return extract_with_openai(pdf_path)
        if os.environ.get("ANTHROPIC_API_KEY"):
            return extract_with_anthropic(pdf_path)
        return LLMExtractionResult(
            error=(
                "No LLM credentials found. Set OPENAI_COMPAT_API_KEY and OPENAI_COMPAT_BASE_URL "
                "(OpenAI-compatible gateway), or OPENAI_API_KEY, or ANTHROPIC_API_KEY"
            )
        )
    return LLMExtractionResult(error=f"Unknown provider: {provider!r}")


# CLI interface
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python -m kera_progress.llm_extract <pdf_path> [provider]")
        print("  provider: compat, openai, anthropic, or auto (alias: bayer → compat)")
        sys.exit(1)
    
    pdf_path = Path(sys.argv[1])
    provider = sys.argv[2] if len(sys.argv) > 2 else "auto"
    
    if not pdf_path.exists():
        print(f"Error: File not found: {pdf_path}")
        sys.exit(1)
    
    result = extract_with_llm(pdf_path, provider)
    
    if result.error:
        print(f"Error: {result.error}")
        sys.exit(1)
    
    print("\n=== Extracted Fields ===")
    print(result.to_table())
