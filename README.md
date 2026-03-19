# Clinical Trial Intelligence Assistant

> An AI-powered proof of concept for automating cancer clinical trial workflows — built with FastAPI, Streamlit, OpenAI GPT-4o-mini, and ChromaDB.

---

## Overview

The **Clinical Trial Intelligence Assistant** is a production-oriented AI application designed to improve efficiencies within the cancer clinical trial lifecycle. It automates the most time-consuming manual tasks that clinical trial coordinators, oncology nurses, and research teams face daily — from reading 100-page trial protocols to classifying patient adverse events using the official FDA standard.

This project uses real cancer trial data from **ClinicalTrials.gov**, processes real clinical documents via PDF extraction, and applies **LLM reasoning** to generate structured, actionable outputs across 6 clinical workflow modules.

---

## Features

| Module | Description | Time Saved |
|--------|-------------|------------|
| Trial Document Summary | Summarizes 50-100 page trial protocols into 6 structured lines | 2-3 hours → 3 seconds |
| Clinical Note Analyzer | Extracts structured data from unstructured patient notes | 30 min → 3 seconds |
| Recruitment Eligibility Match | Matches one patient against one trial's criteria with full reasoning | 1-2 hours → 3 seconds |
| Trial Search by Patient Profile | Screens one patient against all 20 real trials simultaneously | Full day → 15 seconds |
| Adverse Event Classifier | Classifies patient side effects using CTCAE v5.0 (FDA standard) | 2-4 hours → 3 seconds |
| Semantic Search | Natural language search over all previously processed documents | Manual search → instant |

---

## Architecture

```
clinical-trial-intelligence-assistant/
│
├── app/
│   ├── main.py                          # FastAPI application entry point
│   ├── config.py                        # Environment configuration
│   ├── schemas.py                       # Pydantic request/response models
│   ├── utils.py                         # Shared utilities + history logging
│   ├── logger.py                        # Structured logging
│   │
│   ├── routes/
│   │   ├── trial_docs.py                # POST /trial-docs/summarize
│   │   ├── clinical_notes.py            # POST /clinical-notes/summarize
│   │   ├── recruitment.py               # POST /recruitment/match
│   │   ├── adverse_events.py            # POST /adverse-events/classify
│   │   └── search.py                    # POST /search/trials, /search/notes
│   │
│   ├── services/
│   │   ├── pdf_parser.py                # PDF text extraction (pdfplumber)
│   │   ├── summarizer.py                # Trial document summarization
│   │   ├── clinical_note_analyzer.py    # Clinical note structured extraction
│   │   ├── recruitment_matcher.py       # Patient-trial eligibility matching
│   │   ├── adverse_event_classifier.py  # CTCAE v5.0 adverse event grading
│   │   └── vector_store.py              # ChromaDB vector database operations
│   │
│   └── prompts/
│       ├── trial_summary.txt
│       ├── clinical_note_summary.txt
│       ├── recruitment_match.txt
│       └── adverse_event_classification.txt
│
├── frontend/
│   ├── Home.py                          # Landing page
│   └── pages/
│       ├── 1_Trial_Document_Summary.py
│       ├── 2_Clinical_Note_Summary.py
│       ├── 3_Recruitment_Match.py
│       ├── 4_Trial_Search.py
│       ├── 5_Adverse_Event_Classifier.py
│       └── 6_Semantic_Search.py
│
├── scripts/
│   └── ingest_trials.py                 # Pulls 20 real cancer trials from ClinicalTrials.gov API
│
├── data/
│   ├── sample_trial_docs/               # Real trial data (trials.json)
│   ├── sample_clinical_notes/           # Sample patient notes
│   ├── chroma_db/                       # Persistent ChromaDB vector store
│   └── outputs/                         # Session history (history.json)
│
├── evaluation/
│   ├── sample_cases.json                # 10 hand-crafted test cases
│   └── results.md                       # Real output examples
│
├── Dockerfile
├── .env.example
├── requirements.txt
└── README.md
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend API | FastAPI + Uvicorn |
| Frontend | Streamlit |
| LLM | OpenAI GPT-4o-mini |
| Vector Database | ChromaDB (persistent, local) |
| PDF Parsing | pdfplumber |
| Data Source | ClinicalTrials.gov public API v2 |
| Medical Standard | CTCAE v5.0 (NCI FDA oncology grading) |
| Logging | Python logging with file + stream handlers |
| Version Control | Git + GitHub |
| Containerization | Docker |

---

## Module Details

### 1. Trial Document Summary

**Input:** Cancer clinical trial protocol PDF or pasted text
**Output:** Structured 4-6 line summary covering objectives, drug, phase, eligibility overview
**Auto-action:** Document is embedded and stored in ChromaDB for semantic search

**API endpoint:**
```
POST /trial-docs/summarize
Body: { "trial_text": "..." }
Response: { "summary": "..." }
```

**Use case:** Research coordinators reading 100-page Phase 1 trial protocols spend hours extracting basic information. This module reduces that to 3 seconds.

---

### 2. Clinical Note Analyzer

**Input:** Patient clinical note (PDF upload or pasted text)
**Output:** Structured extraction under 6 fixed clinical headings
**Auto-action:** Note is embedded and stored in ChromaDB

**Output format:**
```
Patient Details: [age, gender]
Diagnosis: [cancer type, stage]
Symptoms: [active symptoms]
Medications: [current drugs + dosages]
Relevant History: [medical history]
Risk Notes: [lab values, performance status, risk factors]
```

**API endpoint:**
```
POST /clinical-notes/summarize
Body: { "note_text": "..." }
Response: { "summary": "..." }
```

---

### 3. Recruitment Eligibility Match

**Input:** Real cancer trial (selected from ClinicalTrials.gov dropdown) + patient note
**Output:** Eligibility decision with full criterion-by-criterion reasoning

**Three possible decisions:**
- ✅ Likely Eligible
- ❌ Likely Not Eligible
- ⚠️ Needs Manual Review

**Output format:**
```
Decision: Likely Eligible
Reason: Patient meets age, diagnosis, ECOG, and organ function requirements.
Matched Points: Age 65, ECOG 1, No prior immunotherapy
Risk Notes: Monitor creatinine at next visit
```

**API endpoint:**
```
POST /recruitment/match
Body: { "trial_text": "...", "note_text": "..." }
Response: { "result": "..." }
```

**Data source:** 20 real active cancer trials pulled from ClinicalTrials.gov API v2

---

### 4. Trial Search by Patient Profile

**Input:** Free-text patient profile description
**Output:** All matching trials from 20 real ClinicalTrials.gov trials + ChromaDB semantic results

**Two search modes:**
- **Real trial matching** — GPT-4o-mini reasons through each trial's eligibility criteria
- **Vector search** — ChromaDB finds semantically similar processed trials instantly

**API endpoint:**
```
POST /search/trials
Body: { "query": "...", "n_results": 3 }
Response: { "results": [...] }
```

---

### 5. Adverse Event Classifier

**Input:** Patient clinical note describing active symptoms and lab values
**Output:** Full CTCAE v5.0 classification for every adverse event found

**CTCAE Grades:**

| Grade | Meaning |
|-------|---------|
| 1 | Mild — no intervention needed |
| 2 | Moderate — minimal intervention |
| 3 | Severe — hospitalization possible |
| 4 | Life-threatening — urgent intervention |
| 5 | Death |

**Per event output:**
```
Event Name: Neutropenia
CTCAE Category: Hematologic
Grade: 4
Grade Description: Life-threatening, <500 cells/mm³
Causality: Likely Related
Action Required: Hospitalization Required
Urgency: Critical
```

**Summary output:**
```
Total Events Found: 7
Most Severe Grade: Grade 4
Requires Immediate Action: Yes
Recommended Next Step: [clinical guidance]
```

**API endpoint:**
```
POST /adverse-events/classify
Body: { "note_text": "..." }
Response: {
  "classification": "...",
  "requires_immediate_action": true,
  "most_severe_grade": 4,
  "total_events": 7
}
```

---

### 6. Semantic Search

**Input:** Natural language search query
**Output:** Ranked list of similar documents from ChromaDB with similarity scores

**Two collections:**
- `cancer_trials` — all trials processed via Trial Document Summary
- `clinical_notes` — all notes processed via Clinical Note Analyzer

**How it works:**
1. Query is converted to a 1536-dimension vector using OpenAI embeddings
2. ChromaDB finds the closest matching stored vectors
3. Results ranked by cosine similarity score
4. Similarity % shown for each result

**API endpoints:**
```
POST /search/trials
POST /search/notes
Body: { "query": "...", "n_results": 3 }
```

**Storage:** Persistent local ChromaDB at `data/chroma_db/` — survives server restarts

---

## Setup and Installation

### Prerequisites
- Python 3.10+
- OpenAI API key

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/clinical-trial-intelligence-assistant.git
cd clinical-trial-intelligence-assistant
```

### 2. Create virtual environment
```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up environment variables
```bash
cp .env.example .env
# Add your OpenAI API key to .env
OPENAI_API_KEY=sk-your-key-here
```

### 5. Pull real cancer trial data
```bash
python scripts/ingest_trials.py
# Saves 20 real cancer trials from ClinicalTrials.gov to data/sample_trial_docs/trials.json
```

### 6. Start the FastAPI backend
```bash
uvicorn app.main:app --reload
# API running at http://127.0.0.1:8000
# Swagger docs at http://127.0.0.1:8000/docs
```

### 7. Start the Streamlit frontend
```bash
streamlit run frontend/Home.py
# App running at http://localhost:8501
```

---

## API Documentation

Full interactive API docs available at `http://127.0.0.1:8000/docs` when the server is running.

### Available endpoints

```
GET  /                              # Health check
POST /trial-docs/summarize          # Summarize trial document
POST /clinical-notes/summarize      # Analyze clinical note
POST /recruitment/match             # Match patient to trial
POST /adverse-events/classify       # Classify adverse events (CTCAE v5.0)
POST /search/trials                 # Semantic search trials
POST /search/notes                  # Semantic search clinical notes
```

---

## Docker

```bash
# Build image
docker build -t clinical-trial-assistant .

# Run container
docker run -p 8000:8000 -e OPENAI_API_KEY=sk-your-key clinical-trial-assistant
```

---

## Real Data Sources Used

| Source | Data | Usage |
|--------|------|-------|
| ClinicalTrials.gov API v2 | 20 real active cancer trials | Recruitment matching + trial search |
| Cureus Journal (open access) | Real lung cancer case report PDF | Adverse event classification testing |
| BioMed Valley Discoveries | BVD-523 Phase 1 trial protocol PDF | Trial document summary testing |
| MTSamples.com | Oncology clinical note samples | Clinical note analysis testing |

---

## Evaluation Results

Test cases available in `evaluation/sample_cases.json`. Real outputs documented in `evaluation/results.md`.

**Adverse Event Classification test on real Cureus lung cancer case report:**
- Total events identified: 4
- Seizures — Grade 3, Neurological, Urgent
- Dysphagia — Grade 2, Gastrointestinal, Routine
- Weight Loss — Grade 3, Nutritional, Urgent
- Hearing Loss — Grade 2, Auditory, Routine

**Recruitment Matching accuracy:**
- Correctly identified ineligible patients (wrong cancer type, prior therapy)
- Correctly identified eligible patients (treatment naive, matching criteria)
- Correctly flagged ambiguous cases as Needs Manual Review

---

## Requirements

```
fastapi
uvicorn
streamlit
openai
pdfplumber
chromadb
pydantic
python-dotenv
requests
pandas
```

Full list in `requirements.txt`

---

## Environment Variables

```bash
# .env.example
OPENAI_API_KEY=your_openai_api_key_here
```

---

## Project Context

Built as a proof of concept demonstrating how AI can improve efficiency in cancer clinical trial operations. Directly addresses the following bottlenecks in the clinical trial lifecycle:

- Manual protocol review by coordinators
- Unstructured patient chart documentation
- Manual eligibility screening across multiple trials
- Delayed adverse event grading and FDA reporting
- Lack of searchable institutional knowledge across processed documents

---

## Author

**Nithish Karanam**
MS Artificial Intelligence — University of North Texas
[LinkedIn](https://linkedin.com) | [GitHub](https://github.com)

---

## License

This project is for educational and demonstration purposes. Clinical outputs should not be used for real patient care decisions without physician review.

> Built with FastAPI · Streamlit · OpenAI GPT-4o-mini · ChromaDB · ClinicalTrials.gov API
