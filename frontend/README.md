# DocuVeyra

**Document Intelligence & Comparison Platform**

DocuVeyra is a web-based document comparison system designed to identify similarities, differences, added content, removed content, and modified sections between two documents.

## Features
- PDF and DOCX document uploads
- Text extraction with OCR support for scanned PDFs
- Document similarity and difference analysis
- Added, removed, and modified content detection
- Change impact classification
- Downloadable PDF comparison reports

## Technology Stack
- Frontend: React, Vite, Tailwind CSS
- Backend: Python, FastAPI
- Document Processing: PyMuPDF, Tesseract OCR
- Report Generation: ReportLab

## Run Locally

Start the backend:

```bash
python -m uvicorn backend.main:app --port 8000
```

Start the frontend from the frontend directory:

```bash
npm run dev
```

**DocuVeyra — Understand. Compare. Verify.**