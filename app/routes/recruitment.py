from fastapi import APIRouter
from app.schemas import RecruitmentMatchRequest, RecruitmentMatchResponse
from app.services.recruitment_matcher import generate_recruitment_match

router = APIRouter()


@router.get("/")
def get_recruitment_status():
    return {"message": "Recruitment route working"}


@router.post("/match", response_model=RecruitmentMatchResponse)
def recruitment_match(request: RecruitmentMatchRequest):
    result = generate_recruitment_match(
        trial_text=request.trial_text,
        note_text=request.note_text
    )
    return RecruitmentMatchResponse(result=result)