"""
task_manager.py
---------------
Purpose : Contains every business-logic operation for the To-Do List.
          Works purely with Python data structures (lists and dicts).
          Has zero knowledge of Tkinter — keeping GUI and logic fully
          separated makes both easier to test and extend.
"""

from datetime import datetime             # Auto-stamp each task
from file_handler import load_tasks, save_tasks   # Persistence layer

# ── Priority constants (used for validation and display) ─────────────────────
PRIORITIES  = ("High", "Medium", "Low")
STATUS_PENDING   = "Pending"
STATUS_COMPLETED = "Completed"


# ─────────────────────────────────────────────────────────────────────────────
def add_task(title: str, priority: str = "Medium", due_date: str = "") -> dict:
    """
    Create a new task record, append it to the JSON store, and return it.

    Parameters
    ----------
    title    : str   — Task description (must be non-empty after stripping)
    priority : str   — One of "High", "Medium", "Low"  (default "Medium")
    due_date : str   — Optional due-date string in DD-MM-YYYY format

    Returns
    -------
    dict  The newly created task record.

    Raises
    ------
    ValueError  If title is blank or priority is not in PRIORITIES.
    """
    # ── Validation ───────────────────────────────────────────────────────
    title = title.strip()
    if not title:
        raise ValueError("Task title cannot be empty.")
    if priority not in PRIORITIES:
        raise ValueError(f"Priority must be one of: {', '.join(PRIORITIES)}.")

    tasks = load_tasks()

    # ── Build the task dict ───────────────────────────────────────────────
    task = {
        "id"        : _next_id(tasks),                          # Auto-ID
        "title"     : title,                                    # User text
        "priority"  : priority,                                 # High/Medium/Low
        "status"    : STATUS_PENDING,                           # Default state
        "due_date"  : due_date.strip(),                         # Optional
        "created_at": datetime.now().strftime("%d-%m-%Y %H:%M"), # Timestamp
    }

    tasks.append(task)
    save_tasks(tasks)
    return task


# ─────────────────────────────────────────────────────────────────────────────
def delete_task(task_id: int) -> bool:
    """
    Remove the task with the given ID from the JSON store.

    Returns True on success, False if the ID was not found.
    """
    tasks = load_tasks()
    original_len = len(tasks)
    # Keep every task whose ID does NOT match the target
    tasks = [t for t in tasks if t["id"] != task_id]
    if len(tasks) == original_len:
        return False          # Nothing was removed
    save_tasks(tasks)
    return True


# ─────────────────────────────────────────────────────────────────────────────
def toggle_complete(task_id: int) -> bool:
    """
    Flip the status of a task between 'Pending' and 'Completed'.

    Returns True if the task was found and updated, False otherwise.
    """
    tasks = load_tasks()
    for task in tasks:
        if task["id"] == task_id:
            task["status"] = (
                STATUS_COMPLETED if task["status"] == STATUS_PENDING
                else STATUS_PENDING
            )
            save_tasks(tasks)
            return True
    return False


# ─────────────────────────────────────────────────────────────────────────────
def search_tasks(keyword: str) -> list:
    """
    Return all tasks whose title or priority contains `keyword`
    (case-insensitive).
    """
    keyword = keyword.strip().lower()
    if not keyword:
        return load_tasks()           # Empty keyword → return everything
    return [
        t for t in load_tasks()
        if keyword in t["title"].lower() or keyword in t["priority"].lower()
    ]


# ─────────────────────────────────────────────────────────────────────────────
def get_all_tasks() -> list:
    """Return the full task list from the JSON store."""
    return load_tasks()


# ─────────────────────────────────────────────────────────────────────────────
def get_stats() -> dict:
    """
    Return a summary dict with counts for total, pending, and completed tasks.
    """
    tasks = load_tasks()
    completed = sum(1 for t in tasks if t["status"] == STATUS_COMPLETED)
    return {
        "total"    : len(tasks),
        "pending"  : len(tasks) - completed,
        "completed": completed,
    }


# ─────────────────────────────────────────────────────────────────────────────
# ── Private helper ────────────────────────────────────────────────────────────
def _next_id(tasks: list) -> int:
    """Return the next integer ID (max existing ID + 1, or 1 if empty)."""
    if not tasks:
        return 1
    return max(t["id"] for t in tasks) + 1
