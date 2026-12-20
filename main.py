"""LifeLink - Blood Bank and Donor Management System (Desktop GUI).

Run with:
    python main.py
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from config import APP_NAME, APP_SUBTITLE, APP_VERSION, COLORS, FONTS, load_db_config, save_db_config
from database import DatabaseError, DatabaseManager
from modules.audit_logs import AuditLogsView
from modules.blood_banks import BloodBanksView
from modules.blood_issues import BloodIssuesView
from modules.blood_requests import BloodRequestsView
from modules.dashboard import DashboardView
from modules.donation_camps import DonationCampsView
from modules.donations import DonationsView
from modules.donors import DonorsView
from modules.hospitals import HospitalsView
from modules.inventory import InventoryView
from modules.reports import ReportsView
from ui_components import (
    ask_confirm,
    configure_ttk_styles,
    draw_lifelink_logo,
    make_button,
    make_entry,
    show_error,
)

NAV_ITEMS = [
    ("dashboard", "Dashboard", "▪"),
    ("donors", "Donor Management", "▪"),
    ("banks", "Blood Bank Management", "▪"),
    ("camps", "Donation Camp Management", "▪"),
    ("donations", "Donation Management", "▪"),
    ("inventory", "Blood Inventory", "▪"),
    ("hospitals", "Hospital Management", "▪"),
    ("requests", "Blood Requests", "▪"),
    ("issues", "Blood Issue Management", "▪"),
    ("reports", "Reports & Analytics", "▪"),
    ("audit", "Audit Logs", "▪"),
    ("logout", "Logout", "↪"),
]


class LoginFrame(tk.Frame):
    """Split-panel healthcare login and MySQL connection screen."""

    def __init__(self, parent: tk.Tk, on_login_success):
        super().__init__(parent, bg=COLORS["bg"])
        self.on_login_success = on_login_success
        cfg = load_db_config()

        wrapper = tk.Frame(self, bg=COLORS["surface"], highlightthickness=1, highlightbackground=COLORS["border"])
        wrapper.place(relx=0.5, rely=0.5, anchor="center", width=880, height=595)
        wrapper.columnconfigure(0, weight=5)
        wrapper.columnconfigure(1, weight=6)
        wrapper.rowconfigure(0, weight=1)

        # Left Navy Branding Panel
        left = tk.Frame(wrapper, bg=COLORS["navy"], padx=38, pady=40)
        left.grid(row=0, column=0, sticky="nsew")

        logo_row = tk.Frame(left, bg=COLORS["navy"])
        logo_row.pack(anchor="w", pady=(20, 18))
        logo_canvas = tk.Canvas(logo_row)
        draw_lifelink_logo(logo_canvas, size=50, bg=COLORS["navy"])
        logo_canvas.pack(side="left")

        brand_txt = tk.Frame(logo_row, bg=COLORS["navy"], padx=12)
        brand_txt.pack(side="left")
        tk.Label(brand_txt, text=APP_NAME, bg=COLORS["navy"], fg="#FFFFFF", font=("Segoe UI", 22, "bold")).pack(
            anchor="w"
        )
        tk.Label(brand_txt, text="DBMS Mini Project • 1BCS303", bg=COLORS["navy"], fg="#94A3B8", font=("Segoe UI", 8)).pack(
            anchor="w"
        )

        tk.Label(
            left,
            text="Centralized Blood Bank\n& Donor Management",
            bg=COLORS["navy"],
            fg="#FFFFFF",
            font=("Segoe UI", 16, "bold"),
            justify="left",
        ).pack(anchor="w", pady=(10, 12))

        tk.Label(
            left,
            text="Connects donors, blood banks, camps, inventory,\nhospitals, and blood issue workflows over MySQL 8.0\nwith triggers, views, and transactional procedures.",
            bg=COLORS["navy"],
            fg="#CBD5E1",
            font=("Segoe UI", 9),
            justify="left",
        ).pack(anchor="w", pady=(0, 26))

        for feat in [
            "• 10 normalized InnoDB tables (3NF)",
            "• 6 triggers & 2 user-defined functions",
            "• sp_issue_blood() with SAVEPOINT rollback",
            "• Role-based DCL: ll_admin / ll_labtech / ll_hospital",
        ]:
            tk.Label(left, text=feat, bg=COLORS["navy"], fg="#E2E8F0", font=("Segoe UI", 9)).pack(
                anchor="w", pady=3
            )

        tk.Label(
            left,
            text=f"LifeLink v{APP_VERSION}  •  Python Tkinter + MySQL",
            bg=COLORS["navy"],
            fg="#64748B",
            font=("Segoe UI", 8),
        ).pack(side="bottom", anchor="w")

        # Right Sign-in Form Panel
        right = tk.Frame(wrapper, bg=COLORS["surface"], padx=42, pady=36)
        right.grid(row=0, column=1, sticky="nsew")

        tk.Label(right, text="Connect to MySQL", bg=COLORS["surface"], fg=COLORS["text"], font=("Segoe UI", 18, "bold")).pack(
            anchor="w"
        )
        tk.Label(
            right,
            text="Enter your MySQL credentials to open the LifeLink dashboard.",
            bg=COLORS["surface"],
            fg=COLORS["text_muted"],
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(2, 18))

        form = tk.Frame(right, bg=COLORS["surface"])
        form.pack(fill="x")
        form.columnconfigure(0, weight=3)
        form.columnconfigure(1, weight=1)

        # Host & Port
        tk.Label(form, text="HOST", bg=COLORS["surface"], fg=COLORS["text_muted"], font=("Segoe UI", 8, "bold")).grid(
            row=0, column=0, sticky="w"
        )
        tk.Label(form, text="PORT", bg=COLORS["surface"], fg=COLORS["text_muted"], font=("Segoe UI", 8, "bold")).grid(
            row=0, column=1, sticky="w", padx=(10, 0)
        )
        self.host_var = tk.StringVar(value=str(cfg["host"]))
        self.port_var = tk.StringVar(value=str(cfg["port"]))
        make_entry(form, textvariable=self.host_var).grid(row=1, column=0, sticky="ew", ipady=5, pady=(3, 12))
        make_entry(form, width=8, textvariable=self.port_var).grid(
            row=1, column=1, sticky="ew", padx=(10, 0), ipady=5, pady=(3, 12)
        )

        # Database
        tk.Label(form, text="DATABASE", bg=COLORS["surface"], fg=COLORS["text_muted"], font=("Segoe UI", 8, "bold")).grid(
            row=2, column=0, columnspan=2, sticky="w"
        )
        self.db_var = tk.StringVar(value=str(cfg["database"]))
        make_entry(form, textvariable=self.db_var).grid(row=3, column=0, columnspan=2, sticky="ew", ipady=5, pady=(3, 12))

        # MySQL User / Role
        tk.Label(
            form, text="MYSQL USER / ROLE", bg=COLORS["surface"], fg=COLORS["text_muted"], font=("Segoe UI", 8, "bold")
        ).grid(row=4, column=0, columnspan=2, sticky="w")
        self.user_var = tk.StringVar(value=str(cfg["user"]))
        self.user_combo = ttk.Combobox(
            form,
            textvariable=self.user_var,
            values=["root", "ll_admin", "ll_labtech", "ll_hospital"],
            style="LifeLink.TCombobox",
        )
        self.user_combo.grid(row=5, column=0, columnspan=2, sticky="ew", pady=(3, 12))

        # Password
        tk.Label(form, text="PASSWORD", bg=COLORS["surface"], fg=COLORS["text_muted"], font=("Segoe UI", 8, "bold")).grid(
            row=6, column=0, columnspan=2, sticky="w"
        )
        self.pw_var = tk.StringVar(value=str(cfg.get("password", "")))
        pw_entry = make_entry(form, textvariable=self.pw_var, show="•")
        pw_entry.grid(row=7, column=0, columnspan=2, sticky="ew", ipady=5, pady=(3, 8))
        pw_entry.bind("<Return>", lambda _e: self._connect_and_enter())

        self.save_var = tk.BooleanVar(value=True)
        tk.Checkbutton(
            right,
            text="Remember host, port, database & user (password not saved)",
            variable=self.save_var,
            bg=COLORS["surface"],
            fg=COLORS["text_secondary"],
            activebackground=COLORS["surface"],
            font=("Segoe UI", 8),
        ).pack(anchor="w", pady=(0, 12))

        self.feedback_var = tk.StringVar(value="")
        self.feedback_lbl = tk.Label(
            right,
            textvariable=self.feedback_var,
            bg=COLORS["surface"],
            fg=COLORS["danger_text"],
            font=("Segoe UI", 9),
            wraplength=360,
            justify="left",
        )
        self.feedback_lbl.pack(anchor="w", pady=(0, 10))

        btn_row = tk.Frame(right, bg=COLORS["surface"])
        btn_row.pack(fill="x", pady=(4, 0))
        make_button(
            btn_row, "Connect & Open Dashboard", self._connect_and_enter, variant="primary", padx=18, pady=10, font=FONTS["body_bold"]
        ).pack(fill="x")

        tk.Label(
            right,
            text="Setup: Run sql/lifelink_database.sql in MySQL Workbench before signing in.",
            bg=COLORS["surface"],
            fg=COLORS["text_muted"],
            font=("Segoe UI", 8),
        ).pack(anchor="w", pady=(14, 0))

    def _build_config(self) -> dict | None:
        try:
            port = int(self.port_var.get().strip())
        except ValueError:
            self.feedback_lbl.configure(fg=COLORS["danger_text"])
            self.feedback_var.set("Port must be a valid number (default 3306).")
            return None
        return {
            "host": self.host_var.get().strip() or "localhost",
            "port": port,
            "database": self.db_var.get().strip() or "lifelink_db",
            "user": self.user_var.get().strip() or "root",
            "password": self.pw_var.get(),
        }

    def _connect_and_enter(self) -> None:
        cfg = self._build_config()
        if cfg is None:
            return
        self.feedback_lbl.configure(fg=COLORS["info_text"])
        self.feedback_var.set("Connecting to MySQL...")
        self.update_idletasks()

        db = DatabaseManager(cfg)
        try:
            db.connect()
            if self.save_var.get():
                save_db_config(cfg, include_password=False)
            self.on_login_success(db)
        except DatabaseError as err:
            self.feedback_lbl.configure(fg=COLORS["danger_text"])
            self.feedback_var.set(str(err))


class MainWorkspace(tk.Frame):
    """Main authenticated desktop shell with persistent navy sidebar and 12 navigation items."""

    def __init__(self, parent: tk.Tk, db: DatabaseManager, on_logout):
        super().__init__(parent, bg=COLORS["bg"])
        self.db = db
        self.on_logout = on_logout
        self._nav_buttons: dict[str, tk.Button] = {}
        self._views: dict[str, tk.Frame] = {}
        self._active_key: str | None = None

        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        # ---- Persistent Dark Navy Sidebar ----
        sidebar = tk.Frame(self, bg=COLORS["sidebar_bg"], width=248)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        # Brand block
        brand = tk.Frame(sidebar, bg=COLORS["sidebar_bg"], padx=18, pady=18)
        brand.pack(fill="x")
        logo = tk.Canvas(brand)
        draw_lifelink_logo(logo, size=36, bg=COLORS["sidebar_bg"])
        logo.pack(side="left")

        brand_txt = tk.Frame(brand, bg=COLORS["sidebar_bg"], padx=10)
        brand_txt.pack(side="left")
        tk.Label(brand_txt, text=APP_NAME, bg=COLORS["sidebar_bg"], fg="#FFFFFF", font=FONTS["brand"]).pack(anchor="w")
        tk.Label(brand_txt, text="Blood Bank System", bg=COLORS["sidebar_bg"], fg="#94A3B8", font=FONTS["brand_sub"]).pack(
            anchor="w"
        )

        tk.Frame(sidebar, bg="#1E335A", height=1).pack(fill="x", padx=14, pady=(0, 10))

        # Navigation items
        nav_wrap = tk.Frame(sidebar, bg=COLORS["sidebar_bg"])
        nav_wrap.pack(fill="both", expand=True, padx=10)

        for key, label, icon in NAV_ITEMS:
            if key == "logout":
                tk.Frame(nav_wrap, bg="#1E335A", height=1).pack(fill="x", padx=6, pady=10)
            btn = tk.Button(
                nav_wrap,
                text=f"  {icon}   {label}",
                anchor="w",
                bg=COLORS["sidebar_bg"],
                fg=COLORS["sidebar_text"],
                activebackground=COLORS["sidebar_hover"],
                activeforeground="#FFFFFF",
                relief="flat",
                bd=0,
                cursor="hand2",
                padx=12,
                pady=9,
                font=FONTS["nav"],
                command=lambda k=key: self.navigate(k),
            )
            btn.pack(fill="x", pady=1)

            def _enter(_e, b=btn, k=key):
                if self._active_key != k:
                    b.configure(bg=COLORS["sidebar_hover"], fg="#FFFFFF")

            def _leave(_e, b=btn, k=key):
                if self._active_key != k:
                    b.configure(bg=COLORS["sidebar_bg"], fg=COLORS["sidebar_text"])

            btn.bind("<Enter>", _enter)
            btn.bind("<Leave>", _leave)
            self._nav_buttons[key] = btn

        # Footer user/DB badge in sidebar
        user_box = tk.Frame(sidebar, bg="#16294D", padx=14, pady=12)
        user_box.pack(fill="x", side="bottom", padx=10, pady=10)
        tk.Label(
            user_box, text=db.get_role_label(), bg="#16294D", fg="#FFFFFF", font=FONTS["small_bold"]
        ).pack(anchor="w")
        tk.Label(
            user_box,
            text=f"{db.current_user}@{db.config.get('host', 'localhost')}",
            bg="#16294D",
            fg="#94A3B8",
            font=("Segoe UI", 8),
        ).pack(anchor="w", pady=(1, 0))
        tk.Label(
            user_box,
            text=f"● Connected: {db.current_db}",
            bg="#16294D",
            fg="#34D399",
            font=("Segoe UI", 8, "bold"),
        ).pack(anchor="w", pady=(3, 0))

        # ---- Right Main Area (Top Status Bar + Dynamic View Container) ----
        right = tk.Frame(self, bg=COLORS["bg"])
        right.grid(row=0, column=1, sticky="nsew")
        right.rowconfigure(1, weight=1)
        right.columnconfigure(0, weight=1)

        topbar = tk.Frame(right, bg=COLORS["surface"], height=48, highlightthickness=1, highlightbackground=COLORS["border"])
        topbar.grid(row=0, column=0, sticky="ew")
        topbar.grid_propagate(False)

        self.crumb_var = tk.StringVar(value=f"{APP_NAME}  /  Dashboard")
        tk.Label(
            topbar, textvariable=self.crumb_var, bg=COLORS["surface"], fg=COLORS["text_secondary"], font=FONTS["small_bold"]
        ).pack(side="left", padx=22)

        tk.Label(
            topbar,
            text=f"MySQL: {db.current_db}  •  Role: {db.get_role_label()}",
            bg=COLORS["neutral_soft"],
            fg=COLORS["text_secondary"],
            font=("Segoe UI", 8, "bold"),
            padx=10,
            pady=4,
        ).pack(side="right", padx=20)

        self.content = tk.Frame(right, bg=COLORS["bg"])
        self.content.grid(row=1, column=0, sticky="nsew")

        # Initialize all module views lazily on first build or upfront for instant switching
        self._views = {
            "dashboard": DashboardView(self.content, db, navigate_fn=self.navigate),
            "donors": DonorsView(self.content, db, on_data_changed=self._mark_stale),
            "banks": BloodBanksView(self.content, db, on_data_changed=self._mark_stale),
            "camps": DonationCampsView(self.content, db, on_data_changed=self._mark_stale),
            "donations": DonationsView(self.content, db, on_data_changed=self._mark_stale),
            "inventory": InventoryView(self.content, db, on_data_changed=self._mark_stale),
            "hospitals": HospitalsView(self.content, db, on_data_changed=self._mark_stale),
            "requests": BloodRequestsView(self.content, db, on_data_changed=self._mark_stale),
            "issues": BloodIssuesView(self.content, db, on_data_changed=self._mark_stale),
            "reports": ReportsView(self.content, db),
            "audit": AuditLogsView(self.content, db),
        }

        self.navigate("dashboard")

    def _mark_stale(self) -> None:
        # Views always refresh from MySQL on navigation; hook kept for extensibility.
        pass

    def navigate(self, key: str) -> None:
        if key == "logout":
            if ask_confirm("Logout", "Disconnect from MySQL and return to the login screen?", self):
                self.db.close()
                self.on_logout()
            return

        if key not in self._views:
            return

        for k, btn in self._nav_buttons.items():
            if k == key:
                btn.configure(bg=COLORS["sidebar_active"], fg=COLORS["sidebar_text_active"], font=FONTS["nav_bold"])
            else:
                btn.configure(bg=COLORS["sidebar_bg"], fg=COLORS["sidebar_text"], font=FONTS["nav"])

        if self._active_key and self._active_key in self._views:
            self._views[self._active_key].pack_forget()

        self._active_key = key
        label = dict((k, lbl) for k, lbl, _ in NAV_ITEMS).get(key, key.title())
        self.crumb_var.set(f"{APP_NAME}  /  {label}")

        view = self._views[key]
        view.pack(fill="both", expand=True)
        try:
            view.refresh()
        except Exception as err:
            show_error("Module Error", f"Could not load {label}: {err}", self)


class LifeLinkApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME} — {APP_SUBTITLE}")
        self.geometry("1280x780")
        self.minsize(1120, 680)
        self.configure(bg=COLORS["bg"])
        configure_ttk_styles(self)
        self._current_screen: tk.Frame | None = None
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.db: DatabaseManager | None = None
        self._show_login()

    def _swap_screen(self, frame: tk.Frame) -> None:
        if self._current_screen is not None:
            self._current_screen.destroy()
        self._current_screen = frame
        self._current_screen.pack(fill="both", expand=True)

    def _show_login(self) -> None:
        self.db = None
        self._swap_screen(LoginFrame(self, on_login_success=self._show_workspace))

    def _show_workspace(self, db: DatabaseManager) -> None:
        self.db = db
        self._swap_screen(MainWorkspace(self, db=db, on_logout=self._show_login))

    def _on_close(self) -> None:
        if self.db is not None:
            self.db.close()
        self.destroy()


def main() -> None:
    app = LifeLinkApp()
    app.mainloop()


if __name__ == "__main__":
    main()
