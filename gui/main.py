"""Tkinter desktop interface for the hospital emergency management system."""

import tkinter as tk
from tkinter import messagebox, ttk
from typing import List, Optional

from hospital_emergency.main import SEVERITY_LABELS
from hospital_emergency.models.patient import Patient
from hospital_emergency.services.patient_service import PatientService


class HospitalEmergencyApp:
    """Present patient registration and emergency queue actions in a GUI."""

    COLORS = {
        "background": "#f5f7fa",
        "surface": "#ffffff",
        "navy": "#172b4d",
        "muted": "#667085",
        "accent": "#2563eb",
        "accent_dark": "#1d4ed8",
        "border": "#e2e8f0",
        "accent_soft": "#eff6ff",
        "critical": "#b42318",
        "high": "#c05621",
        "medium": "#9a6700",
        "low": "#237a57",
    }

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.service = PatientService()
        self.show_priority_order = True
        self.search_result: Optional[int] = None

        self.root.title("CarePoint | Emergency Desk")
        self.root.geometry("1120x760")
        self.root.minsize(900, 620)
        self.root.configure(bg=self.COLORS["background"])
        self._configure_styles()
        self._build_layout()
        self._refresh()

    def _configure_styles(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(
            "Treeview",
            background=self.COLORS["surface"],
            fieldbackground=self.COLORS["surface"],
            foreground=self.COLORS["navy"],
            rowheight=39,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Treeview.Heading",
            background="#f8fafc",
            foreground=self.COLORS["muted"],
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padding=(10, 11),
        )
        style.map(
            "Treeview",
            background=[("selected", self.COLORS["accent_soft"])],
            foreground=[("selected", self.COLORS["navy"])],
        )
        style.configure(
            "TEntry",
            padding=(10, 7),
            fieldbackground=self.COLORS["surface"],
            foreground=self.COLORS["navy"],
            bordercolor=self.COLORS["border"],
            lightcolor=self.COLORS["border"],
            darkcolor=self.COLORS["border"],
        )
        style.map(
            "TEntry",
            bordercolor=[("focus", self.COLORS["accent"])],
        )
        style.configure(
            "TCombobox",
            padding=(9, 6),
            fieldbackground=self.COLORS["surface"],
            background=self.COLORS["surface"],
            foreground=self.COLORS["navy"],
            arrowcolor=self.COLORS["muted"],
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", self.COLORS["surface"])],
            selectbackground=[("readonly", self.COLORS["surface"])],
            selectforeground=[("readonly", self.COLORS["navy"])],
        )

    def _build_layout(self) -> None:
        shell = tk.Frame(self.root, bg=self.COLORS["background"])
        shell.pack(fill="both", expand=True)

        sidebar = tk.Frame(shell, bg=self.COLORS["navy"], width=220)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        brand = tk.Frame(sidebar, bg=self.COLORS["navy"])
        brand.pack(fill="x", padx=22, pady=(28, 36))
        tk.Label(
            brand,
            text="CAREPOINT",
            bg=self.COLORS["navy"],
            fg="#ffffff",
            font=("Segoe UI", 16, "bold"),
        ).pack(anchor="w")
        tk.Label(
            brand,
            text="EMERGENCY DESK",
            bg=self.COLORS["navy"],
            fg="#9fb1ca",
            font=("Segoe UI", 8, "bold"),
        ).pack(anchor="w", pady=(3, 0))

        self._nav_button(sidebar, "Overview", self._show_priority, active=True)
        self._nav_button(sidebar, "Patient directory", self._show_all)
        self._nav_button(sidebar, "Waiting queue", self._show_priority)

        tk.Label(
            sidebar,
            text="TRIAGE GUIDE",
            bg=self.COLORS["navy"],
            fg="#9fb1ca",
            font=("Segoe UI", 8, "bold"),
        ).pack(anchor="w", padx=22, pady=(34, 12))
        for level, label in SEVERITY_LABELS.items():
            color = {1: "#ff8078", 2: "#ffb27b", 3: "#f6d365", 4: "#77d6a5"}[level]
            row = tk.Frame(sidebar, bg=self.COLORS["navy"])
            row.pack(fill="x", padx=22, pady=4)
            tk.Label(
                row,
                text=str(level),
                bg=color,
                fg=self.COLORS["navy"],
                width=2,
                font=("Segoe UI", 8, "bold"),
            ).pack(side="left")
            tk.Label(
                row,
                text=label,
                bg=self.COLORS["navy"],
                fg="#d2dbea",
                font=("Segoe UI", 9),
            ).pack(side="left", padx=9)

        content = tk.Frame(shell, bg=self.COLORS["background"])
        content.pack(side="left", fill="both", expand=True, padx=34, pady=28)
        self.content = content

        header = tk.Frame(content, bg=self.COLORS["background"])
        header.pack(fill="x")
        titles = tk.Frame(header, bg=self.COLORS["background"])
        titles.pack(side="left", fill="x", expand=True)
        tk.Label(
            titles,
            text="Emergency overview",
            bg=self.COLORS["background"],
            fg=self.COLORS["navy"],
            font=("Segoe UI", 23, "bold"),
        ).pack(anchor="w")
        tk.Label(
            titles,
            text="Triage and manage patients currently awaiting care.",
            bg=self.COLORS["background"],
            fg=self.COLORS["muted"],
            font=("Segoe UI", 10),
        ).pack(anchor="w", pady=(4, 0))
        self._button(
            header,
            "＋  Register patient",
            self._open_registration,
            primary=True,
        ).pack(side="right", padx=(12, 0), pady=8)

        self.stats = tk.Frame(content, bg=self.COLORS["background"])
        self.stats.pack(fill="x", pady=(25, 22))

        panel = tk.Frame(
            content,
            bg=self.COLORS["surface"],
            highlightbackground=self.COLORS["border"],
            highlightthickness=1,
        )
        panel.pack(fill="both", expand=True)

        panel_header = tk.Frame(panel, bg=self.COLORS["surface"])
        panel_header.pack(fill="x", padx=20, pady=(18, 14))
        self.table_title = tk.Label(
            panel_header,
            text="Patients by priority",
            bg=self.COLORS["surface"],
            fg=self.COLORS["navy"],
            font=("Segoe UI", 13, "bold"),
        )
        self.table_title.pack(side="left")

        search_area = tk.Frame(panel_header, bg=self.COLORS["surface"])
        search_area.pack(side="right")
        self.search_entry = ttk.Entry(search_area, width=19)
        self.search_entry.pack(side="left", ipady=5)
        self.search_entry.bind("<Return>", lambda _event: self._search_patient())
        self._button(search_area, "Search ID", self._search_patient).pack(
            side="left", padx=(7, 0)
        )
        self._button(search_area, "Show all", self._clear_search).pack(
            side="left", padx=(7, 0)
        )

        columns = ("id", "name", "age", "severity", "priority")
        self.table = ttk.Treeview(panel, columns=columns, show="headings")
        self.table.heading("id", text="PATIENT ID")
        self.table.heading("name", text="PATIENT NAME")
        self.table.heading("age", text="AGE")
        self.table.heading("severity", text="SEVERITY")
        self.table.heading("priority", text="TRIAGE")
        self.table.column("id", width=120, anchor="w")
        self.table.column("name", width=250, anchor="w")
        self.table.column("age", width=80, anchor="center")
        self.table.column("severity", width=180, anchor="w")
        self.table.column("priority", width=130, anchor="w")
        self.table.pack(fill="both", expand=True, padx=20)
        self.table.tag_configure("critical", foreground=self.COLORS["critical"])
        self.table.tag_configure("high", foreground=self.COLORS["high"])
        self.table.tag_configure("medium", foreground=self.COLORS["medium"])
        self.table.tag_configure("low", foreground=self.COLORS["low"])

        footer = tk.Frame(panel, bg=self.COLORS["surface"])
        footer.pack(fill="x", padx=20, pady=18)
        self.status_label = tk.Label(
            footer,
            text="Ready",
            bg=self.COLORS["surface"],
            fg=self.COLORS["muted"],
            font=("Segoe UI", 9),
        )
        self.status_label.pack(side="left")
        actions = tk.Frame(footer, bg=self.COLORS["surface"])
        actions.pack(side="right")
        self._button(actions, "Undo registration", self._undo_registration).pack(
            side="left", padx=(0, 8)
        )
        self._button(
            actions,
            "Call next patient",
            self._call_next,
            primary=True,
        ).pack(side="left")

    def _nav_button(
        self, parent: tk.Frame, label: str, command, active: bool = False
    ) -> None:
        button = tk.Button(
            parent,
            text="  " + label,
            command=command,
            anchor="w",
            relief="flat",
            bd=0,
            padx=14,
            pady=11,
            bg="#293f5d" if active else self.COLORS["navy"],
            fg="#ffffff" if active else "#c1cde0",
            activebackground="#293f5d",
            activeforeground="#ffffff",
            font=("Segoe UI", 10, "bold" if active else "normal"),
            cursor="hand2",
        )
        button.pack(fill="x", padx=12, pady=2)

    def _button(
        self, parent: tk.Widget, text: str, command, primary: bool = False
    ) -> tk.Button:
        background = self.COLORS["accent"] if primary else self.COLORS["surface"]
        foreground = "#ffffff" if primary else self.COLORS["navy"]
        return tk.Button(
            parent,
            text=text,
            command=command,
            relief="flat",
            bd=0,
            padx=13,
            pady=9,
            bg=background,
            fg=foreground,
            activebackground=self.COLORS["accent_dark"] if primary else "#f1f5f9",
            activeforeground="#ffffff" if primary else self.COLORS["navy"],
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        )

    def _render_stats(self, patients: List[Patient]) -> None:
        for child in self.stats.winfo_children():
            child.destroy()

        critical_count = sum(patient.severity_level == 1 for patient in patients)
        cards = [
            ("ACTIVE PATIENTS", str(len(patients)), "Currently registered"),
            ("WAITING", str(len(patients)), "Awaiting triage"),
            ("CRITICAL", str(critical_count), "Priority level 1"),
        ]
        for index, (label, value, detail) in enumerate(cards):
            card = tk.Frame(
                self.stats,
                bg=self.COLORS["surface"],
                highlightbackground=self.COLORS["border"],
                highlightthickness=1,
                padx=17,
                pady=14,
            )
            card.pack(side="left", fill="x", expand=True, padx=(0 if index == 0 else 12, 0))
            tk.Label(
                card,
                text=label,
                bg=self.COLORS["surface"],
                fg=self.COLORS["muted"],
                font=("Segoe UI", 8, "bold"),
            ).pack(anchor="w")
            tk.Label(
                card,
                text=value,
                bg=self.COLORS["surface"],
                fg=self.COLORS["navy"],
                font=("Segoe UI", 22, "bold"),
            ).pack(anchor="w", pady=(4, 0))
            tk.Label(
                card,
                text=detail,
                bg=self.COLORS["surface"],
                fg=self.COLORS["muted"],
                font=("Segoe UI", 8),
            ).pack(anchor="w", pady=(2, 0))

    def _refresh(self) -> None:
        patients = self.service.patients()
        self._render_stats(patients)
        self.table.delete(*self.table.get_children())
        if self.search_result is not None:
            patient = self.service.search_by_id(self.search_result)
            patients = [patient] if patient is not None else []
            self.table_title.configure(text=f"Search result · ID {self.search_result}")
        elif self.show_priority_order:
            patients = self.service.waiting_queue()
            self.table_title.configure(text="Patients by priority")
        else:
            self.table_title.configure(text="Patient directory · Registration order")

        for patient in patients:
            severity = patient.severity_level
            label = SEVERITY_LABELS.get(severity, "Unknown")
            self.table.insert(
                "",
                "end",
                values=(
                    patient.patient_id,
                    patient.name,
                    patient.age,
                    f"{severity} · {label}",
                    label.upper(),
                ),
                tags=(label.lower(),),
            )

    def _show_priority(self) -> None:
        self.show_priority_order = True
        self.search_result = None
        self._refresh()

    def _show_all(self) -> None:
        self.show_priority_order = False
        self.search_result = None
        self._refresh()

    def _open_registration(self) -> None:
        dialog = tk.Toplevel(self.root)
        dialog.title("Register patient")
        dialog.configure(bg=self.COLORS["surface"])
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()

        body = tk.Frame(dialog, bg=self.COLORS["surface"], padx=26, pady=22)
        body.pack(fill="both", expand=True)
        tk.Label(
            body,
            text="Register a patient",
            bg=self.COLORS["surface"],
            fg=self.COLORS["navy"],
            font=("Segoe UI", 16, "bold"),
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 16))

        patient_id = tk.StringVar()
        name = tk.StringVar()
        age = tk.StringVar()
        severity = tk.StringVar(value="1 · Critical")
        fields = [
            ("Patient ID", patient_id),
            ("Full name", name),
            ("Age", age),
        ]
        for row, (label, variable) in enumerate(fields, start=1):
            tk.Label(
                body,
                text=label,
                bg=self.COLORS["surface"],
                fg=self.COLORS["navy"],
                font=("Segoe UI", 9, "bold"),
            ).grid(row=row, column=0, sticky="w", pady=7, padx=(0, 18))
            ttk.Entry(body, textvariable=variable, width=30).grid(
                row=row, column=1, sticky="ew", pady=7
            )

        tk.Label(
            body,
            text="Severity",
            bg=self.COLORS["surface"],
            fg=self.COLORS["navy"],
            font=("Segoe UI", 9, "bold"),
        ).grid(row=4, column=0, sticky="w", pady=7, padx=(0, 18))
        ttk.Combobox(
            body,
            textvariable=severity,
            values=[f"{level} · {label}" for level, label in SEVERITY_LABELS.items()],
            state="readonly",
            width=27,
        ).grid(row=4, column=1, sticky="ew", pady=7)

        def submit() -> None:
            try:
                new_patient = Patient(
                    int(patient_id.get().strip()),
                    name.get().strip(),
                    int(age.get().strip()),
                    int(severity.get().split("·", 1)[0].strip()),
                )
                if new_patient.patient_id < 1:
                    raise ValueError("Patient ID must be at least 1.")
                if not new_patient.name:
                    raise ValueError("Patient name cannot be empty.")
                if not 0 <= new_patient.age <= 120:
                    raise ValueError("Age must be between 0 and 120.")
            except ValueError as error:
                messagebox.showerror("Invalid patient details", str(error), parent=dialog)
                return

            try:
                self.service.register(new_patient)
            except ValueError as error:
                messagebox.showerror("Registration failed", str(error), parent=dialog)
                return

            self.search_result = None
            self.show_priority_order = True
            self.status_label.configure(text=f"Registered {new_patient.name}.")
            self._refresh()
            dialog.destroy()

        buttons = tk.Frame(body, bg=self.COLORS["surface"])
        buttons.grid(row=5, column=0, columnspan=2, sticky="e", pady=(18, 0))
        self._button(buttons, "Cancel", dialog.destroy).pack(side="left", padx=(0, 8))
        self._button(buttons, "Save patient", submit, primary=True).pack(side="left")
        dialog.bind("<Return>", lambda _event: submit())
        dialog.bind("<Escape>", lambda _event: dialog.destroy())

    def _search_patient(self) -> None:
        query = self.search_entry.get().strip()
        try:
            patient_id = int(query)
            if patient_id < 1:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid patient ID", "Enter a positive whole number.")
            return

        patient = self.service.search_by_id(patient_id)
        if patient is None:
            self.search_result = None
            self._refresh()
            messagebox.showinfo("No match", f"No patient found with ID {patient_id}.")
            return

        self.search_result = patient_id
        self._refresh()
        self.status_label.configure(text=f"Found {patient.name} (ID {patient_id}).")

    def _clear_search(self) -> None:
        self.search_entry.delete(0, "end")
        self.search_result = None
        self._refresh()

    def _call_next(self) -> None:
        patient = self.service.call_most_critical()
        if patient is None:
            messagebox.showinfo("Queue is empty", "There are no patients waiting.")
            return
        self.search_result = None
        self.status_label.configure(
            text=f"Calling {patient.name} · {SEVERITY_LABELS[patient.severity_level]} priority."
        )
        self._refresh()

    def _undo_registration(self) -> None:
        patient = self.service.undo_last_registration()
        if patient is None:
            messagebox.showinfo("Nothing to undo", "There are no registrations to undo.")
            return
        self.search_result = None
        self.status_label.configure(text=f"Undid registration of {patient.name}.")
        self._refresh()


def main() -> None:
    """Launch the desktop application."""
    root = tk.Tk()
    HospitalEmergencyApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
