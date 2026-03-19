from fastapi import FastAPI
from app.routes import trial_docs, clinical_notes, recruitment, adverse_events
from app.routes import search

app = FastAPI(
    title="Clinical Trial Intelligence Assistant",
    description="AI-powered proof of concept for cancer clinical trial workflow support.",
    version="1.0.0"
)

@app.get("/")
def root():
    return {"message": "Clinical Trial Intelligence Assistant API is running"}

app.include_router(trial_docs.router, prefix="/trial-docs", tags=["Trial Docs"])
app.include_router(clinical_notes.router, prefix="/clinical-notes", tags=["Clinical Notes"])
app.include_router(recruitment.router, prefix="/recruitment", tags=["Recruitment"])
app.include_router(adverse_events.router, prefix="/adverse-events", tags=["Adverse Events"])
app.include_router(search.router, prefix="/search", tags=["Search"])