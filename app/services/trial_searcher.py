import json
from openai import OpenAI
from app.config import OPENAI_API_KEY
from app.logger import logger

def find_matching_trials(patient_profile: str) -> list:
    with open("data/sample_trial_docs/trials.json") as f:
        trials = json.load(f)

    client = OpenAI(api_key=OPENAI_API_KEY)
    results = []

    for trial in trials[:10]:
        if not trial.get("eligibility"):
            continue
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a clinical trial matching assistant. "
                            "Given a patient profile and trial eligibility criteria, "
                            "respond with only: MATCH, NO_MATCH, or REVIEW"
                        )
                    },
                    {
                        "role": "user",
                        "content": f"Patient: {patient_profile}\n\nTrial: {trial['eligibility'][:1000]}"
                    }
                ],
                temperature=0.0,
                max_tokens=10
            )
            decision = response.choices[0].message.content.strip()
            if decision in ["MATCH", "REVIEW"]:
                results.append({
                    "nct_id": trial["nct_id"],
                    "title": trial["title"],
                    "decision": decision,
                    "eligibility": trial["eligibility"][:500]
                })
        except Exception as e:
            logger.error(f"Error matching trial {trial['nct_id']}: {e}")
            continue

    return results