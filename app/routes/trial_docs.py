from fastapi import APIRouter
from app.schemas import TrialSummaryRequest, TrialSummaryResponse
from app.services.summarizer import generate_trial_summary

router = APIRouter()


@router.get("/")
def get_trial_docs_status():
    return {"message": "Trial docs route working"}


@router.post("/summarize", response_model=TrialSummaryResponse)
def summarize_trial(request: TrialSummaryRequest):
    summary = generate_trial_summary(request.trial_text)
    return TrialSummaryResponse(summary=summary)