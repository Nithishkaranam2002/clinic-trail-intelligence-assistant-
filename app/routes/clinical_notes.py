from fastapi import APIRouter
from app.schemas import ClinicalNoteSummaryRequest, ClinicalNoteSummaryResponse
from app.services.clinical_note_analyzer import generate_clinical_note_summary

router = APIRouter()


@router.get("/")
def get_clinical_notes_status():
    return {"message": "Clinical notes route working"}


@router.post("/summarize", response_model=ClinicalNoteSummaryResponse)
def summarize_clinical_note(request: ClinicalNoteSummaryRequest):
    summary = generate_clinical_note_summary(request.note_text)
    return ClinicalNoteSummaryResponse(summary=summary)