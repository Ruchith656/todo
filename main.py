"""
main.py
-------
Purpose : Builds and runs the Tkinter GUI for the To-Do List application.
          All visual components live here; all data operations are
          delegated to task_manager.py so the two layers stay clean.

Design tokens
─────────────
  Background  #1E1E2E  (deep navy)
  Surface     #2A2A3E  (raised card)
  Accent      #7C6AF7  (violet — the one bold colour)
  Danger      #E05C6B  (delete / high-priority)
  Success     #4CAF82  (completed / low-priority)
  Warning     #F4A535  (medium-priority)
  Text        #E8E8F0  (primary text)
  Muted       #8888AA  (secondary / placeholder)
"""

import tkinter as tk
from tkinter import ttk, messagebox, font as tkfont

import task_manager as tm   # All business logic lives here

# ════════════════════════════════════════════════════════════════════════════
# ── Palette ─────────────────────────────────────────────────────────────────
# ════════════════════════════════════════════════════════════════════════════
BG      = "#1E1E2E"
SURFACE = "#2A2A3E"
ACCENT  = "#7C6AF7"
DANGER  = "#E05C6B"
SUCCESS = "#4CAF82"
WARNING = "#F4A535"
TEXT    = "#E8E8F0"
MUTED   = "#8888AA"
BORDER  = "#3A3A55"

# Priority → colour mapping  (used in the list rows)
PRIORITY_COLOURS = {"High": DANGER, "Medium": WARNING, "Low": SUCCESS}


# ════════════════════════════════════════════════════════════════════════════
class ToDoApp(tk.Tk):
    """
    Root Tk window containing the entire To-Do List application.

    Layout (top → bottom)
    ─────────────────────
    ┌─ Header bar (title + live stats) ──────────────────────┐
    ├─ Input card (entry + priority + due date + Add button) ─┤
    ├─ Search bar ────────────────────────────────────────────┤
    ├─ Task list (Treeview with scrollbar) ───────────────────┤
    └─ Action bar (Mark Done + Delete buttons) ───────────────┘
    """

    def __init__(self):
        super().__init__()
        self.title("✅  To-Do List  —  Task Manager")
        self.geometry("780x640")
        self.minsize(640, 520)
        self.configure(bg=BG)
        self.resizable(True, True)

        # ── Centre window on screen ──────────────────────────────────────
        self.update_idletasks()
        x = (self.winfo_screenwidth()  - 780) // 2
        y = (self.winfo_screenheight() - 640) // 2
        self.geometry(f"780x640+{x}+{y}")

        # ── Shared fonts ─────────────────────────────────────────────────
        self.font_title  = tkfont.Font(family="Segoe UI", size=16, weight="bold")
        self.font_body   = tkfont.Font(family="Segoe UI", size=10)
        self.font_small  = tkfont.Font(family="Segoe UI", size=9)
        self.font_button = tkfont.Font(family="Segoe UI", size=10, weight="bold")

        # ── StringVars ───────────────────────────────────────────────────
        self.task_var     = tk.StringVar()
        self.priority_var = tk.StringVar(value="Medium")
        self.due_var      = tk.StringVar()
        self.search_var   = tk.StringVar()
        self.search_var.trace_add("write", self._on_search_change)

        # ── Build UI sections ────────────────────────────────────────────
        self._build_header()
        self._build_input_card()
        self._build_search_bar()
        self._build_task_list()
        self._build_action_bar()

        # ── Keyboard shortcuts ───────────────────────────────────────────
        self.bind("<Return>",   lambda e: self.add_task())
        self.bind("<Delete>",   lambda e: self.delete_task())
        self.bind("<space>",    lambda e: self.toggle_done())

        # ── Initial data load ────────────────────────────────────────────
        self.refresh_list()

    # ════════════════════════════════════════════════════════════════════════
    # ── UI Builders ──────────────────────────────────────────────────────────
    # ════════════════════════════════════════════════════════════════════════

    def _build_header(self):
        """Top banner: app name on the left, live stats on the right."""
        header = tk.Frame(self, bg=ACCENT, pady=12)
        header.pack(fill="x")

        tk.Label(
            header, text="✅  My To-Do List",
            font=self.font_title, bg=ACCENT, fg="white"
        ).pack(side="left", padx=20)

        # Stats container (updated by refresh_list)
        self.stats_frame = tk.Frame(header, bg=ACCENT)
        self.stats_frame.pack(side="right", padx=20)
        self._stat_widget("Total",     "0", "#FFFFFF", "total")
        self._stat_widget("Pending",   "0", WARNING,   "pending")
        self._stat_widget("Done",      "0", SUCCESS,   "completed")

    def _stat_widget(self, label: str, value: str, colour: str, attr: str):
        """Create a small stat pill (label + number) and store count label."""
        pill = tk.Frame(self.stats_frame, bg=SURFACE, padx=10, pady=4,
                        highlightbackground=BORDER, highlightthickness=1)
        pill.pack(side="left", padx=6)
        tk.Label(pill, text=label, font=self.font_small,
                 bg=SURFACE, fg=MUTED).pack()
        count_lbl = tk.Label(pill, text=value, font=self.font_button,
                             bg=SURFACE, fg=colour)
        count_lbl.pack()
        setattr(self, f"stat_{attr}", count_lbl)   # e.g. self.stat_total

    def _build_input_card(self):
        """Card with task entry, priority selector, due date, and Add button."""
        card = tk.Frame(self, bg=SURFACE, padx=16, pady=14,
                        highlightbackground=BORDER, highlightthickness=1)
        card.pack(fill="x", padx=16, pady=(12, 0))

        tk.Label(card, text="New Task", font=self.font_body,
                 bg=SURFACE, fg=MUTED).grid(row=0, column=0, sticky="w", pady=(0, 4))

        # ── Row 1: task entry ─────────────────────────────────────────────
        entry = tk.Entry(
            card, textvariable=self.task_var,
            font=self.font_body, bg=BG, fg=TEXT,
            insertbackground=TEXT, relief="flat",
            highlightbackground=BORDER, highlightthickness=1,
            width=42
        )
        entry.grid(row=1, column=0, columnspan=3, sticky="ew", ipady=7, padx=(0, 10))
        entry.focus()

        # ── Row 1: priority drop-down ────────────────────────────────────
        tk.Label(card, text="Priority", font=self.font_small,
                 bg=SURFACE, fg=MUTED).grid(row=0, column=3, sticky="w")
        priority_box = ttk.Combobox(
            card, textvariable=self.priority_var,
            values=tm.PRIORITIES, width=10, state="readonly",
            font=self.font_body
        )
        priority_box.grid(row=1, column=3, sticky="ew", ipady=4, padx=(0, 10))

        # ── Row 1: due-date entry ────────────────────────────────────────
        tk.Label(card, text="Due Date (DD-MM-YYYY)",
                 font=self.font_small, bg=SURFACE, fg=MUTED).grid(
            row=0, column=4, sticky="w")
        due_entry = tk.Entry(
            card, textvariable=self.due_var,
            font=self.font_body, bg=BG, fg=TEXT,
            insertbackground=TEXT, relief="flat",
            highlightbackground=BORDER, highlightthickness=1,
            width=14
        )
        due_entry.grid(row=1, column=4, sticky="ew", ipady=7, padx=(0, 10))

        # ── Add button ───────────────────────────────────────────────────
        tk.Button(
            card, text="＋ Add Task",
            font=self.font_button, bg=ACCENT, fg="white",
            activebackground="#6355D8", activeforeground="white",
            relief="flat", padx=14, pady=6, cursor="hand2",
            command=self.add_task
        ).grid(row=1, column=5, sticky="ew")

        # Let the task entry column grow with the window
        card.columnconfigure(0, weight=3)

    def _build_search_bar(self):
        """A single search field that live-filters the task list."""
        bar = tk.Frame(self, bg=BG, pady=8)
        bar.pack(fill="x", padx=16)

        tk.Label(bar, text="🔍", font=self.font_body, bg=BG, fg=MUTED).pack(side="left")
        search_entry = tk.Entry(
            bar, textvariable=self.search_var,
            font=self.font_body, bg=SURFACE, fg=TEXT,
            insertbackground=TEXT, relief="flat",
            highlightbackground=BORDER, highlightthickness=1
        )
        search_entry.pack(side="left", fill="x", expand=True, ipady=6, padx=6)
        search_entry.insert(0, "Search tasks…")
        search_entry.config(fg=MUTED)
        # Placeholder behaviour
        search_entry.bind("<FocusIn>",  self._search_focus_in)
        search_entry.bind("<FocusOut>", self._search_focus_out)

    def _build_task_list(self):
        """Treeview table with a scrollbar displaying all tasks."""
        container = tk.Frame(self, bg=BG)
        container.pack(fill="both", expand=True, padx=16, pady=(0, 6))

        # ── Configure Treeview style ──────────────────────────────────────
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Tasks.Treeview",
            background=SURFACE, fieldbackground=SURFACE,
            foreground=TEXT, rowheight=32,
            font=("Segoe UI", 10),
            borderwidth=0
        )
        style.configure("Tasks.Treeview.Heading",
            background=BORDER, foreground=TEXT,
            font=("Segoe UI", 10, "bold"),
            relief="flat"
        )
        style.map("Tasks.Treeview",
            background=[("selected", ACCENT)],
            foreground=[("selected", "white")]
        )

        # ── Treeview columns ──────────────────────────────────────────────
        columns = ("id", "title", "priority", "status", "due", "created")
        self.tree = ttk.Treeview(
            container, columns=columns,
            show="headings", style="Tasks.Treeview",
            selectmode="browse"
        )

        col_cfg = [
            ("id",       "#",           45,  False),
            ("title",    "Task",       280,  True ),
            ("priority", "Priority",    80,  False),
            ("status",   "Status",      90,  False),
            ("due",      "Due Date",   100,  False),
            ("created",  "Created",    130,  False),
        ]
        for col, heading, width, stretch in col_cfg:
            self.tree.heading(col, text=heading,
                              command=lambda c=col: self._sort_by(c))
            self.tree.column(col, width=width, stretch=stretch, anchor="w")

        # ── Scrollbar ─────────────────────────────────────────────────────
        scrollbar = ttk.Scrollbar(container, orient="vertical",
                                  command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # ── Double-click to toggle done ───────────────────────────────────
        self.tree.bind("<Double-1>", lambda e: self.toggle_done())

    def _build_action_bar(self):
        """Bottom bar with Mark Done and Delete buttons + status label."""
        bar = tk.Frame(self, bg=BG, pady=10)
        bar.pack(fill="x", padx=16)

        # ── Mark Done button ──────────────────────────────────────────────
        tk.Button(
            bar, text="✔  Mark Done / Undo",
            font=self.font_button, bg=SUCCESS, fg="white",
            activebackground="#3A9B6A", activeforeground="white",
            relief="flat", padx=16, pady=7, cursor="hand2",
            command=self.toggle_done
        ).pack(side="left", padx=(0, 8))

        # ── Delete button ─────────────────────────────────────────────────
        tk.Button(
            bar, text="🗑  Delete Task",
            font=self.font_button, bg=DANGER, fg="white",
            activebackground="#C04455", activeforeground="white",
            relief="flat", padx=16, pady=7, cursor="hand2",
            command=self.delete_task
        ).pack(side="left")

        # ── Keyboard hint ─────────────────────────────────────────────────
        tk.Label(
            bar,
            text="Enter = add   •   Space = toggle done   •   Delete key = remove   •   Double-click = toggle done",
            font=self.font_small, bg=BG, fg=MUTED
        ).pack(side="right")

        # ── Status label (bottom feedback strip) ─────────────────────────
        self.status_var = tk.StringVar(value="Ready. Add your first task above.")
        tk.Label(
            self, textvariable=self.status_var,
            font=self.font_small, bg=SURFACE, fg=MUTED,
            anchor="w", padx=12, pady=5
        ).pack(fill="x", side="bottom")

    # ════════════════════════════════════════════════════════════════════════
    # ── Event Handlers ────────────────────────────────────────────────────────
    # ════════════════════════════════════════════════════════════════════════

    def add_task(self):
        """Validate input, call task_manager.add_task(), refresh list."""
        title    = self.task_var.get()
        priority = self.priority_var.get()
        due      = self.due_var.get()

        try:
            task = tm.add_task(title, priority, due)
        except ValueError as err:
            messagebox.showwarning("Invalid Input", str(err))
            return

        # Clear inputs after successful add
        self.task_var.set("")
        self.due_var.set("")
        self.priority_var.set("Medium")

        self.refresh_list()
        self._set_status(f"✅  Task #{task['id']} '{task['title']}' added.")

    def delete_task(self):
        """Delete the selected task after a confirmation dialog."""
        task_id = self._selected_id()
        if task_id is None:
            messagebox.showinfo("No Selection", "Please select a task to delete.")
            return

        # Get the title for the confirmation message
        tasks = tm.get_all_tasks()
        match = next((t for t in tasks if t["id"] == task_id), None)
        title = match["title"] if match else f"#{task_id}"

        confirmed = messagebox.askyesno(
            "Confirm Delete",
            f"Delete task:\n\n  '{title}'\n\nThis cannot be undone."
        )
        if not confirmed:
            return

        success = tm.delete_task(task_id)
        if success:
            self.refresh_list()
            self._set_status(f"🗑  Task '{title}' deleted.")
        else:
            messagebox.showerror("Error", "Could not find the task to delete.")

    def toggle_done(self):
        """Toggle the completion status of the selected task."""
        task_id = self._selected_id()
        if task_id is None:
            messagebox.showinfo("No Selection", "Please select a task first.")
            return

        success = tm.toggle_complete(task_id)
        if success:
            self.refresh_list()
            self._set_status(f"↩  Status updated for task #{task_id}.")

    # ════════════════════════════════════════════════════════════════════════
    # ── List Management ──────────────────────────────────────────────────────
    # ════════════════════════════════════════════════════════════════════════

    def refresh_list(self, tasks: list = None):
        """
        Clear and repopulate the Treeview.
        If `tasks` is None the full list is loaded;
        pass a filtered list from search to show a subset.
        """
        # ── Preserve selection by ID so it survives a refresh ────────────
        prev_id = self._selected_id()

        # ── Clear existing rows ───────────────────────────────────────────
        for row in self.tree.get_children():
            self.tree.delete(row)

        # ── Load data ─────────────────────────────────────────────────────
        if tasks is None:
            tasks = tm.get_all_tasks()

        # ── Insert rows ───────────────────────────────────────────────────
        for task in tasks:
            status_icon = "✔" if task["status"] == tm.STATUS_COMPLETED else "○"
            tag = task["priority"].lower()   # "high" / "medium" / "low"

            # Completed tasks get a muted tag regardless of priority
            if task["status"] == tm.STATUS_COMPLETED:
                tag = "done"

            self.tree.insert(
                "", "end",
                iid=str(task["id"]),
                values=(
                    f"#{task['id']}",
                    task["title"],
                    task["priority"],
                    f"{status_icon} {task['status']}",
                    task.get("due_date", ""),
                    task.get("created_at", ""),
                ),
                tags=(tag,)
            )

        # ── Row colour tags ───────────────────────────────────────────────
        self.tree.tag_configure("high",   foreground=DANGER)
        self.tree.tag_configure("medium", foreground=WARNING)
        self.tree.tag_configure("low",    foreground=SUCCESS)
        self.tree.tag_configure("done",   foreground=MUTED)

        # ── Restore previous selection ────────────────────────────────────
        if prev_id is not None and str(prev_id) in self.tree.get_children():
            self.tree.selection_set(str(prev_id))
            self.tree.see(str(prev_id))

        # ── Update stat pills ─────────────────────────────────────────────
        stats = tm.get_stats()
        self.stat_total.config(text=str(stats["total"]))
        self.stat_pending.config(text=str(stats["pending"]))
        self.stat_completed.config(text=str(stats["completed"]))

    # ── Search ────────────────────────────────────────────────────────────────
    def _on_search_change(self, *_):
        """Live-filter the task list as the user types in the search box."""
        keyword = self.search_var.get()
        # Ignore the placeholder text
        if keyword in ("Search tasks…", ""):
            self.refresh_list()
        else:
            results = tm.search_tasks(keyword)
            self.refresh_list(tasks=results)

    def _search_focus_in(self, event):
        """Clear placeholder text when the search field gains focus."""
        if event.widget.get() == "Search tasks…":
            event.widget.delete(0, "end")
            event.widget.config(fg=TEXT)

    def _search_focus_out(self, event):
        """Restore placeholder text when the search field loses focus."""
        if not event.widget.get():
            event.widget.insert(0, "Search tasks…")
            event.widget.config(fg=MUTED)

    # ── Sorting ───────────────────────────────────────────────────────────────
    _sort_reverse = {}

    def _sort_by(self, column: str):
        """Sort the Treeview by the clicked column heading (toggle ASC/DESC)."""
        tasks = tm.get_all_tasks()
        reverse = self._sort_reverse.get(column, False)

        col_key_map = {
            "id"      : lambda t: t["id"],
            "title"   : lambda t: t["title"].lower(),
            "priority": lambda t: ("High", "Medium", "Low").index(t["priority"]),
            "status"  : lambda t: t["status"],
            "due"     : lambda t: t.get("due_date", ""),
            "created" : lambda t: t.get("created_at", ""),
        }
        key_fn = col_key_map.get(column, lambda t: t["id"])
        tasks.sort(key=key_fn, reverse=reverse)
        self._sort_reverse[column] = not reverse
        self.refresh_list(tasks=tasks)

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _selected_id(self):
        """Return the integer ID of the currently selected row, or None."""
        selection = self.tree.selection()
        if not selection:
            return None
        try:
            return int(selection[0])
        except (ValueError, IndexError):
            return None

    def _set_status(self, message: str):
        """Update the status-bar label at the bottom of the window."""
        self.status_var.set(message)


# ════════════════════════════════════════════════════════════════════════════
def main():
    """Instantiate the application and start the Tkinter event loop."""
    app = ToDoApp()
    app.mainloop()


if __name__ == "__main__":
    main()
