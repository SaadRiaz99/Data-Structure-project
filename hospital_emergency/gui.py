"""Modern animated Tkinter desktop interface for the emergency system.

Run with ``python -m hospital_emergency`` or ``python -m hospital_emergency.gui``.
Only the Python standard library is used.
"""

import math
import time
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Callable, Dict, List, Optional

from hospital_emergency.models.patient import (
    MAX_AGE,
    MIN_AGE,
    SEVERITY_LABELS,
    Patient,
)
from hospital_emergency.services.patient_service import PatientService

# --------------------------------------------------------------------------- #
# Theme
# --------------------------------------------------------------------------- #
BG = "#0B1220"
SURFACE = "#111A2E"
CARD = "#16213A"
CARD_HOVER = "#1C2946"
BORDER = "#24314D"
INPUT = "#0E1729"
TEXT = "#E6EAF2"
MUTED = "#8A97B1"
ACCENT = "#38BDF8"
ACCENT_DARK = "#0EA5E9"
SUCCESS = "#22C55E"
DANGER = "#F43F5E"

SEVERITY_COLORS = {
    1: "#F43F5E",  # Critical
    2: "#F97316",  # High
    3: "#EAB308",  # Medium
    4: "#22C55E",  # Low
}

FONT = "Segoe UI"
FILE_TYPES = [
    ("CSV files", "*.csv"),
    ("JSON files", "*.json"),
    ("All files", "*.*"),
]


# --------------------------------------------------------------------------- #
# Colour helpers used by the animations
# --------------------------------------------------------------------------- #
def _hex_to_rgb(color: str):
    color = color.lstrip("#")
    return tuple(int(color[i:i + 2], 16) for i in (0, 2, 4))


def blend(start: str, end: str, t: float) -> str:
    """Linearly mix two hex colours; t=0 gives start, t=1 gives end."""
    t = max(0.0, min(1.0, t))
    a, b = _hex_to_rgb(start), _hex_to_rgb(end)
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def ease_out_cubic(t: float) -> float:
    return 1 - (1 - t) ** 3


class Animator:
    """Small frame-based tween helper built on ``widget.after``."""

    def __init__(self, root: tk.Misc, enabled: bool = True) -> None:
        self.root = root
        self.enabled = enabled
        self._jobs: Dict[str, str] = {}

    def tween(
        self,
        key: str,
        duration_ms: int,
        step: Callable[[float], None],
        done: Optional[Callable[[], None]] = None,
        easing: Callable[[float], float] = ease_out_cubic,
    ) -> None:
        """Call ``step(progress)`` each frame; a new tween with the same key
        cancels the previous one so animations never fight each other."""
        self.cancel(key)
        if not self.enabled or duration_ms <= 0:
            step(1.0)
            if done:
                done()
            return

        start = time.perf_counter()

        def frame() -> None:
            elapsed = (time.perf_counter() - start) * 1000
            progress = min(1.0, elapsed / duration_ms)
            try:
                step(easing(progress))
            except tk.TclError:  # widget destroyed mid-animation
                self._jobs.pop(key, None)
                return
            if progress < 1.0:
                self._jobs[key] = self.root.after(16, frame)
            else:
                self._jobs.pop(key, None)
                if done:
                    done()

        frame()

    def cancel(self, key: str) -> None:
        job = self._jobs.pop(key, None)
        if job is not None:
            try:
                self.root.after_cancel(job)
            except tk.TclError:
                pass

    def cancel_all(self) -> None:
        for key in list(self._jobs):
            self.cancel(key)


# --------------------------------------------------------------------------- #
# Reusable widgets
# --------------------------------------------------------------------------- #
class HoverButton(tk.Label):
    """Flat button whose background fades smoothly on hover."""

    def __init__(
        self,
        parent: tk.Misc,
        text: str,
        command: Callable[[], None],
        animator: Animator,
        bg: str = CARD,
        hover: str = CARD_HOVER,
        fg: str = TEXT,
        bold: bool = False,
        padx: int = 14,
        pady: int = 8,
    ) -> None:
        super().__init__(
            parent,
            text=text,
            bg=bg,
            fg=fg,
            font=(FONT, 10, "bold" if bold else "normal"),
            padx=padx,
            pady=pady,
            cursor="hand2",
        )
        self._command = command
        self._animator = animator
        self._base = bg
        self._hover = hover
        self._fg = fg
        self._enabled = True
        self._key = f"hover-{id(self)}"
        self.bind("<Enter>", lambda _e: self._fade(self._hover))
        self.bind("<Leave>", lambda _e: self._fade(self._base))
        self.bind("<Button-1>", self._click)

    def _fade(self, target: str) -> None:
        if not self._enabled:
            return
        start = self.cget("bg")
        self._animator.tween(
            self._key, 140, lambda t: self.configure(bg=blend(start, target, t))
        )

    def _click(self, _event=None) -> None:
        if self._enabled:
            self.invoke()

    def invoke(self) -> None:
        if self._enabled:
            self._command()

    def set_enabled(self, enabled: bool) -> None:
        self._enabled = enabled
        self._animator.cancel(self._key)
        self.configure(
            bg=self._base if enabled else BORDER,
            fg=self._fg if enabled else MUTED,
            cursor="hand2" if enabled else "arrow",
        )

    @property
    def enabled(self) -> bool:
        return self._enabled


class Card(tk.Frame):
    """Rounded-looking surface with a thin border."""

    def __init__(self, parent: tk.Misc, **kwargs) -> None:
        super().__init__(
            parent,
            bg=CARD,
            highlightthickness=1,
            highlightbackground=BORDER,
            **kwargs,
        )


class StatCard(Card):
    """Statistic tile whose number counts up/down when it changes."""

    def __init__(
        self, parent: tk.Misc, title: str, color: str, animator: Animator
    ) -> None:
        super().__init__(parent)
        self._animator = animator
        self._value = 0
        self._key = f"stat-{id(self)}"
        self.accent = tk.Frame(self, bg=color, height=3)
        self.accent.pack(fill="x", side="top")
        tk.Label(
            self, text=title.upper(), bg=CARD, fg=MUTED, font=(FONT, 9, "bold")
        ).pack(anchor="w", padx=16, pady=(10, 0))
        self.number = tk.Label(
            self, text="0", bg=CARD, fg=TEXT, font=(FONT, 22, "bold")
        )
        self.number.pack(anchor="w", padx=16, pady=(0, 8))
        self._color = color

    @property
    def value(self) -> int:
        return self._value

    def set_value(self, value: int) -> None:
        start = self._value
        self._value = value
        if start == value:
            self.number.configure(text=str(value))
            return

        def step(t: float) -> None:
            self.number.configure(
                text=str(round(start + (value - start) * t)),
                fg=blend(self._color, TEXT, t),
            )

        self._animator.tween(self._key, 550, step)


class PlaceholderEntry(tk.Entry):
    """Entry with grey placeholder text and an animated focus border."""

    def __init__(
        self, parent: tk.Misc, placeholder: str, animator: Animator, **kwargs
    ) -> None:
        self.var = kwargs.pop("textvariable", None) or tk.StringVar()
        super().__init__(
            parent,
            textvariable=self.var,
            bg=INPUT,
            fg=TEXT,
            insertbackground=TEXT,
            relief="flat",
            font=(FONT, 11),
            highlightthickness=2,
            highlightbackground=BORDER,
            highlightcolor=BORDER,
            **kwargs,
        )
        self._placeholder = placeholder
        self._animator = animator
        self._showing_placeholder = False
        self._key = f"focus-{id(self)}"
        self.bind("<FocusIn>", self._focus_in)
        self.bind("<FocusOut>", self._focus_out)
        self._show_placeholder()

    def value(self) -> str:
        return "" if self._showing_placeholder else self.var.get().strip()

    def set(self, text: str) -> None:
        self._showing_placeholder = False
        self.configure(fg=TEXT)
        self.var.set(text)
        if not text and self.focus_get() is not self:
            self._show_placeholder()

    def _show_placeholder(self) -> None:
        if not self.var.get():
            self._showing_placeholder = True
            self.configure(fg=MUTED)
            self.var.set(self._placeholder)

    def _animate_border(self, target: str) -> None:
        start = self.cget("highlightbackground")

        def step(t: float) -> None:
            color = blend(start, target, t)
            self.configure(highlightbackground=color, highlightcolor=color)

        self._animator.tween(self._key, 180, step)

    def _focus_in(self, _event=None) -> None:
        if self._showing_placeholder:
            self._showing_placeholder = False
            self.var.set("")
            self.configure(fg=TEXT)
        self._animate_border(ACCENT)

    def _focus_out(self, _event=None) -> None:
        self._show_placeholder()
        self._animate_border(BORDER)


# --------------------------------------------------------------------------- #
# Main application
# --------------------------------------------------------------------------- #
class HospitalApp:
    """The main window. All actions are methods so they can be unit tested."""

    def __init__(
        self,
        root: tk.Tk,
        service: Optional[PatientService] = None,
        animate: bool = True,
    ) -> None:
        self.root = root
        self.service = service or PatientService()
        self.animator = Animator(root, enabled=animate)
        self.view_mode = "queue"  # "queue" (priority order) or "all"
        self.severity_var = tk.IntVar(value=2)
        self.last_message = ""
        self._toast: Optional[tk.Frame] = None
        self._pulse_phase = 0.0
        self._pulse_job: Optional[str] = None
        self._clock_job: Optional[str] = None

        root.title("Hospital Emergency Management System")
        root.configure(bg=BG)
        width = min(1280, root.winfo_screenwidth() - 40)
        height = min(840, root.winfo_screenheight() - 80)
        root.geometry(f"{width}x{height}")
        root.minsize(1080, 700)

        self._configure_styles()
        self._build_header()
        self._build_stats()
        self._build_body()
        self._bind_shortcuts()

        self.refresh()
        self._validate_id()
        self._start_pulse()
        self._fade_in_window()

    # ------------------------------------------------------------------ #
    # Layout
    # ------------------------------------------------------------------ #
    def _configure_styles(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(
            "Patients.Treeview",
            background=CARD,
            fieldbackground=CARD,
            foreground=TEXT,
            rowheight=34,
            borderwidth=0,
            font=(FONT, 10),
        )
        style.configure(
            "Patients.Treeview.Heading",
            background=SURFACE,
            foreground=MUTED,
            relief="flat",
            font=(FONT, 9, "bold"),
            padding=(10, 8),
        )
        style.map(
            "Patients.Treeview",
            background=[("selected", "#1E3A5F")],
            foreground=[("selected", TEXT)],
        )
        style.map("Patients.Treeview.Heading", background=[("active", CARD)])
        style.layout(
            "Patients.Treeview", [("Treeview.treearea", {"sticky": "nswe"})]
        )
        style.layout(
            "Dark.Vertical.TScrollbar",
            [(
                "Vertical.Scrollbar.trough",
                {
                    "sticky": "ns",
                    "children": [
                        ("Vertical.Scrollbar.thumb", {"expand": "1", "sticky": "nswe"})
                    ],
                },
            )],
        )
        style.configure(
            "Dark.Vertical.TScrollbar",
            background=BORDER,
            troughcolor=CARD,
            bordercolor=CARD,
            lightcolor=BORDER,
            darkcolor=BORDER,
            gripcount=0,
            relief="flat",
            width=8,
        )
        style.map("Dark.Vertical.TScrollbar", background=[("active", MUTED)])

    def _build_header(self) -> None:
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=28, pady=(18, 6))

        logo = tk.Canvas(header, width=46, height=46, bg=BG, highlightthickness=0)
        logo.pack(side="left")
        logo.create_oval(2, 2, 44, 44, fill=DANGER, outline="")
        logo.create_rectangle(19, 11, 27, 35, fill="white", outline="")
        logo.create_rectangle(11, 19, 35, 27, fill="white", outline="")

        titles = tk.Frame(header, bg=BG)
        titles.pack(side="left", padx=14)
        self.title_label = tk.Label(
            titles,
            text="Emergency Department",
            bg=BG,
            fg=TEXT,
            font=(FONT, 20, "bold"),
        )
        self.title_label.pack(anchor="w")
        tk.Label(
            titles,
            text="Triage, priority queue and patient records",
            bg=BG,
            fg=MUTED,
            font=(FONT, 10),
        ).pack(anchor="w")

        self.clock_label = tk.Label(
            header, text="", bg=BG, fg=MUTED, font=(FONT, 11)
        )
        self.clock_label.pack(side="right")
        self._tick_clock()

    def _build_stats(self) -> None:
        row = tk.Frame(self.root, bg=BG)
        row.pack(fill="x", padx=28, pady=8)
        self.stat_cards: Dict[str, StatCard] = {}
        specs = [("total", "Total patients", ACCENT)] + [
            (label.lower(), label, SEVERITY_COLORS[level])
            for level, label in SEVERITY_LABELS.items()
        ]
        for column, (key, title, color) in enumerate(specs):
            card = StatCard(row, title, color, self.animator)
            card.grid(row=0, column=column, sticky="nsew", padx=(0 if column == 0 else 12, 0))
            row.grid_columnconfigure(column, weight=1, uniform="stats")
            self.stat_cards[key] = card

    def _build_body(self) -> None:
        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=28, pady=(8, 20))
        body.grid_columnconfigure(0, weight=0, minsize=340)
        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(0, weight=1)

        left = tk.Frame(body, bg=BG)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        self._build_form(left)
        self._build_next_up(left)

        right = Card(body)
        right.grid(row=0, column=1, sticky="nsew")
        self._build_table(right)

    def _section_title(self, parent: tk.Misc, text: str) -> None:
        tk.Label(
            parent, text=text, bg=CARD, fg=TEXT, font=(FONT, 13, "bold")
        ).pack(anchor="w", padx=18, pady=(14, 2))

    def _field_label(self, parent: tk.Misc, text: str) -> None:
        tk.Label(
            parent, text=text, bg=CARD, fg=MUTED, font=(FONT, 9, "bold")
        ).pack(anchor="w", padx=18, pady=(8, 3))

    def _build_form(self, parent: tk.Misc) -> None:
        card = Card(parent)
        card.pack(fill="x")
        self._section_title(card, "Register patient")

        self._field_label(card, "PATIENT ID (PRIMARY KEY)")
        id_row = tk.Frame(card, bg=CARD)
        id_row.pack(fill="x", padx=18)
        self.id_entry = PlaceholderEntry(id_row, "e.g. 131", self.animator, width=14)
        self.id_entry.pack(side="left", fill="x", expand=True, ipady=6)
        HoverButton(
            id_row, "Next free ID", self.fill_next_id, self.animator,
            bg=SURFACE, hover=BORDER, fg=ACCENT, padx=10, pady=6,
        ).pack(side="left", padx=(8, 0))
        self.id_status = tk.Label(
            card, text="", bg=CARD, fg=MUTED, font=(FONT, 9), anchor="w"
        )
        self.id_status.pack(fill="x", padx=18, pady=(4, 0))
        self.id_entry.var.trace_add("write", lambda *_: self._validate_id())

        labels = tk.Frame(card, bg=CARD)
        labels.pack(fill="x", padx=18, pady=(8, 3))
        tk.Label(labels, text="FULL NAME", bg=CARD, fg=MUTED, font=(FONT, 9, "bold")).pack(side="left")
        tk.Label(
            labels, text=f"AGE ({MIN_AGE}-{MAX_AGE})", bg=CARD, fg=MUTED,
            font=(FONT, 9, "bold"), width=11, anchor="w",
        ).pack(side="right")
        name_row = tk.Frame(card, bg=CARD)
        name_row.pack(fill="x", padx=18)
        self.age_entry = PlaceholderEntry(name_row, "Years", self.animator, width=9)
        self.age_entry.pack(side="right", ipady=6, padx=(8, 0))
        self.name_entry = PlaceholderEntry(name_row, "Patient name", self.animator)
        self.name_entry.pack(side="left", fill="x", expand=True, ipady=6)

        self._field_label(card, "SEVERITY")
        seg = tk.Frame(card, bg=CARD)
        seg.pack(fill="x", padx=18)
        self.severity_buttons: Dict[int, tk.Label] = {}
        for column, (level, label) in enumerate(SEVERITY_LABELS.items()):
            button = tk.Label(
                seg, text=label, bg=SURFACE, fg=MUTED, font=(FONT, 9, "bold"),
                pady=7, cursor="hand2",
            )
            button.grid(row=0, column=column, sticky="ew", padx=(0 if column == 0 else 6, 0))
            seg.grid_columnconfigure(column, weight=1, uniform="sev")
            button.bind("<Button-1>", lambda _e, lv=level: self.set_severity(lv))
            self.severity_buttons[level] = button
        self.set_severity(self.severity_var.get())

        self.form_error = tk.Label(
            card, text="", bg=CARD, fg=DANGER, font=(FONT, 9), anchor="w",
            wraplength=300, justify="left",
        )
        self.form_error.pack(fill="x", padx=18, pady=(6, 0))

        self.register_button = HoverButton(
            card, "Register patient", self.register_from_form, self.animator,
            bg=ACCENT_DARK, hover=ACCENT, fg="#04111F", bold=True, pady=10,
        )
        self.register_button.pack(fill="x", padx=18, pady=(4, 16))

    def _build_next_up(self, parent: tk.Misc) -> None:
        card = Card(parent)
        card.pack(fill="x", pady=(14, 0))
        self.next_card = card
        title_row = tk.Frame(card, bg=CARD)
        title_row.pack(fill="x", padx=18, pady=(14, 2))
        tk.Label(
            title_row, text="Next in queue", bg=CARD, fg=TEXT, font=(FONT, 13, "bold")
        ).pack(side="left")
        self.call_button = HoverButton(
            title_row, "Call next  ▶", self.call_next, self.animator,
            bg="#BE123C", hover=DANGER, fg="white", bold=True, padx=12, pady=6,
        )
        self.call_button.pack(side="right")

        row = tk.Frame(card, bg=CARD)
        row.pack(fill="x", padx=18, pady=(8, 14))
        self.pulse = tk.Canvas(row, width=36, height=36, bg=CARD, highlightthickness=0)
        self.pulse.pack(side="left")
        self.pulse_ring = self.pulse.create_oval(4, 4, 32, 32, outline=MUTED, width=2)
        self.pulse_dot = self.pulse.create_oval(12, 12, 24, 24, fill=MUTED, outline="")

        info = tk.Frame(row, bg=CARD)
        info.pack(side="left", padx=12, fill="x", expand=True)
        self.next_name = tk.Label(
            info, text="Queue is empty", bg=CARD, fg=TEXT,
            font=(FONT, 13, "bold"), anchor="w",
        )
        self.next_name.pack(fill="x")
        self.next_detail = tk.Label(
            info, text="Register a patient to begin", bg=CARD, fg=MUTED,
            font=(FONT, 9), anchor="w",
        )
        self.next_detail.pack(fill="x")


    def _build_table(self, parent: tk.Misc) -> None:
        top = tk.Frame(parent, bg=CARD)
        top.pack(fill="x", padx=18, pady=(16, 10))
        self.table_title = tk.Label(
            top, text="Waiting queue", bg=CARD, fg=TEXT, font=(FONT, 13, "bold")
        )
        self.table_title.pack(side="left")

        self.view_buttons: Dict[str, tk.Label] = {}
        toggle = tk.Frame(top, bg=SURFACE)
        toggle.pack(side="right")
        for mode, text in (("queue", "Priority queue"), ("all", "Registration order")):
            button = tk.Label(
                toggle, text=text, bg=SURFACE, fg=MUTED, font=(FONT, 9, "bold"),
                padx=12, pady=6, cursor="hand2",
            )
            button.pack(side="left", padx=2, pady=2)
            button.bind("<Button-1>", lambda _e, m=mode: self.set_view(m))
            self.view_buttons[mode] = button

        search_row = tk.Frame(parent, bg=CARD)
        search_row.pack(fill="x", padx=18)
        self.search_entry = PlaceholderEntry(
            search_row, "Search by ID (binary search) or name", self.animator
        )
        self.search_entry.pack(fill="x", ipady=6)
        self.search_entry.var.trace_add("write", lambda *_: self.refresh_table())

        table_frame = tk.Frame(parent, bg=CARD)
        table_frame.pack(fill="both", expand=True, padx=18, pady=12)
        columns = ("rank", "id", "name", "age", "severity")
        self.tree = ttk.Treeview(
            table_frame, columns=columns, show="headings",
            style="Patients.Treeview", selectmode="browse",
        )
        headings = {
            "rank": ("#", 50, "center"),
            "id": ("Patient ID", 110, "center"),
            "name": ("Name", 260, "w"),
            "age": ("Age", 70, "center"),
            "severity": ("Severity", 150, "w"),
        }
        for column, (text, width, anchor) in headings.items():
            self.tree.heading(column, text=text, anchor=anchor)
            self.tree.column(column, width=width, anchor=anchor, stretch=column == "name")
        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.tree.yview,
            style="Dark.Vertical.TScrollbar",
        )
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.tag_configure("odd", background=CARD)
        self.tree.tag_configure("even", background="#19253F")
        for level, color in SEVERITY_COLORS.items():
            self.tree.tag_configure(f"sev{level}", foreground=blend(color, TEXT, 0.25))

        self.empty_label = tk.Label(
            table_frame, text="No patients to show", bg=CARD, fg=MUTED, font=(FONT, 11)
        )

        actions = tk.Frame(parent, bg=CARD)
        actions.pack(fill="x", padx=18, pady=(0, 16))
        self.undo_button = HoverButton(actions, "↶  Undo", self.undo, self.animator, bg=SURFACE, hover=BORDER)
        self.undo_button.pack(side="left")
        HoverButton(actions, "Discharge", self.remove_selected, self.animator, bg=SURFACE, hover=BORDER).pack(side="left", padx=8)
        HoverButton(actions, "Clear all", self.clear_all, self.animator, bg=SURFACE, hover="#3B1622", fg=DANGER).pack(side="left")

        HoverButton(actions, "Save…", self.ask_save, self.animator, bg=SURFACE, hover=BORDER, fg=ACCENT).pack(side="right")
        HoverButton(actions, "Open…", self.ask_load, self.animator, bg=SURFACE, hover=BORDER, fg=ACCENT).pack(side="right", padx=8)
        HoverButton(actions, "Sample data", self.load_sample, self.animator, bg=SURFACE, hover=BORDER, fg=ACCENT).pack(side="right")

        self.set_view(self.view_mode)

    def _bind_shortcuts(self) -> None:
        self.root.bind("<Control-z>", lambda _e: self.undo())
        self.root.bind("<Control-s>", lambda _e: self.ask_save())
        self.root.bind("<Control-o>", lambda _e: self.ask_load())
        self.root.bind("<F5>", lambda _e: self.call_next())
        for entry in (self.id_entry, self.name_entry, self.age_entry):
            entry.bind("<Return>", lambda _e: self.register_from_form())

    # ------------------------------------------------------------------ #
    # Small UI behaviours
    # ------------------------------------------------------------------ #
    def _tick_clock(self) -> None:
        self.clock_label.configure(text=time.strftime("%a %d %b  %H:%M:%S"))
        self._clock_job = self.root.after(1000, self._tick_clock)

    def _fade_in_window(self) -> None:
        if not self.animator.enabled:
            return
        try:
            self.root.attributes("-alpha", 0.0)
        except tk.TclError:
            return
        self.animator.tween(
            "window-fade", 450, lambda t: self.root.attributes("-alpha", t)
        )

    def _start_pulse(self) -> None:
        if not self.animator.enabled:
            return

        def frame() -> None:
            self._pulse_phase = (self._pulse_phase + 0.06) % (2 * math.pi)
            next_patient = self.service.peek_most_critical()
            if next_patient is None:
                color = MUTED
                speed = 0.0
            else:
                color = SEVERITY_COLORS[next_patient.severity_level]
                speed = 1.0 if next_patient.severity_level == 1 else 0.4
            wave = (math.sin(self._pulse_phase * (1 + speed * 2)) + 1) / 2
            grow = 4 * wave * (1 if speed else 0)
            try:
                self.pulse.coords(self.pulse_ring, 4 - grow / 2, 4 - grow / 2, 32 + grow / 2, 32 + grow / 2)
                self.pulse.itemconfigure(self.pulse_ring, outline=blend(CARD, color, 1 - wave * 0.7))
                self.pulse.itemconfigure(self.pulse_dot, fill=color)
            except tk.TclError:
                return
            self._pulse_job = self.root.after(33, frame)

        frame()

    def set_severity(self, level: int) -> None:
        self.severity_var.set(level)
        for value, button in self.severity_buttons.items():
            color = SEVERITY_COLORS[value]
            if value == level:
                button.configure(bg=color, fg="#0B1220")
            else:
                button.configure(bg=SURFACE, fg=blend(color, MUTED, 0.3))

    def set_view(self, mode: str) -> None:
        self.view_mode = mode
        for value, button in self.view_buttons.items():
            if value == mode:
                button.configure(bg=ACCENT_DARK, fg="#04111F")
            else:
                button.configure(bg=SURFACE, fg=MUTED)
        self.table_title.configure(
            text="Waiting queue" if mode == "queue" else "All registered patients"
        )
        self.refresh_table(animate=True)

    def _validate_id(self) -> Optional[int]:
        """Live primary-key check shown under the ID field."""
        raw = self.id_entry.value()
        if not raw:
            self.id_status.configure(text="Every patient needs a unique ID", fg=MUTED)
            return None
        if not raw.isdigit() or int(raw) < 1:
            self.id_status.configure(text="ID must be a positive whole number", fg=DANGER)
            return None
        patient_id = int(raw)
        existing = self.service.search_by_id(patient_id)
        if existing is not None:
            self.id_status.configure(
                text=f"ID {patient_id} already exists ({existing.name})", fg=DANGER
            )
            return None
        self.id_status.configure(text=f"ID {patient_id} is available", fg=SUCCESS)
        return patient_id

    def fill_next_id(self) -> None:
        self.id_entry.set(str(self.service.next_available_id()))
        self._validate_id()

    def _shake(self, widget: tk.Widget) -> None:
        """Horizontal shake used to signal invalid input."""
        if not hasattr(widget, "_shake_base"):
            base_padx = widget.pack_info().get("padx", 0)
            if isinstance(base_padx, (tuple, list)):
                base_padx = base_padx[0]
            widget._shake_base = int(base_padx)  # type: ignore[attr-defined]
        base = widget._shake_base  # type: ignore[attr-defined]

        def step(t: float) -> None:
            offset = int(math.sin(t * math.pi * 6) * 8 * (1 - t))
            widget.pack_configure(padx=(max(0, base + offset), max(0, base - offset)))

        self.animator.tween(
            f"shake-{id(widget)}", 420, step,
            done=lambda: widget.pack_configure(padx=base),
            easing=lambda t: t,
        )

    # ------------------------------------------------------------------ #
    # Toast notifications
    # ------------------------------------------------------------------ #
    def notify(self, message: str, kind: str = "info") -> None:
        """Slide a toast down into the top-right corner."""
        self.last_message = message
        color = {"info": ACCENT, "success": SUCCESS, "error": DANGER}.get(kind, ACCENT)
        if self._toast is not None:
            self._toast.destroy()
        toast = tk.Frame(self.root, bg=SURFACE, highlightthickness=1, highlightbackground=color)
        tk.Frame(toast, bg=color, width=4).pack(side="left", fill="y")
        tk.Label(
            toast, text=message, bg=SURFACE, fg=TEXT, font=(FONT, 10),
            padx=14, pady=10, wraplength=380, justify="left",
        ).pack(side="left")
        self._toast = toast

        def slide_in(t: float) -> None:
            toast.place(relx=1.0, rely=0.0, x=-28, y=-70 + 88 * t, anchor="ne")

        def slide_out(t: float) -> None:
            toast.place(relx=1.0, rely=0.0, x=-28 + 480 * t, y=18, anchor="ne")

        def leave() -> None:
            if self._toast is toast:
                self.animator.tween("toast", 320, slide_out, done=lambda: self._drop_toast(toast))

        self.animator.tween(
            "toast", 320, slide_in,
            done=lambda: self.root.after(2600, leave) if self.animator.enabled else None,
        )

    def _drop_toast(self, toast: tk.Frame) -> None:
        if self._toast is toast:
            self._toast = None
        toast.destroy()

    # ------------------------------------------------------------------ #
    # Rendering
    # ------------------------------------------------------------------ #
    def refresh(self, highlight_id: Optional[int] = None) -> None:
        stats = self.service.statistics()
        for key, card in self.stat_cards.items():
            card.set_value(stats[key])
        self.refresh_table(highlight_id=highlight_id)
        self._refresh_next_up()
        self.undo_button.set_enabled(self.service.can_undo())
        self.call_button.set_enabled(self.service.count() > 0)
        self._validate_id()

    def visible_patients(self) -> List[Patient]:
        """Patients shown in the table after the current view and search."""
        patients = (
            self.service.waiting_queue()
            if self.view_mode == "queue"
            else self.service.patients()
        )
        query = self.search_entry.value()
        if not query:
            return patients
        if query.isdigit():
            match = self.service.search_by_id(int(query))  # binary search
            return [match] if match is not None and match in patients else []
        allowed = {p.patient_id for p in self.service.search_by_name(query)}
        return [p for p in patients if p.patient_id in allowed]

    def refresh_table(self, highlight_id: Optional[int] = None, animate: bool = False) -> None:
        self.tree.delete(*self.tree.get_children())
        patients = self.visible_patients()
        for index, patient in enumerate(patients):
            stripe = "even" if index % 2 else "odd"
            self.tree.insert(
                "", "end", iid=str(patient.patient_id),
                values=(
                    index + 1,
                    patient.patient_id,
                    patient.name,
                    patient.age,
                    f"●  {patient.severity_label}",
                ),
                tags=(stripe, f"sev{patient.severity_level}"),
            )
        if patients:
            self.empty_label.place_forget()
        else:
            self.empty_label.place(relx=0.5, rely=0.45, anchor="center")

        if highlight_id is not None and self.tree.exists(str(highlight_id)):
            self._flash_row(str(highlight_id))
        elif animate and patients:
            self._cascade_rows()

    def _flash_row(self, iid: str) -> None:
        """Fade a newly added row from the accent colour back to normal."""
        self.tree.see(iid)
        self.tree.selection_set(iid)
        original = tuple(self.tree.item(iid, "tags"))
        self.tree.item(iid, tags=original + ("flash",))

        def step(t: float) -> None:
            self.tree.tag_configure("flash", background=blend("#0369A1", CARD, t))

        def done() -> None:
            if self.tree.exists(iid):
                self.tree.item(iid, tags=original)

        self.animator.tween("flash", 900, step, done=done)

    def _cascade_rows(self) -> None:
        """Reveal rows one after another when the view changes."""
        children = list(self.tree.get_children())
        if not self.animator.enabled:
            return
        detached = children[1:]
        for iid in detached:
            self.tree.detach(iid)

        def reveal(position: int) -> None:
            if position >= len(detached):
                return
            iid = detached[position]
            if self.tree.exists(iid):
                self.tree.reattach(iid, "", "end")
            self.root.after(18, lambda: reveal(position + 1))

        reveal(0)

    def _refresh_next_up(self) -> None:
        patient = self.service.peek_most_critical()
        if patient is None:
            self.next_name.configure(text="Queue is empty")
            self.next_detail.configure(text="Register a patient to begin")
            return
        waiting = self.service.count() - 1
        self.next_name.configure(text=patient.name)
        self.next_detail.configure(
            text=(
                f"ID {patient.patient_id}  •  Age {patient.age}  •  "
                f"{patient.severity_label}  •  {waiting} more waiting"
            ),
            fg=SEVERITY_COLORS[patient.severity_level],
        )

    # ------------------------------------------------------------------ #
    # Actions
    # ------------------------------------------------------------------ #
    def read_form(self) -> Patient:
        """Build a Patient from the form or raise ValueError with a message."""
        raw_id = self.id_entry.value()
        if not raw_id:
            raise ValueError("Patient ID is required.")
        if not raw_id.isdigit() or int(raw_id) < 1:
            raise ValueError("Patient ID must be a positive whole number.")
        name = self.name_entry.value()
        if not name:
            raise ValueError("Patient name cannot be empty.")
        raw_age = self.age_entry.value()
        if not raw_age.isdigit():
            raise ValueError(f"Age must be a whole number between {MIN_AGE} and {MAX_AGE}.")
        return Patient(int(raw_id), name, int(raw_age), self.severity_var.get())

    def register_from_form(self) -> Optional[Patient]:
        try:
            patient = self.read_form()
            self.service.register(patient)
        except ValueError as error:
            self.form_error.configure(text=str(error))
            self._shake(self.register_button)
            self.notify(f"Registration failed: {error}", "error")
            return None

        self.form_error.configure(text="")
        self.id_entry.set("")
        self.name_entry.set("")
        self.age_entry.set("")
        self.refresh(highlight_id=patient.patient_id)
        self.notify(
            f"Registered {patient.name} (ID {patient.patient_id}) as {patient.severity_label}.",
            "success",
        )
        return patient

    def call_next(self) -> Optional[Patient]:
        patient = self.service.call_most_critical()
        if patient is None:
            self.notify("No patients are waiting.", "info")
            return None
        color = SEVERITY_COLORS[patient.severity_level]

        def step(t: float) -> None:
            self.next_card.configure(highlightbackground=blend(color, BORDER, t))

        self.animator.tween("call-flash", 1100, step)
        self.refresh()
        self.notify(
            f"Calling {patient.name} (ID {patient.patient_id}) with "
            f"{patient.severity_label} priority.",
            "info",
        )
        return patient

    def undo(self) -> Optional[Patient]:
        patient = self.service.undo_last_registration()
        if patient is None:
            self.notify("Nothing to undo.", "info")
            return None
        self.refresh()
        self.notify(f"Undid registration of {patient.name} (ID {patient.patient_id}).", "info")
        return patient

    def remove_selected(self) -> Optional[Patient]:
        selection = self.tree.selection()
        if not selection:
            self.notify("Select a patient in the table first.", "info")
            return None
        patient = self.service.search_by_id(int(selection[0]))
        if patient is None:
            return None
        if not messagebox.askyesno(
            "Discharge patient",
            f"Discharge {patient.name} (ID {patient.patient_id}) and remove them from the queue?",
            parent=self.root,
        ):
            return None
        self.service.remove_patient(patient.patient_id)
        self.refresh()
        self.notify(f"Discharged {patient.name} (ID {patient.patient_id}).", "success")
        return patient

    def clear_all(self) -> bool:
        if self.service.count() == 0:
            self.notify("There are no patients to clear.", "info")
            return False
        if not messagebox.askyesno(
            "Clear all patients",
            f"Remove all {self.service.count()} patients? This cannot be undone.",
            parent=self.root,
        ):
            return False
        self.service.clear()
        self.refresh()
        self.notify("All patients cleared.", "info")
        return True

    def save_to(self, path: str) -> bool:
        try:
            saved = self.service.save_to_file(path)
        except (OSError, ValueError) as error:
            self.notify(f"Save failed: {error}", "error")
            return False
        self.notify(f"Saved {self.service.count()} patient(s) to {saved.name}.", "success")
        return True

    def load_from(self, path: str, replace: bool = True) -> bool:
        try:
            loaded = self.service.load_from_file(path, replace=replace)
        except (OSError, ValueError) as error:
            self.notify(f"Load failed: {error}", "error")
            return False
        self.refresh()
        self.set_view(self.view_mode)
        self.notify(f"Loaded {len(loaded)} patient(s) from {Path(path).name}.", "success")
        return True

    def load_sample(self) -> bool:
        if self.service.count() and not messagebox.askyesno(
            "Sample data",
            "Replace the current patients with the sample records?",
            parent=self.root,
        ):
            return False
        loaded = self.service.load_sample_data("csv")
        self.refresh()
        self.set_view(self.view_mode)
        self.notify(f"Loaded {len(loaded)} sample patients.", "success")
        return True

    def ask_save(self) -> None:
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Save patients",
            defaultextension=".csv",
            filetypes=FILE_TYPES,
            initialfile="patients.csv",
        )
        if path:
            self.save_to(path)

    def ask_load(self) -> None:
        path = filedialog.askopenfilename(
            parent=self.root, title="Open patients file", filetypes=FILE_TYPES
        )
        if not path:
            return
        replace = True
        if self.service.count():
            answer = messagebox.askyesnocancel(
                "Open…",
                "Replace the current patients with this file?\n\n"
                "Yes = replace    No = add to current patients",
                parent=self.root,
            )
            if answer is None:
                return
            replace = answer
        self.load_from(path, replace=replace)

    def close(self) -> None:
        self.animator.cancel_all()
        for job in (self._pulse_job, self._clock_job):
            if job is not None:
                try:
                    self.root.after_cancel(job)
                except tk.TclError:
                    pass
        self.root.destroy()


def main() -> None:
    """Launch the desktop application."""
    try:
        # Crisp text on high-DPI Windows displays.
        import ctypes

        ctypes.windll.shcore.SetProcessDpiAwareness(1)  # type: ignore[attr-defined]
    except Exception:
        pass
    root = tk.Tk()
    app = HospitalApp(root)
    root.protocol("WM_DELETE_WINDOW", app.close)
    root.mainloop()


if __name__ == "__main__":
    main()
