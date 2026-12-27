
import fitz
import cv2
import numpy as np
import pytesseract

from docx import Document
from io import BytesIO
from PIL import Image
import re
import unicodedata

import os
import shutil

tesseract_path = shutil.which("tesseract")

if tesseract_path:
    pytesseract.pytesseract.tesseract_cmd = tesseract_path
elif os.name == "nt":
    pytesseract.pytesseract.tesseract_cmd = (
        r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    )
def preprocess_image(image):
    """Improve scanned image quality before OCR."""

    # Convert image to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)

    # Correct page tilt
    coords = np.column_stack(np.where(gray < 200))

    if len(coords) > 0:
        angle = cv2.minAreaRect(coords)[-1]

        if angle < -45:
            angle = -(90 + angle)
        else:
            angle = -angle

        if 0.3 < abs(angle) < 10:
            height, width = gray.shape
            center = (width // 2, height // 2)

            matrix = cv2.getRotationMatrix2D(
                center, angle, 1.0
            )

            gray = cv2.warpAffine(
                gray,
                matrix,
                (width, height),
                flags=cv2.INTER_CUBIC,
                borderMode=cv2.BORDER_REPLICATE
            )

    # Reduce noise
    denoised = cv2.medianBlur(gray, 3)

    # Improve contrast
    enhanced = cv2.createCLAHE(
        clipLimit=2.0,
        tileGridSize=(8, 8)
    ).apply(denoised)

    # Apply Otsu thresholding
    processed = cv2.threshold(
        enhanced,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )[1]

    return processed


def text_quality_score(text):
    """Estimate whether extracted text is readable."""

    if not text or not text.strip():
        return 0

    characters = [
        char for char in text
        if not char.isspace()
    ]

    if not characters:
        return 0

    readable = sum(
        char.isalnum() or char in ".,:;!?()[]{}@%+-_/'\"&"
        for char in characters
    )

    readable_ratio = readable / len(characters)

    words = re.findall(r"\b\w+\b", text)

    if not words:
        return 0

    valid_words = sum(
        any(char.isalpha() for char in word)
        for word in words
    )

    word_ratio = valid_words / len(words)

    suspicious = sum(
        unicodedata.category(char) in {"So", "Co"}
        or char == "\ufffd"
        for char in characters
    )

    suspicious_ratio = suspicious / len(characters)

    return (
        readable_ratio * 60
        + word_ratio * 40
        - suspicious_ratio * 30
    )


def run_ocr(page, page_number):
    """Run OCR on a PDF page and save the processed image."""

    print(f"OCR IS RUNNING ON PAGE {page_number}...")

    # Render PDF page at high resolution
    pix = page.get_pixmap(
        matrix=fitz.Matrix(3, 3),
        alpha=False
    )

    # Convert PDF image to RGB
    image = Image.open(
        BytesIO(pix.tobytes("png"))
    ).convert("RGB")

    image_array = np.array(image)

    # Preprocess image
    processed_image = preprocess_image(image_array)

    # Save processed image for inspection
    output_path = f"processed_page_{page_number}.png"

    cv2.imwrite(output_path, processed_image)

    print(f"Processed image saved: {output_path}")

    # Extract text using Tesseract
    ocr_text = pytesseract.image_to_string(
        processed_image,
        lang="eng",
        config="--oem 3 --psm 3"
    )

    print("\n========== RAW OCR TEXT ==========")
    print(ocr_text)
    print("========== END OCR TEXT ==========\n")

    return ocr_text




def extract_text(file_content: bytes, filename: str) -> str:
    """Extract text efficiently from PDF and DOCX documents."""

    extension = filename.lower().split(".")[-1]

    if extension == "pdf":

        pdf = fitz.open(
            stream=file_content,
            filetype="pdf"
        )

        try:
            extracted_pages = []

            for page_number, page in enumerate(pdf, start=1):

                # Extract native PDF text
                native_text = page.get_text(
                    "text",
                    sort=True
                )

                native_score = text_quality_score(native_text)

                # Detect large images covering most of the page
                page_area = page.rect.width * page.rect.height

                image_based = False

                for image in page.get_image_info():

                    x0, y0, x1, y1 = image["bbox"]

                    image_area = (
                        (x1 - x0) * (y1 - y0)
                    )

                    coverage = (
                        image_area / page_area
                        if page_area > 0 else 0
                    )

                    if coverage >= 0.80:
                        image_based = True
                        break

                print(
                    f"\nPDF PAGE {page_number}"
                    f"\nNative text length: {len(native_text.strip())}"
                    f"\nNative text quality: {native_score:.2f}"
                    f"\nFull-page image detected: {image_based}"
                )

                # Run OCR for scanned/image-based pages
                if image_based or not native_text.strip() or native_score < 5:

                    print("SCANNED OR LOW-QUALITY PAGE. RUNNING OCR.")

                    ocr_text = run_ocr(page, page_number)
                    ocr_score = text_quality_score(ocr_text)

                    print(
                        f"OCR text length: {len(ocr_text.strip())}"
                        f"\nOCR text quality: {ocr_score:.2f}"
                    )

                    # Select the better extraction result
                    if ocr_text.strip() and ocr_score > native_score:
                        print("OCR RESULT SELECTED.")
                        selected_text = ocr_text

                    elif native_text.strip():
                        print("NATIVE TEXT RETAINED.")
                        selected_text = native_text

                    else:
                        print("USING OCR RESULT.")
                        selected_text = ocr_text

                else:

                    print("DIGITAL PDF DETECTED. OCR SKIPPED.")
                    selected_text = native_text

                extracted_pages.append(selected_text)

            text = "\n".join(extracted_pages)

        finally:
            pdf.close()

    elif extension == "docx":

        document = Document(BytesIO(file_content))

        content = []

        for paragraph in document.paragraphs:
            if paragraph.text.strip():
                content.append(paragraph.text)

        for table in document.tables:
            for row in table.rows:
                row_text = [
                    cell.text.strip()
                    for cell in row.cells
                ]
                content.append(" | ".join(row_text))

        text = "\n".join(content)

    else:

        raise ValueError(
            "Only PDF and DOCX files are supported."
        )

    # Normalize whitespace
    lines = [
        " ".join(line.split())
        for line in text.splitlines()
        if line.strip()
    ]

    cleaned_text = "\n".join(lines)

    if not cleaned_text:
        raise ValueError(
            "No readable text found in the document."
        )

    return cleaned_text
