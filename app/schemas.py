from pydantic import BaseModel


class TrialSummaryRequest(BaseModel):
    trial_text: str


class TrialSummaryResponse(BaseModel):
    summary: str

class ClinicalNoteSummaryRequest(BaseModel):
    note_text: str


class ClinicalNoteSummaryResponse(BaseModel):
    summary: str

class RecruitmentMatchRequest(BaseModel):
    trial_text: str
    note_text: str


class RecruitmentMatchResponse(BaseModel):
    result: str

class PatientSearchRequest(BaseModel):
    patient_profile: str

class TrialMatch(BaseModel):
    nct_id: str
    title: str
    decision: str
    eligibility: str

class PatientSearchResponse(BaseModel):
    trials: list[TrialMatch]

class AdverseEventRequest(BaseModel):
    note_text: str

class AdverseEventResponse(BaseModel):
    classification: str
    requires_immediate_action: bool
    most_severe_grade: int
    total_events: int