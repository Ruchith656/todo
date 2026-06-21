"""
file_handler.py
---------------
Purpose : Handles all file I/O for the To-Do List application.
          Reads tasks from and writes tasks to 'tasks.json'.
          Isolating file operations here means the rest of the app
          never has to deal with raw JSON, file paths, or OS errors.
"""

import json    # Standard library — serialise/deserialise JSON
import os      # Standard library — check file existence

# ── Constant ─────────────────────────────────────────────────────────────────
FILE_PATH = "tasks.json"   # Single source of truth for the data-file name


# ─────────────────────────────────────────────────────────────────────────────
def load_tasks() -> list:
    """
    Load and return the list of task records from FILE_PATH.

    Returns
    -------
    list
        A list of task dicts.  Returns an empty list when:
          • the file does not exist yet  (first launch)
          • the file is empty
          • the file contains invalid JSON  (corruption guard)
    """
    # Step 1 – File has never been created → return empty list cleanly
    if not os.path.exists(FILE_PATH):
        return []

    # Step 2 – Open in read mode with explicit UTF-8 encoding
    with open(FILE_PATH, "r", encoding="utf-8") as file:
        try:
            # Step 3 – Deserialise JSON text → Python list
            data = json.load(file)
            # Step 4 – Defensive check: top-level must be a list
            return data if isinstance(data, list) else []
        except json.JSONDecodeError:
            # Step 5 – Corrupt / empty file → start fresh, never crash
            return []


# ─────────────────────────────────────────────────────────────────────────────
def save_tasks(tasks: list) -> None:
    """
    Persist the complete list of task records to FILE_PATH.

    Parameters
    ----------
    tasks : list
        The full list of task dicts to write.
    """
    # 'w' mode truncates any previous content before writing
    with open(FILE_PATH, "w", encoding="utf-8") as file:
        # indent=4 keeps the JSON file human-readable;
        # ensure_ascii=False preserves emoji and Unicode in task titles
        json.dump(tasks, file, indent=4, ensure_ascii=False)
