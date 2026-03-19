import json
import os
from datetime import datetime

HISTORY_FILE = "data/outputs/history.json"

def clean_text(text: str) -> str:
    return " ".join(text.strip().split())

def truncate_text(text: str, max_chars: int = 4000) -> str:
    if len(text) > max_chars:
        return text[:max_chars] + "...[truncated]"
    return text

def save_to_history(feature: str, input_text: str, output_text: str):
    os.makedirs("data/outputs", exist_ok=True)
    history = []
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE) as f:
            history = json.load(f)
    history.append({
        "timestamp": datetime.now().isoformat(),
        "feature": feature,
        "input": input_text[:200],
        "output": output_text[:500]
    })
    with open(HISTORY_FILE, "w") as f:
        json.dump(history[-50:], f, indent=2)