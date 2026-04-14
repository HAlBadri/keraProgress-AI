"""Extract text from fixed regions in Pentacam PDFs using coordinate-based OCR."""

from __future__ import annotations

import cv2
import numpy as np
import fitz  # PyMuPDF
from pathlib import Path
from dataclasses import dataclass
from typing import Optional

try:
    import pytesseract
    from PIL import Image
except ImportError:
    pytesseract = None
    Image = None


@dataclass
class FixedFieldsResult:
    """Extracted values from fixed positions."""
    patient_id: str | None = None
    birth_date: str | None = None
    exam_date: str | None = None
    eye: str | None = None
    asti_dpt: str | None = None
    duennste_stelle_um: str | None = None
    k_max_vorderfl_d: str | None = None
    
    def summary_lines(self) -> list[str]:
        lines = []
        if self.patient_id:
            lines.append(f"ID: {self.patient_id}")
        if self.birth_date:
            lines.append(f"Geb. Datum: {self.birth_date}")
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
        return lines


# Fixed coordinates for the 7 fields (at 300 DPI)
# These were detected from marked.pdf red boxes using detect_boxes.py
# Image size at 300 DPI: 2481x3508 (width x height)
# Coordinates are shrunk inward by ~6px from the red box edges
FIELD_REGIONS = {
    'patient_id': {'x': 245, 'y': 192, 'w': 463, 'h': 28},        # Box 1: ID (239,186,475,40)
    'birth_date': {'x': 245, 'y': 240, 'w': 200, 'h': 27},        # Box 2: Geb. Datum (239,234,212,39)
    'exam_date': {'x': 251, 'y': 281, 'w': 188, 'h': 28},         # Box 6: Unt. Datum (245,275,200,40)
    'eye': {'x': 545, 'y': 241, 'w': 156, 'h': 22},               # Box 3: Auge (539,235,168,34)
    'asti_dpt': {'x': 773, 'y': 252, 'w': 36, 'h': 14},           # Box 4: Asti (767,249,42,17)
    'duennste_stelle_um': {'x': 751, 'y': 269, 'w': 74, 'h': 11}, # Box 5: Dünnste Stelle (745,266,80,14)
    'k_max_vorderfl_d': {'x': 751, 'y': 288, 'w': 105, 'h': 30},  # Box 7: K Max (745,282,111,36)
}


def extract_image_from_pdf(pdf_path: Path, dpi: int = 300) -> np.ndarray:
    """Extract first page as high-resolution image."""
    doc = fitz.open(pdf_path)
    page = doc[0]
    mat = fitz.Matrix(dpi / 72, dpi / 72)
    pix = page.get_pixmap(matrix=mat, alpha=False)
    
    # Convert to numpy array (OpenCV format)
    img_data = pix.tobytes("png")
    nparr = np.frombuffer(img_data, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    doc.close()
    return img


def preprocess_region(img_region: np.ndarray, field_type: str) -> np.ndarray:
    """Preprocess image region for better OCR."""
    # Convert to grayscale
    if len(img_region.shape) == 3:
        gray = cv2.cvtColor(img_region, cv2.COLOR_BGR2GRAY)
    else:
        gray = img_region
    
    # Resize for better OCR (scale up small regions)
    height, width = gray.shape
    if height < 30:
        scale = 30 / height
        new_width = int(width * scale)
        new_height = int(height * scale)
        gray = cv2.resize(gray, (new_width, new_height), interpolation=cv2.INTER_CUBIC)
    
    # Apply adaptive thresholding for better contrast
    binary = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
        cv2.THRESH_BINARY, 11, 2
    )
    
    # Denoise
    denoised = cv2.fastNlMeansDenoising(binary, None, 10, 7, 21)
    
    return denoised


def ocr_region(img_region: np.ndarray, field_type: str) -> str:
    """Run OCR on a preprocessed image region."""
    if pytesseract is None or Image is None:
        raise RuntimeError("pytesseract and PIL are required for region extraction")
    
    # Preprocess
    processed = preprocess_region(img_region, field_type)
    
    # Convert to PIL Image
    pil_img = Image.fromarray(processed)
    
    # Choose PSM mode based on field type
    if field_type in ['patient_id', 'birth_date']:
        # Single line of text
        psm = 7
    elif field_type == 'eye':
        # Single word
        psm = 8
    else:
        # Single line with numbers
        psm = 7
    
    # Run Tesseract with German + English
    config = f'--psm {psm} -c tessedit_char_whitelist=0123456789.,-+ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyzäöüßÄÖÜ '
    text = pytesseract.image_to_string(pil_img, lang='deu+eng', config=config)
    
    return text.strip()


def clean_extracted_value(text: str, field_type: str) -> str | None:
    """Clean and validate extracted text based on field type."""
    text = text.strip()
    if not text:
        return None
    
    if field_type == 'patient_id':
        # Extract only digits
        digits = ''.join(c for c in text if c.isdigit())
        return digits if digits else None
    
    elif field_type in ['birth_date', 'exam_date']:
        # Try to extract date pattern DD.MM.YYYY
        import re
        match = re.search(r'(\d{1,2})\.(\d{1,2})\.(\d{4})', text)
        if match:
            return match.group(0)
        return None
    
    elif field_type == 'eye':
        # Look for "Links" or "Rechts"
        text_lower = text.lower()
        if 'link' in text_lower:
            return 'Links'
        elif 'recht' in text_lower:
            return 'Rechts'
        return text
    
    elif field_type in ['asti_dpt', 'k_max_vorderfl_d']:
        # Extract number (with decimal point)
        import re
        match = re.search(r'([+-]?\d+[,.]?\d*)', text)
        if match:
            return match.group(1).replace(',', '.')
        return None
    
    elif field_type == 'duennste_stelle_um':
        # Extract number
        import re
        match = re.search(r'(\d+)', text)
        if match:
            return match.group(1)
        return None
    
    return text


def extract_fixed_fields(pdf_path: Path, dpi: int = 300) -> FixedFieldsResult:
    """Extract the 6 fixed fields from a Pentacam PDF."""
    # Extract image
    img = extract_image_from_pdf(pdf_path, dpi=dpi)
    
    result = FixedFieldsResult()
    
    # Extract each field
    for field_name, region in FIELD_REGIONS.items():
        x, y, w, h = region['x'], region['y'], region['w'], region['h']
        
        # Crop region (with small padding)
        padding = 2
        x1 = max(0, x - padding)
        y1 = max(0, y - padding)
        x2 = min(img.shape[1], x + w + padding)
        y2 = min(img.shape[0], y + h + padding)
        
        img_region = img[y1:y2, x1:x2]
        
        # OCR the region
        try:
            raw_text = ocr_region(img_region, field_name)
            cleaned_text = clean_extracted_value(raw_text, field_name)
            
            # Set the appropriate field
            setattr(result, field_name, cleaned_text)
        except Exception as e:
            print(f"Warning: Failed to extract {field_name}: {e}")
            setattr(result, field_name, None)
    
    return result
