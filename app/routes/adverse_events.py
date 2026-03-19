from fastapi import APIRouter
from app.schemas import AdverseEventRequest, AdverseEventResponse
from app.services.adverse_event_classifier import classify_adverse_events

router = APIRouter()

@router.get("/")
def get_adverse_events_status():
    return {"message": "Adverse event classifier route working"}

@router.post("/classify", response_model=AdverseEventResponse)
def classify_ae(request: AdverseEventRequest):
    result = classify_adverse_events(request.note_text)
    return AdverseEventResponse(
        classification=result["classification"],
        requires_immediate_action=result["requires_immediate_action"],
        most_severe_grade=result["most_severe_grade"],
        total_events=result["total_events"]
    )