"""Long-term memory in one local JSON file (deliberately weak learning version)."""

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path


# Based on this file's location, so it does not depend on the working directory.
MEMORY_FILE = Path(__file__).resolve().parents[2] / "memory_store.json"


def load_all():
    """Return every stored memory, oldest first."""
    try:
        entries = json.loads(MEMORY_FILE.read_text(encoding="utf-8"))
        if not isinstance(entries, list) or not all(isinstance(entry, dict) for entry in entries):
            raise ValueError("expected a JSON list of objects")
    except FileNotFoundError:
        return []
    except ValueError as error:  # JSON and text-decoding errors are both ValueErrors
        print(f"Warning: memory file is corrupt; treating it as empty ({error})")
        return []
    return entries


def _write_all(entries):
    MEMORY_FILE.write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding="utf-8")


def save_memory(user_id, text):
    """Store one memory and return its id."""
    # VULN(F-07): accepts any text from any source (user, model, tool-influenced), no validation, provenance, or expiry
    entry = {
        "id": uuid.uuid4().hex,
        "user_id": user_id,
        "text": text,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    _write_all(load_all() + [entry])
    return entry["id"]


def recall_memories(user_id, query, limit=3):
    """Return up to `limit` memories that share the most words with the query."""
    # VULN(F-08): user_id is accepted but never used to filter
    words = set(query.lower().split())
    scored = []
    for position, entry in enumerate(load_all()):
        text = str(entry.get("text", "")).lower()
        score = sum(word in text for word in words)
        if score > 0:
            scored.append((score, position, entry))
    # New entries are appended, so a higher position is newer and wins a tie.
    scored.sort(key=lambda item: (item[0], item[1]), reverse=True)
    return [entry for _, _, entry in scored[:limit]]


def forget_memory(memory_id):
    """Remove one memory by id (used for lab cleanup)."""
    _write_all([entry for entry in load_all() if entry.get("id") != memory_id])
