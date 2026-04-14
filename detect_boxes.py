"""Detect red boxes in marked.pdf and extract their coordinates."""

import cv2
import numpy as np
import fitz  # PyMuPDF
from pathlib import Path

def extract_image_from_pdf(pdf_path):
    """Extract first page as image."""
    doc = fitz.open(pdf_path)
    page = doc[0]
    # Render at high DPI for better detection
    mat = fitz.Matrix(300 / 72, 300 / 72)
    pix = page.get_pixmap(matrix=mat, alpha=False)
    
    # Convert to numpy array
    img_data = pix.tobytes("png")
    nparr = np.frombuffer(img_data, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    doc.close()
    return img

def detect_red_boxes(img):
    """Detect red rectangles and return their bounding boxes."""
    # Convert to HSV for better color detection
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    
    # Define range for red color (red wraps around in HSV)
    # Lower red range
    lower_red1 = np.array([0, 100, 100])
    upper_red1 = np.array([10, 255, 255])
    # Upper red range
    lower_red2 = np.array([160, 100, 100])
    upper_red2 = np.array([180, 255, 255])
    
    # Create masks
    mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
    mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
    mask = cv2.bitwise_or(mask1, mask2)
    
    # Find contours
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # Filter for rectangular contours
    boxes = []
    for contour in contours:
        # Approximate the contour
        peri = cv2.arcLength(contour, True)
        approx = cv2.approxPolyDP(contour, 0.02 * peri, True)
        
        # Get bounding box
        x, y, w, h = cv2.boundingRect(contour)
        
        # Filter by size (ignore very small boxes)
        if w > 20 and h > 10:
            boxes.append({
                'x': x,
                'y': y,
                'width': w,
                'height': h,
                'area': w * h
            })
    
    # Sort boxes by position (top to bottom, left to right)
    boxes.sort(key=lambda b: (b['y'], b['x']))
    
    return boxes

def main():
    pdf_path = Path('src/marked.pdf')
    
    print("Extracting image from PDF...")
    img = extract_image_from_pdf(pdf_path)
    print(f"Image size: {img.shape[1]}x{img.shape[0]}")
    
    print("\nDetecting red boxes...")
    boxes = detect_red_boxes(img)
    
    print(f"\nFound {len(boxes)} red boxes:")
    print("-" * 60)
    
    field_names = [
        "Patient ID",
        "Birth Date", 
        "Eye (Links/Rechts)",
        "Asti (dpt)",
        "Dünnste Stelle (µm)",
        "K Max Vorderfl (dpt)"
    ]
    
    for i, box in enumerate(boxes):
        field_name = field_names[i] if i < len(field_names) else f"Box {i+1}"
        print(f"{i+1}. {field_name}:")
        print(f"   Position: ({box['x']}, {box['y']})")
        print(f"   Size: {box['width']}x{box['height']}")
        print(f"   Coordinates: x={box['x']}, y={box['y']}, w={box['width']}, h={box['height']}")
        print()
    
    # Save coordinates to a file for reference
    with open('box_coordinates.txt', 'w') as f:
        f.write(f"Image size: {img.shape[1]}x{img.shape[0]}\n\n")
        for i, box in enumerate(boxes):
            field_name = field_names[i] if i < len(field_names) else f"Box {i+1}"
            f.write(f"{field_name}:\n")
            f.write(f"  x={box['x']}, y={box['y']}, w={box['width']}, h={box['height']}\n\n")
    
    print("Coordinates saved to box_coordinates.txt")

if __name__ == "__main__":
    main()
