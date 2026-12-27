
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware

from backend.report_generator import generate_pdf_report
from backend.document_reader import extract_text
from backend.comparator import compare_documents


app = FastAPI(
    title="DocuVeyra API",
    description="Document Comparison Intelligence API",
    version="1.0.0"
)


# CORS Configuration
app.add_middleware(
    CORSMiddleware,
   allow_origins=[
    "http://localhost:5173",
    "https://docu-veyra.vercel.app"
],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "DocuVeyra Backend is running!",
        "status": "Online"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/compare")
def compare_files(
        file1: UploadFile = File(...),
    file2: UploadFile = File(...)
):
    try:
        content1 = file1.file.read()
        content2 = file2.file.read()

        text1 = extract_text(content1, file1.filename)
        text2 = extract_text(content2, file2.filename)

        result = compare_documents(text1, text2)

        return {
            "document1": file1.filename,
            "document2": file2.filename,
            **result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Comparison failed: {str(error)}"
        )


@app.post("/compare/report")
def download_comparison_report(
        file1: UploadFile = File(...),
    file2: UploadFile = File(...)
):
    try:
        content1 = file1.file.read()
        content2 = file2.file.read()

        text1 = extract_text(content1, file1.filename)
        text2 = extract_text(content2, file2.filename)

        result = compare_documents(text1, text2)

        result["document1"] = file1.filename
        result["document2"] = file2.filename

        pdf_content = generate_pdf_report(result)

        return Response(
            content=pdf_content,
            media_type="application/pdf",
            headers={
                "Content-Disposition":
                    'attachment; filename="DocuVeyra_Comparison_Report.pdf"'
            }
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Report generation failed: {str(error)}"
        )

@app.post("/compare/report-from-result")
def download_report_from_result(result: dict):
    try:
        if not result:
            raise ValueError("Comparison result is empty.")

        pdf_content = generate_pdf_report(result)

        return Response(
            content=pdf_content,
            media_type="application/pdf",
            headers={
                "Content-Disposition":
                    'attachment; filename="DocuVeyra_Comparison_Report.pdf"'
            }
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Report generation failed: {str(error)}"
        )
