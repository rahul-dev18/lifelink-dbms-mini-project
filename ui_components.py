"""Reusable modern Tkinter widgets and styling helpers for LifeLink."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Any, Callable, Optional, Sequence

from config import COLORS, FONTS


def configure_ttk_styles(root: tk.Tk) -> None:
    """Apply clean, modern healthcare theme styles to ttk widgets."""
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    style.configure(
        "LifeLink.Treeview",
        background=COLORS["surface"],
        foreground=COLORS["text"],
        fieldbackground=COLORS["surface"],
        rowheight=32,
        borderwidth=0,
        relief="flat",
        font=FONTS["body"],
    )
    style.map(
        "LifeLink.Treeview",
        background=[("selected", COLORS["row_select"])],
        foreground=[("selected", COLORS["text"])],
    )
    style.configure(
        "LifeLink.Treeview.Heading",
        background=COLORS["surface_alt"],
        foreground=COLORS["text_secondary"],
        borderwidth=0,
        relief="flat",
        font=FONTS["small_bold"],
        padding=(10, 9),
    )
    style.map(
        "LifeLink.Treeview.Heading",
        background=[("active", COLORS["border"])],
    )

    style.configure(
        "LifeLink.TCombobox",
        fieldbackground=COLORS["surface"],
        background=COLORS["surface"],
        foreground=COLORS["text"],
        bordercolor=COLORS["border_strong"],
        arrowcolor=COLORS["text_secondary"],
        padding=6,
    )
    style.configure(
        "LifeLink.TNotebook",
        background=COLORS["bg"],
        borderwidth=0,
        tabmargins=(0, 0, 0, 0),
    )
    style.configure(
        "LifeLink.TNotebook.Tab",
        background=COLORS["surface_alt"],
        foreground=COLORS["text_secondary"],
        padding=(14, 8),
        font=FONTS["small_bold"],
        borderwidth=0,
    )
    style.map(
        "LifeLink.TNotebook.Tab",
        background=[("selected", COLORS["surface"])],
        foreground=[("selected", COLORS["primary"])],
    )
    style.configure(
        "LifeLink.Vertical.TScrollbar",
        background=COLORS["border_strong"],
        troughcolor=COLORS["surface_alt"],
        borderwidth=0,
        arrowsize=12,
    )
    style.configure(
        "LifeLink.Horizontal.TScrollbar",
        background=COLORS["border_strong"],
        troughcolor=COLORS["surface_alt"],
        borderwidth=0,
        arrowsize=12,
    )


def make_button(
    parent: tk.Widget,
    text: str,
    command: Callable[[], Any],
    variant: str = "primary",
    padx: int = 14,
    pady: int = 7,
    font: Optional[tuple] = None,
    width: Optional[int] = None,
) -> tk.Button:
    """Create a flat modern button with hover states."""
    palette = {
        "primary": (COLORS["primary"], "#FFFFFF", COLORS["primary_hover"], COLORS["primary"]),
        "navy": (COLORS["navy"], "#FFFFFF", COLORS["navy_hover"], COLORS["navy"]),
        "success": (COLORS["success"], "#FFFFFF", "#047857", COLORS["success"]),
        "danger": (COLORS["danger_soft"], COLORS["danger_text"], "#FECACA", "#FCA5A5"),
        "secondary": (COLORS["surface"], COLORS["text"], COLORS["neutral_soft"], COLORS["border_strong"]),
        "ghost": (COLORS["surface_alt"], COLORS["text_secondary"], COLORS["border"], COLORS["border"]),
    }
    bg, fg, hover_bg, border = palette.get(variant, palette["primary"])
    btn = tk.Button(
        parent,
        text=text,
        command=command,
        bg=bg,
        fg=fg,
        activebackground=hover_bg,
        activeforeground=fg,
        relief="flat",
        bd=0,
        highlightthickness=1,
        highlightbackground=border,
        highlightcolor=border,
        cursor="hand2",
        padx=padx,
        pady=pady,
        font=font or FONTS["small_bold"],
    )
    if width:
        btn.configure(width=width)

    def _enter(_e):
        if str(btn["state"]) != "disabled":
            btn.configure(bg=hover_bg)

    def _leave(_e):
        if str(btn["state"]) != "disabled":
            btn.configure(bg=bg)

    btn.bind("<Enter>", _enter)
    btn.bind("<Leave>", _leave)
    return btn


def make_entry(parent: tk.Widget, width: int = 28, textvariable: Optional[tk.Variable] = None, show: str = "") -> tk.Entry:
    """Styled single-line input field."""
    entry = tk.Entry(
        parent,
        textvariable=textvariable,
        width=width,
        show=show,
        bg=COLORS["surface"],
        fg=COLORS["text"],
        insertbackground=COLORS["text"],
        relief="flat",
        bd=0,
        highlightthickness=1,
        highlightbackground=COLORS["border_strong"],
        highlightcolor=COLORS["info"],
        font=FONTS["body"],
    )
    entry.configure(highlightthickness=1)
    return entry


def make_card(parent: tk.Widget, padx: int = 16, pady: int = 14) -> tk.Frame:
    """White surface card with subtle border."""
    card = tk.Frame(
        parent,
        bg=COLORS["surface"],
        highlightthickness=1,
        highlightbackground=COLORS["border"],
        highlightcolor=COLORS["border"],
        padx=padx,
        pady=pady,
    )
    return card


def make_page_header(
    parent: tk.Widget,
    title: str,
    subtitle: str,
    actions: Optional[Sequence[tuple[str, Callable[[], Any], str]]] = None,
) -> tk.Frame:
    """Standard module page header with title, subtitle, and right-aligned action buttons."""
    header = tk.Frame(parent, bg=COLORS["bg"])
    header.pack(fill="x", padx=24, pady=(20, 12))

    left = tk.Frame(header, bg=COLORS["bg"])
    left.pack(side="left", fill="x", expand=True)

    tk.Label(left, text=title, bg=COLORS["bg"], fg=COLORS["text"], font=FONTS["page_title"]).pack(anchor="w")
    tk.Label(left, text=subtitle, bg=COLORS["bg"], fg=COLORS["text_muted"], font=FONTS["page_sub"]).pack(
        anchor="w", pady=(2, 0)
    )

    if actions:
        right = tk.Frame(header, bg=COLORS["bg"])
        right.pack(side="right", anchor="e")
        for label, cb, variant in actions:
            make_button(right, label, cb, variant=variant).pack(side="left", padx=(8, 0))
    return header


class MetricCard(tk.Frame):
    """Dashboard KPI summary card with colored top/left accent bar."""

    def __init__(self, parent: tk.Widget, label: str, value: str = "0", accent: str = COLORS["primary"], note: str = ""):
        super().__init__(
            parent,
            bg=COLORS["surface"],
            highlightthickness=1,
            highlightbackground=COLORS["border"],
        )
        bar = tk.Frame(self, bg=accent, height=3)
        bar.pack(fill="x", side="top")

        body = tk.Frame(self, bg=COLORS["surface"], padx=16, pady=12)
        body.pack(fill="both", expand=True)

        tk.Label(
            body, text=label.upper(), bg=COLORS["surface"], fg=COLORS["text_muted"], font=("Segoe UI", 8, "bold")
        ).pack(anchor="w")
        self.value_var = tk.StringVar(value=value)
        self.value_lbl = tk.Label(
            body, textvariable=self.value_var, bg=COLORS["surface"], fg=COLORS["text"], font=FONTS["card_value"]
        )
        self.value_lbl.pack(anchor="w", pady=(4, 0))

        self.note_var = tk.StringVar(value=note)
        self.note_lbl = tk.Label(
            body, textvariable=self.note_var, bg=COLORS["surface"], fg=COLORS["text_secondary"], font=("Segoe UI", 8)
        )
        self.note_lbl.pack(anchor="w", pady=(2, 0))

    def set(self, value: Any, note: Optional[str] = None) -> None:
        self.value_var.set(str(value))
        if note is not None:
            self.note_var.set(note)


class DataTable(tk.Frame):
    """Modern striped Treeview table with sorting, scrollbars, row selection, and status tags."""

    def __init__(
        self,
        parent: tk.Widget,
        columns: Sequence[tuple[str, str, int, str]],
        height: int = 12,
        on_double_click: Optional[Callable[[dict], Any]] = None,
        on_select: Optional[Callable[[Optional[dict]], Any]] = None,
    ):
        """columns: list of (key, heading, width, anchor)."""
        super().__init__(parent, bg=COLORS["surface"])
        self.columns_meta = list(columns)
        self.on_double_click = on_double_click
        self.on_select = on_select
        self._row_data: dict[str, dict] = {}
        self._sort_state: dict[str, bool] = {}

        col_ids = [c[0] for c in self.columns_meta]
        self.tree = ttk.Treeview(
            self,
            columns=col_ids,
            show="headings",
            style="LifeLink.Treeview",
            height=height,
            selectmode="browse",
        )

        for key, heading, width, anchor in self.columns_meta:
            self.tree.heading(key, text=heading, command=lambda k=key: self._sort_by(k))
            self.tree.column(key, width=width, minwidth=max(50, width // 2), anchor=anchor, stretch=True)

        self.tree.tag_configure("odd", background=COLORS["surface"])
        self.tree.tag_configure("even", background=COLORS["row_stripe"])
        self.tree.tag_configure("critical", background="#FEF2F2", foreground=COLORS["danger_text"])
        self.tree.tag_configure("urgent", background="#FFFBEB", foreground=COLORS["warning_text"])
        self.tree.tag_configure("expired", background="#FEF2F2", foreground=COLORS["danger_text"])
        self.tree.tag_configure("available", background="#ECFDF5", foreground=COLORS["success_text"])
        self.tree.tag_configure("fulfilled", background="#ECFDF5", foreground=COLORS["success_text"])
        self.tree.tag_configure("issued", background="#EFF6FF", foreground=COLORS["info_text"])
        self.tree.tag_configure("pending", background="#FFFBEB", foreground=COLORS["warning_text"])
        self.tree.tag_configure("rejected", background="#F1F5F9", foreground=COLORS["text_muted"])

        vsb = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview, style="LifeLink.Vertical.TScrollbar")
        hsb = ttk.Scrollbar(self, orient="horizontal", command=self.tree.xview, style="LifeLink.Horizontal.TScrollbar")
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        self.empty_label = tk.Label(
            self,
            text="No records found.",
            bg=COLORS["surface"],
            fg=COLORS["text_muted"],
            font=FONTS["body"],
            pady=20,
        )

        self.tree.bind("<Double-1>", self._handle_double_click)
        self.tree.bind("<<TreeviewSelect>>", self._handle_select)

    def load_rows(
        self,
        rows: Sequence[dict],
        row_tag_fn: Optional[Callable[[dict], Optional[str]]] = None,
        formatter_fn: Optional[Callable[[dict, str], str]] = None,
    ) -> None:
        self.tree.delete(*self.tree.get_children())
        self._row_data.clear()

        if not rows:
            self.empty_label.place(relx=0.5, rely=0.55, anchor="center")
            return
        self.empty_label.place_forget()

        for idx, row in enumerate(rows):
            values = []
            for key, _heading, _w, _a in self.columns_meta:
                if formatter_fn is not None:
                    values.append(formatter_fn(row, key))
                else:
                    val = row.get(key)
                    values.append("—" if val is None or val == "" else str(val))
            tag = row_tag_fn(row) if row_tag_fn else None
            if not tag:
                tag = "even" if idx % 2 else "odd"
            iid = f"r_{idx}"
            self.tree.insert("", "end", iid=iid, values=values, tags=(tag,))
            self._row_data[iid] = dict(row)

    def get_selected(self) -> Optional[dict]:
        sel = self.tree.selection()
        if not sel:
            return None
        return self._row_data.get(sel[0])

    def _sort_by(self, col: str) -> None:
        ascending = not self._sort_state.get(col, False)
        self._sort_state[col] = ascending
        items = list(self.tree.get_children(""))

        def sort_key(iid: str):
            val = self._row_data[iid].get(col)
            if val is None:
                return (1, "")
            try:
                return (0, float(val))
            except (TypeError, ValueError):
                return (0, str(val).lower())

        items.sort(key=sort_key, reverse=not ascending)
        for pos, iid in enumerate(items):
            self.tree.move(iid, "", pos)

    def _handle_double_click(self, _event) -> None:
        if self.on_double_click:
            row = self.get_selected()
            if row:
                self.on_double_click(row)

    def _handle_select(self, _event) -> None:
        if self.on_select:
            self.on_select(self.get_selected())


class ScrollableFrame(tk.Frame):
    """Vertically scrollable container frame for long dashboard / report pages."""

    def __init__(self, parent: tk.Widget, bg: str = COLORS["bg"]):
        super().__init__(parent, bg=bg)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.vsb = ttk.Scrollbar(
            self, orient="vertical", command=self.canvas.yview, style="LifeLink.Vertical.TScrollbar"
        )
        self.inner = tk.Frame(self.canvas, bg=bg)
        self._win_id = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")

        self.canvas.configure(yscrollcommand=self.vsb.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.vsb.pack(side="right", fill="y")

        self.inner.bind("<Configure>", self._on_inner_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.canvas.bind("<Enter>", self._bind_wheel)
        self.canvas.bind("<Leave>", self._unbind_wheel)

    def _on_inner_configure(self, _event) -> None:
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event) -> None:
        self.canvas.itemconfigure(self._win_id, width=event.width)

    def _on_mousewheel(self, event) -> None:
        if self.inner.winfo_height() > self.canvas.winfo_height():
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _bind_wheel(self, _event) -> None:
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _unbind_wheel(self, _event) -> None:
        self.canvas.unbind_all("<MouseWheel>")


class BarChartCanvas(tk.Canvas):
    """Lightweight horizontal or vertical bar chart drawn cleanly on Tk Canvas."""

    def __init__(self, parent: tk.Widget, width: int = 420, height: int = 210, bg: str = COLORS["surface"]):
        super().__init__(parent, width=width, height=height, bg=bg, highlightthickness=0, bd=0)
        self._data: list[tuple[str, float, str]] = []
        self._empty_text = "No data available"
        self.bind("<Configure>", lambda _e: self.redraw())

    def set_data(self, items: Sequence[tuple[str, float, str]], empty_text: str = "No data available") -> None:
        self._data = list(items)
        self._empty_text = empty_text
        self.redraw()

    def redraw(self) -> None:
        self.delete("all")
        w = max(self.winfo_width(), 220)
        h = max(self.winfo_height(), 160)

        if not self._data:
            self.create_text(w / 2, h / 2, text=self._empty_text, fill=COLORS["text_muted"], font=FONTS["body"])
            return

        pad_left, pad_right, pad_top, pad_bottom = 36, 18, 22, 34
        plot_w = max(w - pad_left - pad_right, 80)
        plot_h = max(h - pad_top - pad_bottom, 60)
        max_val = max((v for _, v, _ in self._data), default=1) or 1

        # Subtle horizontal gridlines
        steps = 4
        for i in range(steps + 1):
            y = pad_top + plot_h - (plot_h * i / steps)
            self.create_line(pad_left, y, w - pad_right, y, fill=COLORS["border"], width=1)
            tick = int(round(max_val * i / steps))
            self.create_text(pad_left - 6, y, text=str(tick), anchor="e", fill=COLORS["text_muted"], font=("Segoe UI", 8))

        n = len(self._data)
        slot_w = plot_w / max(n, 1)
        bar_w = min(max(slot_w * 0.56, 14), 48)

        for idx, (label, value, color) in enumerate(self._data):
            cx = pad_left + slot_w * idx + slot_w / 2
            bar_h = (value / max_val) * plot_h if max_val else 0
            x0 = cx - bar_w / 2
            x1 = cx + bar_w / 2
            y1 = pad_top + plot_h
            y0 = y1 - bar_h
            if value > 0:
                self.create_rectangle(x0, y0, x1, y1, fill=color, outline="")
                val_txt = str(int(value)) if float(value).is_integer() else f"{value:.1f}"
                self.create_text(cx, y0 - 8, text=val_txt, fill=COLORS["text"], font=("Segoe UI", 8, "bold"))
            else:
                self.create_rectangle(x0, y1 - 2, x1, y1, fill=COLORS["border_strong"], outline="")
            self.create_text(cx, y1 + 14, text=str(label), fill=COLORS["text_secondary"], font=("Segoe UI", 8, "bold"))


class ModalDialog(tk.Toplevel):
    """Centered modal dialog with header, body frame, and Save/Cancel footer."""

    def __init__(self, parent: tk.Widget, title: str, subtitle: str = "", width: int = 500):
        super().__init__(parent)
        self.title(title)
        self.configure(bg=COLORS["surface"])
        self.resizable(False, False)
        self.transient(parent.winfo_toplevel())
        self.grab_set()
        self.result = None

        header = tk.Frame(self, bg=COLORS["navy"], padx=20, pady=14)
        header.pack(fill="x")
        tk.Label(header, text=title, bg=COLORS["navy"], fg="#FFFFFF", font=("Segoe UI", 13, "bold")).pack(anchor="w")
        if subtitle:
            tk.Label(header, text=subtitle, bg=COLORS["navy"], fg="#CBD5E1", font=("Segoe UI", 9)).pack(
                anchor="w", pady=(2, 0)
            )

        self.body = tk.Frame(self, bg=COLORS["surface"], padx=22, pady=16)
        self.body.pack(fill="both", expand=True)

        self.footer = tk.Frame(self, bg=COLORS["surface_alt"], padx=22, pady=12)
        self.footer.pack(fill="x")
        tk.Frame(self, bg=COLORS["border"], height=1).pack(fill="x", before=self.footer)

        self.bind("<Escape>", lambda _e: self.destroy())
        self._target_width = width

    def add_form_field(self, row: int, label: str, widget: tk.Widget, hint: str = "") -> None:
        tk.Label(
            self.body, text=label, bg=COLORS["surface"], fg=COLORS["text"], font=FONTS["small_bold"], anchor="w"
        ).grid(row=row, column=0, sticky="w", pady=(6, 6), padx=(0, 14))
        holder = tk.Frame(self.body, bg=COLORS["surface"])
        holder.grid(row=row, column=1, sticky="ew", pady=(6, 6))
        widget.pack(in_=holder, fill="x", ipady=4)
        if hint:
            tk.Label(holder, text=hint, bg=COLORS["surface"], fg=COLORS["text_muted"], font=("Segoe UI", 8)).pack(
                anchor="w", pady=(2, 0)
            )
        self.body.columnconfigure(1, weight=1)

    def finalize_center(self) -> None:
        self.update_idletasks()
        w = max(self._target_width, self.winfo_reqwidth())
        h = self.winfo_reqheight()
        root = self.master.winfo_toplevel()
        x = root.winfo_rootx() + max((root.winfo_width() - w) // 2, 20)
        y = root.winfo_rooty() + max((root.winfo_height() - h) // 2, 20)
        self.geometry(f"{w}x{h}+{x}+{y}")


def draw_lifelink_logo(canvas: tk.Canvas, size: int = 38, bg: str = COLORS["navy"]) -> None:
    """Draw a crisp vector blood-drop + medical cross logo on a Tk Canvas."""
    canvas.configure(width=size, height=size, bg=bg, highlightthickness=0, bd=0)
    s = size
    # Rounded circle badge
    canvas.create_oval(2, 2, s - 2, s - 2, fill=COLORS["primary"], outline="")
    # Stylized blood drop silhouette
    cx = s / 2
    canvas.create_polygon(
        cx, s * 0.20,
        cx + s * 0.22, s * 0.56,
        cx, s * 0.80,
        cx - s * 0.22, s * 0.56,
        fill="#FFFFFF",
        outline="",
        smooth=True,
    )
    canvas.create_oval(cx - s * 0.19, s * 0.45, cx + s * 0.19, s * 0.80, fill="#FFFFFF", outline="")
    # Red medical cross inside drop
    cw = max(s * 0.065, 2)
    cy = s * 0.61
    arm = s * 0.11
    canvas.create_rectangle(cx - cw / 2, cy - arm, cx + cw / 2, cy + arm, fill=COLORS["primary"], outline="")
    canvas.create_rectangle(cx - arm, cy - cw / 2, cx + arm, cy + cw / 2, fill=COLORS["primary"], outline="")


def show_error(title: str, message: str, parent: Optional[tk.Widget] = None) -> None:
    messagebox.showerror(title, message, parent=parent)


def show_info(title: str, message: str, parent: Optional[tk.Widget] = None) -> None:
    messagebox.showinfo(title, message, parent=parent)


def ask_confirm(title: str, message: str, parent: Optional[tk.Widget] = None) -> bool:
    return messagebox.askyesno(title, message, parent=parent)
