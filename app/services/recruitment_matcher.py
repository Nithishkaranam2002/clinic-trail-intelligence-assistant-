from openai import OpenAI
from app.config import OPENAI_API_KEY
from app.logger import logger
from app.utils import clean_text, truncate_text, save_to_history


def generate_recruitment_match(trial_text: str, note_text: str) -> str:
    trial = clean_text(trial_text)
    note = clean_text(note_text)

    if not trial or not note:
        return "Missing trial text or clinical note."

    if not OPENAI_API_KEY:
        return "OPENAI_API_KEY is missing. Please add it in the .env file."

    trial = truncate_text(trial, max_chars=2000)
    note = truncate_text(note, max_chars=2000)

    try:
        client = OpenAI(api_key=OPENAI_API_KEY)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a clinical trial recruitment assistant. "
                        "Compare the trial text and patient clinical note. "
                        "Return a short professional output in exactly this format:\n\n"
                        "Decision: <Likely Eligible / Likely Not Eligible / Needs Manual Review>\n"
                        "Reason: <2-3 short sentences>\n"
                        "Matched Points: <short bullet-style line>\n"
                        "Risk Notes: <short line>\n\n"
                        "Be careful and conservative."
                    ),
                },
                {
                    "role": "user",
                    "content": f"Trial Text:\n{trial}\n\nClinical Note:\n{note}",
                },
            ],
            temperature=0.1,
        )

        result = response.choices[0].message.content.strip()

        save_to_history(
            "recruitment_match",
            f"{trial[:100]} | {note[:100]}",
            result
        )
        logger.info(
            f"Recruitment match generated — trial: {len(trial)} chars, note: {len(note)} chars"
        )

        return result

    except Exception as e:
        logger.error(f"Recruitment match error: {str(e)}")
        return f"Error generating match: {str(e)}"