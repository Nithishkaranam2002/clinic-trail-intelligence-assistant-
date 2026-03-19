import os
from openai import OpenAI
from app.config import OPENAI_API_KEY
from app.logger import logger
from app.utils import clean_text, truncate_text, save_to_history


def classify_adverse_events(note_text: str) -> dict:
    text = clean_text(note_text)

    if not text:
        return {
            "classification": "No clinical note provided.",
            "requires_immediate_action": False,
            "most_severe_grade": 0,
            "total_events": 0
        }

    if not OPENAI_API_KEY:
        return {
            "classification": "OPENAI_API_KEY is missing.",
            "requires_immediate_action": False,
            "most_severe_grade": 0,
            "total_events": 0
        }

    text = truncate_text(text, max_chars=3000)

    prompt_path = os.path.join("app", "prompts", "adverse_event_classification.txt")
    with open(prompt_path, "r") as f:
        system_prompt = f.read()

    try:
        client = OpenAI(api_key=OPENAI_API_KEY)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": f"Classify adverse events in this clinical note:\n\n{text}"
                }
            ],
            temperature=0.0,
        )

        classification = response.choices[0].message.content.strip()

        requires_immediate = any(
            word in classification
            for word in ["Critical", "Grade 4", "Grade 5", "Hospitalization Required", "Report to FDA"]
        )

        most_severe_grade = 0
        for grade in [5, 4, 3, 2, 1]:
            if f"Grade: {grade}" in classification:
                most_severe_grade = grade
                break

        total_events = classification.count("ADVERSE EVENT")

        save_to_history("adverse_event_classifier", text[:200], classification)

        logger.info(
            f"AE classification complete — events: {total_events}, "
            f"max grade: {most_severe_grade}, urgent: {requires_immediate}"
        )

        return {
            "classification": classification,
            "requires_immediate_action": requires_immediate,
            "most_severe_grade": most_severe_grade,
            "total_events": total_events
        }

    except Exception as e:
        logger.error(f"Adverse event classification error: {str(e)}")
        return {
            "classification": f"Error during classification: {str(e)}",
            "requires_immediate_action": False,
            "most_severe_grade": 0,
            "total_events": 0
        }