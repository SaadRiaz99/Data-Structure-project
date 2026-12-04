"""Tkinter graphical interface for the hospital emergency system."""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Dict, Optional, Tuple

from hospital_emergency.gui_validation import (
    SEVERITY_CHOICES,
    format_severity,
    parse_patient,
)
from hospital_emergency.services.patient_service import PatientService

APP_TITLE = "Hospital Emergency Management System"
ACCENT = "#0f3d66"
ACCENT_LIGHT = "#c9dcec"
STATUS_BG = "#eef3f8"

SEVERITY_TAGS = {1: "critical", 2: "high", 3: "medium", 4: "low"}
SEVERITY_COLOURS: Dict[str, Tuple[str, str]] = {
    "critical": ("#fdecea", "#8b1a1a"),
    "high": ("#fff4e5", "#8a4b00"),
    "medium": ("#eaf2fb", "#114b7a"),
    "low": ("#eef7ee", "#1e5b2a"),
}
STATUS_COLOURS = {
    "info": "#33404d",
    "success": "#1e5b2a",
    "warn": "#8a4b00",
    "error": "#8b1a1a",
}


class HospitalEmergencyApp:
    """Main application window."""

    def __init__(self, root: tk.Tk, service: Optional[PatientService] = None) -> None:
        self.root = root
        self.service = service if service is not None else PatientService()

        self.registration_order = tk.BooleanVar(master=root, value=False)
        self.id_var = tk.StringVar(master=root)
        self.name_var = tk.StringVar(master=root)
        self.age_var = tk.StringVar(master=root)
        self.severity_var = tk.StringVar(
            master=root,
            value=format_severity(3),
        )
        self.search_var = tk.StringVar(master=root)
        self.count_var = tk.StringVar(master=root, value="0 patients")
        self.status_var = tk.StringVar(master=root, value="Ready.")

        self.root.title(APP_TITLE)
        self.root.configure(background="#f4f6f8")
        self.root.minsize(920, 560)

        self._configure_style()
        self._build_header()
        self._build_body()
        self._build_status_bar()
        self._bind_shortcuts()
        self._centre_window(1040, 680)
        self.refresh()

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------
    def _configure_style(self) -> None:
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("TFrame", background="#f4f6f8")
        style.configure("TLabel", background="#f4f6f8")
        style.configure("TLabelframe", background="#f4f6f8")
        style.configure("TLabelframe.Label", font=("Segoe UI", 9, "bold"))
        style.configure("Muted.TLabel", foreground="#5b6773")
        style.configure("Title.TLabel", font=("Segoe UI", 11, "bold"))
        style.configure("TButton", padding=(9, 5))
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"))
        style.configure("Treeview", rowheight=26, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
        style.map(
            "Treeview",
            background=[("selected", "#2f6f9f")],
            foreground=[("selected", "#ffffff")],
        )

    def _build_header(self) -> None:
        header = tk.Frame(self.root, background=ACCENT)
        header.grid(row=0, column=0, sticky="ew")
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)

        tk.Label(
            header,
            text=APP_TITLE,
            background=ACCENT,
            foreground="#ffffff",
            font=("Segoe UI", 16, "bold"),
            anchor="w",
        ).pack(fill="x", padx=18, pady=(14, 0))
        tk.Label(
            header,
            text="Prioritise emergency patients — severity 1 is the most critical.",
            background=ACCENT,
            foreground=ACCENT_LIGHT,
            font=("Segoe UI", 9),
            anchor="w",
        ).pack(fill="x", padx=18, pady=(0, 13))

    def _build_body(self) -> None:
        body = ttk.Frame(self.root, padding=14)
        body.grid(row=1, column=0, sticky="nsew")
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        self._build_form(body)
        self._build_table(body)

    def _build_form(self, parent: ttk.Frame) -> None:
        form = ttk.LabelFrame(parent, text=" Register New Patient ", padding=12)
        form.grid(row=0, column=0, sticky="nsw", padx=(0, 14))
        form.columnconfigure(1, weight=1)

        ttk.Label(form, text="Patient ID").grid(row=0, column=0, sticky="w", pady=3)
        self.id_entry = ttk.Entry(form, textvariable=self.id_var, width=22)
        self.id_entry.grid(row=0, column=1, sticky="ew", pady=3)

        ttk.Label(form, text="Name").grid(row=1, column=0, sticky="w", pady=3)
        self.name_entry = ttk.Entry(form, textvariable=self.name_var, width=22)
        self.name_entry.grid(row=1, column=1, sticky="ew", pady=3)

        ttk.Label(form, text="Age").grid(row=2, column=0, sticky="w", pady=3)
        self.age_entry = ttk.Entry(form, textvariable=self.age_var, width=22)
        self.age_entry.grid(row=2, column=1, sticky="ew", pady=3)

        ttk.Label(form, text="Severity").grid(row=3, column=0, sticky="w", pady=3)
        self.severity_combo = ttk.Combobox(
            form,
            textvariable=self.severity_var,
            values=[format_severity(value) for value, _ in SEVERITY_CHOICES],
            state="readonly",
            width=20,
        )
        self.severity_combo.grid(row=3, column=1, sticky="ew", pady=3)

        ttk.Button(
            form,
            text="Register Patient",
            style="Accent.TButton",
            command=self.register_patient,
        ).grid(row=4, column=0, columnspan=2, sticky="ew", pady=(12, 6))

        ttk.Separator(form, orient="horizontal").grid(
            row=5, column=0, columnspan=2, sticky="ew", pady=10
        )

        ttk.Label(form, text="Actions", style="Title.TLabel").grid(
            row=6, column=0, columnspan=2, sticky="w", pady=(0, 6)
        )

        ttk.Button(
            form,
            text="Call Most Critical",
            command=self.call_patient,
        ).grid(row=7, column=0, columnspan=2, sticky="ew", pady=2)

        ttk.Button(
            form,
            text="Undo Last Registration",
            command=self.undo_patient,
        ).grid(row=8, column=0, columnspan=2, sticky="ew", pady=2)

        ttk.Button(
            form,
            text="Save Patients…",
            command=self.save_patients,
        ).grid(row=9, column=0, columnspan=2, sticky="ew", pady=(8, 2))

        ttk.Button(
            form,
            text="Load Patients…",
            command=self.load_patients,
        ).grid(row=10, column=0, columnspan=2, sticky="ew", pady=2)

        ttk.Label(
            form,
            text="Tip: Ctrl+S save · Ctrl+O load · F5 refresh",
            style="Muted.TLabel",
            wraplength=190,
            justify="left",
        ).grid(row=11, column=0, columnspan=2, sticky="w", pady=(12, 0))

    def _build_table(self, parent: ttk.Frame) -> None:
        panel = ttk.Frame(parent)
        panel.grid(row=0, column=1, sticky="nsew")
        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(2, weight=1)

        top = ttk.Frame(panel)
        top.grid(row=0, column=0, sticky="ew")
        ttk.Label(top, text="Patients", style="Title.TLabel").pack(side="left")
        ttk.Label(top, textvariable=self.count_var, style="Muted.TLabel").pack(
            side="left", padx=8
        )
        ttk.Checkbutton(
            top,
            text="Show registration order",
            variable=self.registration_order,
            command=self.refresh,
        ).pack(side="right")

        search = ttk.Frame(panel)
        search.grid(row=1, column=0, sticky="ew", pady=(9, 7))
        ttk.Label(search, text="Search by ID:").pack(side="left")
        self.search_entry = ttk.Entry(search, textvariable=self.search_var, width=12)
        self.search_entry.pack(side="left", padx=(6, 6))
        self.search_entry.bind("<Return>", lambda _event: self.search_patient())
        ttk.Button(search, text="Search", command=self.search_patient).pack(
            side="left"
        )
        ttk.Button(search, text="Clear", command=self.clear_search).pack(
            side="left", padx=(6, 0)
        )
        ttk.Button(search, text="Refresh", command=self.refresh).pack(side="right")

        columns = ("patient_id", "name", "age", "severity")
        self.tree = ttk.Treeview(
            panel,
            columns=columns,
            show="headings",
            selectmode="browse",
        )
        self.tree.heading("patient_id", text="ID")
        self.tree.heading("name", text="Name")
        self.tree.heading("age", text="Age")
        self.tree.heading("severity", text="Severity")
        self.tree.column("patient_id", width=70, anchor="center", stretch=False)
        self.tree.column("name", width=240, anchor="w")
        self.tree.column("age", width=70, anchor="center", stretch=False)
        self.tree.column("severity", width=160, anchor="w")

        scrollbar = ttk.Scrollbar(
            panel, orient="vertical", command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.grid(row=2, column=0, sticky="nsew")
        scrollbar.grid(row=2, column=1, sticky="ns")

        for tag, (background, foreground) in SEVERITY_COLOURS.items():
            self.tree.tag_configure(
                tag, background=background, foreground=foreground
            )

        self.tree.bind("<Double-1>", lambda _event: self._show_selected())

    def _build_status_bar(self) -> None:
        self.status_label = tk.Label(
            self.root,
            textvariable=self.status_var,
            anchor="w",
            background=STATUS_BG,
            foreground=STATUS_COLOURS["info"],
            padx=14,
            pady=6,
            font=("Segoe UI", 9),
        )
        self.status_label.grid(row=2, column=0, sticky="ew")

    def _bind_shortcuts(self) -> None:
        self.root.bind("<Control-s>", lambda _event: self.save_patients())
        self.root.bind("<Control-o>", lambda _event: self.load_patients())
        self.root.bind("<F5>", lambda _event: self.refresh())
        self.root.bind("<Control-f>", lambda _event: self._focus_search())
        self.root.bind("<Escape>", lambda _event: self.clear_search())

    def _centre_window(self, width: int, height: int) -> None:
        self.root.update_idletasks()
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = max(0, (screen_width - width) // 2)
        y = max(0, (screen_height - height) // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------
    def refresh(self) -> None:
        """Reload the table from the service."""
        for item in self.tree.get_children():
            self.tree.delete(item)

        if self.registration_order.get():
            patients = self.service.patients()
            order = "registration"
        else:
            patients = self.service.waiting_queue()
            order = "priority"

        for patient in patients:
            tag = SEVERITY_TAGS.get(patient.severity_level, "low")
            self.tree.insert(
                "",
                "end",
                iid=str(patient.patient_id),
                values=(
                    patient.patient_id,
                    patient.name,
                    patient.age,
                    format_severity(patient.severity_level),
                ),
                tags=(tag,),
            )

        total = len(patients)
        noun = "patient" if total == 1 else "patients"
        self.count_var.set(f"{total} {noun}")
        self._set_status(f"Showing {total} {noun} in {order} order.")

    def register_patient(self) -> None:
        """Validate the form, register the patient, and clear the form."""
        try:
            patient = parse_patient(
                self.id_var.get(),
                self.name_var.get(),
                self.age_var.get(),
                self.severity_var.get(),
            )
            self.service.register(patient)
        except ValueError as error:
            self._show_error("Registration failed", str(error))
            return

        self._clear_form()
        self.refresh()
        self._set_status(
            f"Registered {patient.name} (ID {patient.patient_id}).",
            "success",
        )

    def call_patient(self) -> None:
        """Call and remove the most critical patient."""
        patient = self.service.call_most_critical()
        if patient is None:
            self._set_status("No patients are waiting.", "warn")
            messagebox.showinfo(APP_TITLE, "No patients are waiting.", parent=self.root)
            return

        self.refresh()
        message = (
            f"Calling {patient.name} (ID {patient.patient_id}).\n"
            f"Severity: {format_severity(patient.severity_level)}"
        )
        self._set_status(
            f"Calling {patient.name} (ID {patient.patient_id}).",
            "success",
        )
        messagebox.showinfo("Call Patient", message, parent=self.root)

    def undo_patient(self) -> None:
        """Undo the most recent registration that is still waiting."""
        patient = self.service.undo_last_registration()
        if patient is None:
            self._set_status("Nothing to undo.", "warn")
            messagebox.showinfo(APP_TITLE, "Nothing to undo.", parent=self.root)
            return

        self.refresh()
        self._set_status(
            f"Undid registration of {patient.name} (ID {patient.patient_id}).",
            "success",
        )

    def search_patient(self) -> None:
        """Find a patient by ID and highlight the matching row."""
        raw = self.search_var.get().strip()
        if not raw:
            self._set_status("Enter a patient ID to search.", "warn")
            return

        try:
            patient_id = int(raw)
        except ValueError:
            self._show_error("Invalid ID", "Patient ID must be a whole number.")
            return

        patient = self.service.search_by_id(patient_id)
        if patient is None:
            self._set_status(f"No patient found with ID {patient_id}.", "warn")
            messagebox.showinfo(
                "Search",
                f"No patient found with ID {patient_id}.",
                parent=self.root,
            )
            return

        item = str(patient.patient_id)
        if not self.tree.exists(item):
            self.registration_order.set(True)
            self.refresh()

        self.tree.selection_set(item)
        self.tree.focus(item)
        self.tree.see(item)
        self._set_status(
            f"Found {patient.name} (ID {patient.patient_id}) — "
            f"{format_severity(patient.severity_level)}.",
            "success",
        )

    def clear_search(self) -> None:
        """Clear the search box and remove the table selection."""
        self.search_var.set("")
        for item in self.tree.selection():
            self.tree.selection_remove(item)
        self.search_entry.focus_set()
        self._set_status("Search cleared.")

    def save_patients(self) -> None:
        """Ask for a file and save the current patients."""
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Save Patients",
            defaultextension=".json",
            filetypes=[
                ("JSON files", "*.json"),
                ("CSV files", "*.csv"),
                ("All files", "*.*"),
            ],
        )
        if not path:
            return

        try:
            saved_path = self.service.save_to_file(path)
        except (OSError, ValueError) as error:
            self._show_error("Save failed", str(error))
            return

        self._set_status(
            f"Saved {len(self.service.patients())} patient(s) to {saved_path}.",
            "success",
        )

    def load_patients(self) -> None:
        """Ask for a file and replace the current patients with its records."""
        path = filedialog.askopenfilename(
            parent=self.root,
            title="Load Patients",
            filetypes=[
                ("JSON files", "*.json"),
                ("CSV files", "*.csv"),
                ("All files", "*.*"),
            ],
        )
        if not path:
            return

        try:
            loaded = self.service.load_from_file(path)
        except (OSError, ValueError) as error:
            self._show_error("Load failed", str(error))
            return

        self.refresh()
        self._set_status(
            f"Loaded {len(loaded)} patient(s) from {Path(path).name}.",
            "success",
        )

    def _show_selected(self) -> None:
        """Show details for the row that was activated."""
        selection = self.tree.selection()
        if not selection:
            return
        values = self.tree.item(selection[0], "values")
        if values:
            messagebox.showinfo(
                "Patient",
                f"ID: {values[0]}\nName: {values[1]}\nAge: {values[2]}\n"
                f"Severity: {values[3]}",
                parent=self.root,
            )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _clear_form(self) -> None:
        self.id_var.set("")
        self.name_var.set("")
        self.age_var.set("")
        self.severity_var.set(format_severity(3))
        self.id_entry.focus_set()

    def _focus_search(self) -> None:
        self.search_entry.focus_set()
        self.search_entry.select_range(0, tk.END)

    def _set_status(self, message: str, kind: str = "info") -> None:
        self.status_var.set(message)
        self.status_label.configure(foreground=STATUS_COLOURS.get(kind, "#33404d"))

    def _show_error(self, title: str, message: str) -> None:
        self._set_status(f"{title}: {message}", "error")
        messagebox.showerror(title, message, parent=self.root)


def main() -> int:
    """Start the graphical application."""
    root = tk.Tk()
    HospitalEmergencyApp(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
