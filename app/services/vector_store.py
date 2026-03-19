import chromadb
from chromadb.utils import embedding_functions
import os
from app.logger import logger

CHROMA_PATH = "data/chroma_db"
os.makedirs(CHROMA_PATH, exist_ok=True)

client = chromadb.PersistentClient(path=CHROMA_PATH)

embedding_fn = embedding_functions.DefaultEmbeddingFunction()

trials_collection = client.get_or_create_collection(
    name="cancer_trials",
    embedding_function=embedding_fn
)

notes_collection = client.get_or_create_collection(
    name="clinical_notes",
    embedding_function=embedding_fn
)

def store_trial(trial_id: str, title: str, text: str):
    try:
        trials_collection.upsert(
            documents=[text],
            metadatas=[{"title": title, "trial_id": trial_id}],
            ids=[trial_id]
        )
        logger.info(f"Stored trial in ChromaDB: {trial_id}")
    except Exception as e:
        logger.error(f"ChromaDB store error: {e}")

def search_trials(query: str, n_results: int = 3) -> list:
    try:
        results = trials_collection.query(
            query_texts=[query],
            n_results=n_results
        )
        trials = []
        for i, doc in enumerate(results["documents"][0]):
            trials.append({
                "text": doc,
                "title": results["metadatas"][0][i].get("title", ""),
                "trial_id": results["metadatas"][0][i].get("trial_id", ""),
                "distance": results["distances"][0][i]
            })
        return trials
    except Exception as e:
        logger.error(f"ChromaDB search error: {e}")
        return []

def store_clinical_note(note_id: str, text: str, summary: str):
    try:
        notes_collection.upsert(
            documents=[text],
            metadatas=[{"summary": summary[:500], "note_id": note_id}],
            ids=[note_id]
        )
        logger.info(f"Stored clinical note in ChromaDB: {note_id}")
    except Exception as e:
        logger.error(f"ChromaDB note store error: {e}")

def search_similar_notes(query: str, n_results: int = 3) -> list:
    try:
        results = notes_collection.query(
            query_texts=[query],
            n_results=n_results
        )
        notes = []
        for i, doc in enumerate(results["documents"][0]):
            notes.append({
                "text": doc[:300],
                "summary": results["metadatas"][0][i].get("summary", ""),
                "distance": results["distances"][0][i]
            })
        return notes
    except Exception as e:
        logger.error(f"ChromaDB note search error: {e}")
        return []