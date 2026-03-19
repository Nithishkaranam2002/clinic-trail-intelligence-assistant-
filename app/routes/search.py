from fastapi import APIRouter
from pydantic import BaseModel
from app.services.vector_store import search_trials, search_similar_notes

router = APIRouter()

class SearchRequest(BaseModel):
    query: str
    search_type: str = "trials"
    n_results: int = 3

@router.get("/")
def get_search_status():
    return {"message": "Semantic search route working"}

@router.post("/trials")
def search_trial_documents(request: SearchRequest):
    results = search_trials(query=request.query, n_results=request.n_results)
    return {
        "query": request.query,
        "total_results": len(results),
        "results": results
    }

@router.post("/notes")
def search_clinical_notes(request: SearchRequest):
    results = search_similar_notes(query=request.query, n_results=request.n_results)
    return {
        "query": request.query,
        "total_results": len(results),
        "results": results
    }