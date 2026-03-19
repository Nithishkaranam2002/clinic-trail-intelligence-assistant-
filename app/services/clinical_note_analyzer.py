import uuid
from openai import OpenAI
from app.config import OPENAI_API_KEY
from app.logger import logger
from app.utils import clean_text, truncate_text, save_to_history
from app.services.vector_store import store_clinical_note


def generate_clinical_note_summary(note_text: str) -> str:
    text = clean_text(note_text)

    if not text:
        return "No clinical note provided."

    if not OPENAI_API_KEY:
        return "OPENAI_API_KEY is missing. Please add it in the .env file."

    text = truncate_text(text, max_chars=4000)

    try:
        client = OpenAI(api_key=OPENAI_API_KEY)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a clinical note assistant. "
                        "Convert the note into a short structured summary using exactly these headings:\n"
                        "Patient Details:\n"
                        "Diagnosis:\n"
                        "Symptoms:\n"
                        "Medications:\n"
                        "Relevant History:\n"
                        "Risk Notes:\n\n"
                        "Keep it concise, professional, and easy to read. "
                        "If something is missing, write 'Not mentioned'."
                    ),
                },
                {
                    "role": "user",
                    "content": f"Summarize this clinical note:\n\n{text}",
                },
            ],
            temperature=0.1,
        )

        result = response.choices[0].message.content.strip()

        store_clinical_note(
            note_id=str(uuid.uuid4()),
            text=text,
            summary=result
        )

        save_to_history("clinical_note_summary", text[:200], result)
        logger.info(f"Clinical note summary generated for text length: {len(text)}")

        return result

    except Exception as e:
        logger.error(f"Clinical note summary error: {str(e)}")
        return f"Error generating summary: {str(e)}"