import requests
import json
import os

def fetch_cancer_trials(max_studies=20):
    url = "https://clinicaltrials.gov/api/v2/studies"
    params = {
        "query.cond": "cancer",
        "query.term": "immunotherapy",
        "pageSize": max_studies,
        "format": "json"
    }
    response = requests.get(url, params=params)
    data = response.json()

    trials = []
    for study in data.get("studies", []):
        info = study.get("protocolSection", {})
        trial = {
            "nct_id": info.get("identificationModule", {}).get("nctId", ""),
            "title": info.get("identificationModule", {}).get("briefTitle", ""),
            "summary": info.get("descriptionModule", {}).get("briefSummary", ""),
            "eligibility": info.get("eligibilityModule", {}).get("eligibilityCriteria", ""),
            "phase": info.get("designModule", {}).get("phases", []),
            "status": info.get("statusModule", {}).get("overallStatus", "")
        }
        if trial["eligibility"]:
            trials.append(trial)

    os.makedirs("data/sample_trial_docs", exist_ok=True)
    with open("data/sample_trial_docs/trials.json", "w") as f:
        json.dump(trials, f, indent=2)

    print(f"✅ Saved {len(trials)} real cancer trials.")
    return trials

if __name__ == "__main__":
    fetch_cancer_trials()