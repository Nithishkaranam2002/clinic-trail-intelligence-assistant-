import uuid
from openai import OpenAI
from app.config import OPENAI_API_KEY
from app.logger import logger
from app.utils import clean_text, truncate_text, save_to_history
from app.services.vector_store import store_trial


def generate_trial_summary(trial_text: str) -> str:
    text = clean_text(trial_text)

    if not text:
        return "No trial text provided."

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
                        "You are a helpful clinical trial assistant. "
                        "Summarize the trial text clearly in 4 to 6 lines in simple professional language."
                    ),
                },
                {
                    "role": "user",
                    "content": f"Summarize this clinical trial text:\n\n{text}",
                },
            ],
            temperature=0.2,
        )

        result = response.choices[0].message.content.strip()

        store_trial(
            trial_id=str(uuid.uuid4()),
            title=text[:80],
            text=text
        )

        save_to_history("trial_summary", text[:200], result)
        logger.info(f"Trial summary generated for text length: {len(text)}")

        return result

    except Exception as e:
        logger.error(f"Trial summary error: {str(e)}")
        return f"Error generating summary: {str(e)}"