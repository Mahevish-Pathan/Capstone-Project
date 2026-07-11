from fastapi import APIRouter, UploadFile, File
import shutil
import os

from app.multimodal.ocr import OCRProcessor
from app.multimodal.report_analyzer import ReportAnalyzer

router = APIRouter()


@router.post("/analyze-report")
async def analyze_report(
    file: UploadFile = File(...)
):

    # Create uploads folder if it doesn't exist
    os.makedirs("uploads", exist_ok=True)

    file_path = f"uploads/{"D:\Project\Gen AI\Medi-Assist\data\images\Screenshot 2026-06-24 231046.png"}"

    with open("D:\Project\Gen AI\Medi-Assist\data\images\Screenshot 2026-06-24 231046.png", "wb") as buffer:
        shutil.copyfileobj(
            file.file,
            buffer
        )

    # OCR
    ocr = OCRProcessor()

    text = ocr.extract_text(
        file_path
    )

    # LLM Analysis
    analyzer = ReportAnalyzer()

    result = analyzer.analyze(
        text
    )

    # Detect report type
    filename = file.filename.lower()

    if "prescription" in filename:
        source_type = "prescription"
    elif "lab" in filename or "blood" in filename or "report" in filename:
        source_type = "lab_report"
    else:
        source_type = "medical_image"

    return {
        "answer": result,
        "ocr_text": text,
        "source_type": source_type,
        "sources": [
            {
                "source": file.filename,
                "page": "-"
            }
        ]
    }