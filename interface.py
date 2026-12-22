import tkinter as tk
from tkinter import ttk, messagebox, filedialog, font as tkfont
from datetime import date
from pathlib import Path
from math import ceil

from storage import JSONStorage
from report_manager import ReportManager
from officer_manager import OfficerManager
from work_order_manager import WorkOrderManager

# Optional ML integration. The application remains usable if the ML module
# or its trained model is unavailable.
try:
    from ml_module.prediction_service import PredictionService
except ImportError:
    PredictionService = None

# Optional persistent history for AI-assisted category decisions.
try:
    from ml_module.prediction_history import PredictionHistory
except ImportError:
    PredictionHistory = None


class JonoshomadhanApp:

    def __init__(self, root, issue_manager):
        self.root = root
        self.issue_manager = issue_manager
        self.prediction_service = (
            PredictionService() if PredictionService is not None else None
        )
        self.prediction_history = (
            PredictionHistory() if PredictionHistory is not None else None
        )
        self.report_manager = ReportManager(issue_manager)
        self.officer_manager = OfficerManager()
        self.work_order_manager = WorkOrderManager()

        self.root.title("JONOSHOMADHAN | Citizen Service Management")
        self.root.geometry("1480x900")
        self.root.minsize(1180, 760)
        self.root.configure(bg="#EAF0F6")

        self.asset_dir = Path(__file__).resolve().parent / "assets"
        self.logo_image = None
        self.app_icon = None

        self.load_brand_assets()

        try:
            self.root.state("zoomed")
        except tk.TclError:
            pass

        self.configure_styles()
        self.synchronize_issue_statuses()

        self.search_var = tk.StringVar()
        self.status_filter_var = tk.StringVar(value="All Statuses")
        self.stat_labels = {}
        self.ai_stat_labels = {}

        self.create_header()
        self.create_dashboard()
        self.create_request_section()
        self.refresh_table()


    def _load_scaled_image(self, image_path, max_width, max_height):
        image = tk.PhotoImage(file=str(image_path))

        scale_factor = max(
            1,
            ceil(image.width() / max_width),
            ceil(image.height() / max_height)
        )

        if scale_factor > 1:
            image = image.subsample(scale_factor, scale_factor)

        return image

    def load_brand_assets(self):
        logo_path = self.asset_dir / "jonoshomadhan_logo.png"
        icon_path = self.asset_dir / "jonoshomadhan_icon.png"

        try:
            if logo_path.exists():
                self.logo_image = self._load_scaled_image(
                    logo_path,
                    520,
                    92
                )

            if icon_path.exists():
                self.app_icon = self._load_scaled_image(
                    icon_path,
                    48,
                    48
                )
                self.root.iconphoto(True, self.app_icon)

            if not logo_path.exists():
                print(f"Brand logo not found: {logo_path}")

            if not icon_path.exists():
                print(f"Application icon not found: {icon_path}")

        except (tk.TclError, OSError) as error:
            messagebox.showwarning(
                "Brand Asset Warning",
                "Could not load one or more Jonoshomadhan brand assets.\n\n"
                f"{error}",
                parent=self.root
            )


    def _select_ui_font(self):
        """Choose an installed modern UI font, with dependable fallbacks."""
        try:
            available = set(tkfont.families(self.root))
        except Exception:
            available = set()

        for family in ("Aptos", "Segoe UI Variable", "Segoe UI", "Calibri", "Arial"):
            if family in available:
                return family
        return "TkDefaultFont"


    def configure_styles(self):
        """Apply the shared visual theme to native ttk controls."""
        style = ttk.Style(self.root)

        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        self.font_family = self._select_ui_font()
        self.ui_palette = {
            "background": "#EAF0F6",
            "surface": "#FBFDFF",
            "surface_alt": "#F1F5FA",
            "navy": "#163A52",
            "text": "#25384B",
            "muted": "#65788D",
            "line": "#D7E1EC",
            "teal": "#0B8F83",
            "selection": "#D5E8F0",
        }

        style.configure(
            ".",
            font=(self.font_family, 10),
            background=self.ui_palette["background"],
            foreground=self.ui_palette["text"]
        )
        style.configure(
            "Treeview",
            background=self.ui_palette["surface"],
            foreground=self.ui_palette["text"],
            fieldbackground=self.ui_palette["surface"],
            rowheight=42,
            font=(self.font_family, 10),
            borderwidth=0,
            relief="flat"
        )
        style.configure(
            "Treeview.Heading",
            background="#E6EDF5",
            foreground=self.ui_palette["navy"],
            font=(self.font_family, 9, "bold"),
            relief="flat",
            padding=(13, 12)
        )
        style.map(
            "Treeview",
            background=[("selected", self.ui_palette["selection"])],
            foreground=[("selected", self.ui_palette["navy"])]
        )
        style.map(
            "Treeview.Heading",
            background=[("active", "#E4ECF4")],
            foreground=[("active", self.ui_palette["navy"])]
        )

        style.configure(
            "TEntry",
            fieldbackground=self.ui_palette["surface"],
            foreground=self.ui_palette["text"],
            insertcolor=self.ui_palette["navy"],
            padding=(10, 8),
            borderwidth=1,
            relief="flat"
        )
        style.map(
            "TEntry",
            fieldbackground=[("disabled", "#F0F3F7"), ("!disabled", "#FBFDFF")],
            bordercolor=[("focus", self.ui_palette["teal"]), ("!focus", self.ui_palette["line"])]
        )

        style.configure(
            "TCombobox",
            fieldbackground=self.ui_palette["surface"],
            background=self.ui_palette["surface"],
            foreground=self.ui_palette["text"],
            arrowcolor=self.ui_palette["navy"],
            padding=(10, 8),
            font=(self.font_family, 10),
            borderwidth=1,
            relief="flat"
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", "#FBFDFF"), ("disabled", "#F0F3F7")],
            selectbackground=[("readonly", "#FBFDFF")],
            selectforeground=[("readonly", self.ui_palette["text"])],
            bordercolor=[("focus", self.ui_palette["teal"]), ("!focus", self.ui_palette["line"])]
        )

        style.configure(
            "TButton",
            font=(self.font_family, 10, "bold"),
            padding=(13, 9),
            background="#E5ECF4",
            foreground=self.ui_palette["navy"],
            borderwidth=0,
            focusthickness=0
        )
        style.map(
            "TButton",
            background=[("pressed", "#DCE6EF"), ("active", "#DCE7F0")],
            foreground=[("disabled", "#94A3B8"), ("!disabled", self.ui_palette["navy"])]
        )

        style.configure(
            "TScrollbar",
            background="#C7D4E1",
            troughcolor=self.ui_palette["background"],
            bordercolor=self.ui_palette["background"],
            arrowcolor="#536B80",
            gripcount=0
        )

        # Semantic button styles used by the existing screens.
        style.configure(
            "Primary.TButton",
            font=(self.font_family, 10, "bold"),
            padding=(16, 10),
            background="#176B87",
            foreground="#FFFFFF",
            borderwidth=0
        )
        style.map(
            "Primary.TButton",
            background=[("pressed", "#104F68"), ("active", "#1D7D9D")],
            foreground=[("disabled", "#B8C5D1"), ("!disabled", "#FFFFFF")]
        )
        style.configure(
            "Success.TButton",
            font=(self.font_family, 10, "bold"),
            padding=(16, 10),
            background="#16866F",
            foreground="#FFFFFF",
            borderwidth=0
        )
        style.map(
            "Success.TButton",
            background=[("pressed", "#0F6554"), ("active", "#1A987E")],
            foreground=[("disabled", "#B8C5D1"), ("!disabled", "#FFFFFF")]
        )
        style.configure(
            "Danger.TButton",
            font=(self.font_family, 10, "bold"),
            padding=(16, 10),
            background="#B94A55",
            foreground="#FFFFFF",
            borderwidth=0
        )
        style.map(
            "Danger.TButton",
            background=[("pressed", "#8F3540"), ("active", "#CC5964")],
            foreground=[("disabled", "#B8C5D1"), ("!disabled", "#FFFFFF")]
        )


    def synchronize_issue_statuses(self):
        status_map = {
            "Assigned": "Assigned",
            "Accepted": "In Progress",
            "In Progress": "In Progress",
            "Completed": "In Progress"
        }

        for order in self.work_order_manager.get_all_work_orders():
            verification = order.get(
                "verification_status",
                "Not Submitted"
            )

            # Final verification decisions must not be
            # automatically reapplied during synchronization.
            # They are handled explicitly when verification is saved.
            if verification in ("Verified", "Rejected"):
                continue

            target_status = status_map.get(
                order.get("status")
            )

            if not target_status:
                continue

            issue = self.issue_manager.search_issue(
                order.get("issue_id", "")
            )

            if issue and issue.status != target_status:
                if not self.issue_manager.update_status(
                    issue.issue_id,
                    target_status
                ):
                    messagebox.showwarning(
                        "Synchronization Warning",
                        f"Could not synchronize complaint {issue.issue_id}. "
                        "Please check data/issues.json file permissions.",
                        parent=self.root
                    )


    # ---------------------------------------------------------
    # HEADER
    # ---------------------------------------------------------

    def create_header(self):
        header = tk.Frame(
            self.root,
            bg="#FBFDFF",
            height=112
        )

        header.pack(fill="x")
        header.pack_propagate(False)

        # Explicit width prevents the logo container from collapsing
        # and clipping the image when geometry propagation is disabled.
        brand_area = tk.Frame(
            header,
            bg="#FBFDFF",
            width=560,
            height=100
        )

        brand_area.pack(side="left", padx=26, pady=6)
        brand_area.pack_propagate(False)

        if self.logo_image:
            tk.Label(
                brand_area,
                image=self.logo_image,
                bg="#FBFDFF",
                bd=0
            ).pack(
                side="left",
                anchor="center",
                padx=4,
                pady=3
            )

        else:
            tk.Label(
                brand_area,
                text="JONOSHOMADHAN",
                font=(self.font_family, 22, "bold"),
                fg="#102F46",
                bg="#FBFDFF"
            ).pack(
                side="left",
                expand=True,
                anchor="w"
            )

        right_area = tk.Frame(
            header,
            bg="#FBFDFF"
        )

        right_area.pack(
            side="right",
            padx=32,
            pady=28
        )

        tk.Label(
            right_area,
            text="ADMINISTRATION CONSOLE",
            font=(self.font_family, 9, "bold"),
            fg="#163A52",
            bg="#FBFDFF"
        ).pack(anchor="e")

        tk.Label(
            right_area,
            text=date.today().strftime("%A, %d %B %Y"),
            font=(self.font_family, 10),
            fg="#65788D",
            bg="#FBFDFF"
        ).pack(anchor="e", pady=(5, 0))

        tk.Frame(
            self.root,
            bg="#0B9F91",
            height=4
        ).pack(fill="x")


    def create_vector_icon(
        self,
        parent,
        icon_name,
        color,
        background="#FBFDFF",
        size=28
    ):
        canvas = tk.Canvas(
            parent,
            width=size,
            height=size,
            bg=background,
            highlightthickness=0,
            bd=0
        )

        center = size / 2
        stroke = max(1.7, size / 15)

        left = size * 0.25
        right = size * 0.75
        top = size * 0.18
        bottom = size * 0.82

        if icon_name == "document":
            canvas.create_rectangle(
                left + 2,
                top,
                right - 2,
                bottom,
                outline=color,
                width=stroke
            )

            canvas.create_line(
                left + 6,
                size * 0.40,
                right - 6,
                size * 0.40,
                fill=color,
                width=stroke
            )

            canvas.create_line(
                left + 6,
                size * 0.54,
                right - 6,
                size * 0.54,
                fill=color,
                width=stroke
            )

            canvas.create_line(
                left + 6,
                size * 0.68,
                size * 0.56,
                size * 0.68,
                fill=color,
                width=stroke
            )

        elif icon_name == "check":
            canvas.create_oval(
                left,
                top,
                right,
                bottom,
                outline=color,
                width=stroke
            )

            canvas.create_line(
                size * 0.34,
                size * 0.51,
                size * 0.46,
                size * 0.63,
                size * 0.68,
                size * 0.38,
                fill=color,
                width=stroke + 0.5,
                capstyle=tk.ROUND,
                joinstyle=tk.ROUND
            )

        elif icon_name == "clock":
            canvas.create_oval(
                left,
                top,
                right,
                bottom,
                outline=color,
                width=stroke
            )

            canvas.create_line(
                center,
                size * 0.31,
                center,
                center,
                fill=color,
                width=stroke + 0.2,
                capstyle=tk.ROUND
            )

            canvas.create_line(
                center,
                center,
                size * 0.64,
                size * 0.60,
                fill=color,
                width=stroke + 0.2,
                capstyle=tk.ROUND
            )

        elif icon_name == "percent":
            canvas.create_line(
                size * 0.34,
                size * 0.68,
                size * 0.66,
                size * 0.32,
                fill=color,
                width=stroke + 0.2,
                capstyle=tk.ROUND
            )

            canvas.create_oval(
                size * 0.23,
                size * 0.22,
                size * 0.43,
                size * 0.42,
                outline=color,
                width=stroke
            )

            canvas.create_oval(
                size * 0.57,
                size * 0.58,
                size * 0.77,
                size * 0.78,
                outline=color,
                width=stroke
            )

        elif icon_name == "search":
            canvas.create_oval(
                size * 0.22,
                size * 0.20,
                size * 0.59,
                size * 0.57,
                outline=color,
                width=stroke
            )

            canvas.create_line(
                size * 0.53,
                size * 0.53,
                size * 0.78,
                size * 0.78,
                fill=color,
                width=stroke + 0.2,
                capstyle=tk.ROUND
            )

        elif icon_name == "refresh":
            canvas.create_arc(
                size * 0.20,
                size * 0.20,
                size * 0.80,
                size * 0.80,
                start=35,
                extent=285,
                style=tk.ARC,
                outline=color,
                width=stroke
            )

            canvas.create_line(
                size * 0.69,
                size * 0.20,
                size * 0.79,
                size * 0.22,
                size * 0.77,
                size * 0.33,
                fill=color,
                width=stroke,
                capstyle=tk.ROUND,
                joinstyle=tk.ROUND
            )

        return canvas

    # ---------------------------------------------------------
    # DASHBOARD
    # ---------------------------------------------------------

    def create_dashboard(self):
        self.dashboard = tk.Frame(
            self.root,
            bg="#EAF0F6"
        )

        self.dashboard.pack(
            fill="x",
            padx=30,
            pady=(14, 12)
        )

        intro = tk.Frame(
            self.dashboard,
            bg="#EAF0F6"
        )

        intro.pack(
            fill="x",
            pady=(0, 9)
        )

        tk.Label(
            intro,
            text="Overview",
            font=(self.font_family, 17, "bold"),
            fg="#163A52",
            bg="#EAF0F6"
        ).pack(side="left")

        tk.Label(
            intro,
            text="Live summary of citizen service requests",
            font=(self.font_family, 9),
            fg="#65788D",
            bg="#EAF0F6"
        ).pack(
            side="left",
            padx=12,
            pady=(5, 0)
        )

        cards = [
            ("TOTAL REQUESTS", "total", "#2867A5", "document"),
            ("RESOLVED", "resolved", "#16866F", "check"),
            ("PENDING", "pending", "#D18A24", "clock"),
            ("RESOLUTION RATE", "resolution_percentage", "#7656C8", "percent")
        ]

        for title, key, accent, icon_name in cards:
            card = tk.Frame(
                self.dashboard,
                bg="#FBFDFF",
                highlightbackground="#D7E1EC",
                highlightthickness=1,
                bd=0
            )

            card.pack(
                side="left",
                fill="both",
                expand=True,
                padx=(0, 13)
            )

            tk.Frame(
                card,
                bg=accent,
                width=5
            ).pack(side="left", fill="y")

            content = tk.Frame(
                card,
                bg="#FBFDFF"
            )

            content.pack(
                side="left",
                fill="both",
                expand=True,
                padx=17,
                pady=10
            )

            top = tk.Frame(
                content,
                bg="#FBFDFF"
            )

            top.pack(fill="x")

            tk.Label(
                top,
                text=title,
                font=(self.font_family, 9, "bold"),
                fg="#718398",
                bg="#FBFDFF"
            ).pack(side="left")

            self.create_vector_icon(
                top,
                icon_name,
                accent,
                background="#E8EFF6",
                size=34
            ).pack(side="right")

            value_label = tk.Label(
                content,
                text="0",
                font=(self.font_family, 27, "bold"),
                fg="#163A52",
                bg="#FBFDFF"
            )

            value_label.pack(
                anchor="w",
                pady=(7, 0)
            )

            self.stat_labels[key] = value_label

        # AI prediction history summary cards use a separate JSON file.
        ai_section = tk.Frame(self.dashboard, bg="#EAF0F6")
        ai_section.pack(fill="x", pady=(10, 0))
        ai_heading = tk.Frame(ai_section, bg="#EAF0F6")
        ai_heading.pack(fill="x", pady=(0, 6))
        tk.Label(
            ai_heading, text="AI Prediction Insights",
            font=(self.font_family, 11, "bold"), fg="#163A52", bg="#EAF0F6"
        ).pack(side="left")
        tk.Button(
            ai_heading,
            text="Decision Analytics",
            command=self.view_ai_prediction_analytics,
            bg="#16866F",
            fg="white",
            activebackground="#116B59",
            activeforeground="white",
            font=(self.font_family, 8, "bold"),
            padx=10,
            pady=4,
            relief="flat",
            cursor="hand2"
        ).pack(side="right", padx=(0, 8))
        tk.Button(
            ai_heading,
            text="View Prediction History",
            command=self.view_ai_prediction_history,
            bg="#163A52",
            fg="white",
            activebackground="#24516D",
            activeforeground="white",
            font=(self.font_family, 8, "bold"),
            padx=10,
            pady=4,
            relief="flat",
            cursor="hand2"
        ).pack(side="right")

        ai_cards = [
            ("TOTAL PREDICTIONS", "total", "#2867A5"),
            ("ACCEPTED", "accepted", "#16866F"),
            ("CHANGED", "changed", "#7656C8"),
            ("IGNORED", "ignored", "#D18A24"),
            ("PENDING", "pending", "#64748B"),
            ("SUBMITTED", "submitted", "#0F766E"),
        ]
        ai_cards_row = tk.Frame(ai_section, bg="#EAF0F6")
        ai_cards_row.pack(fill="x")

        for title, key, accent in ai_cards:
            card = tk.Frame(
                ai_cards_row, bg="#FBFDFF",
                highlightbackground="#D7E1EC", highlightthickness=1,
                bd=0
            )
            card.pack(side="left", fill="both", expand=True, padx=(0, 8))
            tk.Frame(card, bg=accent, height=3).pack(fill="x")
            tk.Label(
                card, text=title, font=(self.font_family, 8, "bold"),
                fg="#718398", bg="#FBFDFF"
            ).pack(anchor="w", padx=10, pady=(7, 1))
            value_label = tk.Label(
                card, text="0", font=(self.font_family, 19, "bold"),
                fg="#163A52", bg="#FBFDFF"
            )
            value_label.pack(anchor="w", padx=10, pady=(0, 7))
            self.ai_stat_labels[key] = value_label

        self.update_dashboard()

    def update_dashboard(self):
        summary = self.issue_manager.generate_summary()
        for key, label in self.stat_labels.items():
            value = summary.get(key, 0)
            if key == "resolution_percentage":
                value = f"{value}%"
            label.config(text=str(value))

        ai_summary = {key: 0 for key in self.ai_stat_labels}
        if self.prediction_history is not None:
            try:
                ai_summary.update(self.prediction_history.get_summary())
            except Exception as error:
                print("Could not load AI prediction history summary:", error)
        for key, label in self.ai_stat_labels.items():
            label.config(text=str(ai_summary.get(key, 0)))


    def create_request_section(self):
        section = tk.Frame(
            self.root,
            bg="#EAF0F6"
        )

        section.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=(0, 14)
        )

        title_row = tk.Frame(
            section,
            bg="#EAF0F6"
        )

        title_row.pack(
            fill="x",
            pady=(0, 8)
        )

        title_group = tk.Frame(
            title_row,
            bg="#EAF0F6"
        )

        title_group.pack(side="left")

        tk.Label(
            title_group,
            text="Service Requests",
            font=(self.font_family, 18, "bold"),
            fg="#163A52",
            bg="#EAF0F6"
        ).pack(anchor="w")

        tk.Label(
            title_group,
            text="Review, assign and track citizen-reported issues",
            font=(self.font_family, 9),
            fg="#65788D",
            bg="#EAF0F6"
        ).pack(anchor="w", pady=(2, 0))

        toolbar = tk.Frame(
            section,
            bg="#FBFDFF",
            highlightbackground="#D7E1EC",
            highlightthickness=1
        )

        toolbar.pack(
            fill="x",
            pady=(0, 8)
        )

        search_area = tk.Frame(
            toolbar,
            bg="#FBFDFF"
        )

        search_area.pack(
            side="left",
            padx=13,
            pady=11
        )

        search_shell = tk.Frame(
            search_area,
            bg="#F1F5FA",
            highlightbackground="#CBD8E5",
            highlightthickness=1
        )

        search_shell.pack(side="left")

        self.create_vector_icon(
            search_shell,
            "search",
            "#7890A6",
            background="#F1F5FA",
            size=30
        ).pack(
            side="left",
            padx=(7, 1)
        )

        search_entry = tk.Entry(
            search_shell,
            textvariable=self.search_var,
            font=(self.font_family, 10),
            width=28,
            relief="flat",
            bd=0,
            bg="#F1F5FA",
            fg="#25384B",
            insertbackground="#25384B"
        )

        search_entry.pack(
            side="left",
            ipady=10,
            padx=(2, 10)
        )

        search_entry.bind(
            "<Return>",
            lambda event: self.search_issues()
        )

        self.create_action_button(
            search_area,
            "Search",
            self.search_issues,
            "#163A52"
        ).pack(
            side="left",
            padx=(8, 5)
        )

        self.create_action_button(
            search_area,
            "Clear",
            self.clear_search,
            "#E6EDF5",
            "#40546A"
        ).pack(side="left")

        action_area = tk.Frame(
            toolbar,
            bg="#FBFDFF"
        )

        action_area.pack(
            side="right",
            padx=10,
            pady=11
        )

        self.create_action_button(
            action_area,
            "New Request",
            self.open_add_request_form,
            "#2469A6"
        ).pack(side="left", padx=4)

        self.create_action_button(
            action_area,
            "Analytics",
            self.view_analytics,
            "#7656C8"
        ).pack(side="left", padx=4)

        self.create_action_button(
            action_area,
            "Work Orders",
            self.view_work_orders,
            "#137D78"
        ).pack(side="left", padx=4)

        self.create_action_button(
            action_area,
            "Export",
            self.export_csv,
            "#526477"
        ).pack(side="left", padx=4)

        self.create_action_button(
            action_area,
            "Refresh",
            self.refresh_table,
            "#E6EDF5",
            "#40546A"
        ).pack(
            side="left",
            padx=(4, 2)
        )

        footer = tk.Frame(
            section,
            bg="#EAF0F6"
        )

        footer.pack(
            fill="x",
            pady=(6, 0)
        )

        tk.Label(
            footer,
            text="SELECT A REQUEST TO VIEW DETAILS OR TAKE ACTION",
            font=(self.font_family, 8, "bold"),
            fg="#8291A1",
            bg="#EAF0F6"
        ).pack(
            side="left",
            pady=8
        )

        # Status filter placed between the instruction and action buttons.
        filter_area = tk.Frame(
            footer,
            bg="#EAF0F6"
        )

        filter_area.pack(
            side="left",
            padx=(24, 10),
            pady=3
        )

        tk.Label(
            filter_area,
            text="FILTER BY STATUS",
            font=(self.font_family, 8, "bold"),
            fg="#65788D",
            bg="#EAF0F6"
        ).pack(
            side="left",
            padx=(0, 8)
        )

        status_options = ["All Statuses"] + list(
            self.issue_manager.STATUSES
        )

        self.status_filter_combo = ttk.Combobox(
            filter_area,
            textvariable=self.status_filter_var,
            values=status_options,
            state="readonly",
            width=19,
            font=(self.font_family, 9)
        )

        self.status_filter_combo.pack(side="left")
        self.status_filter_combo.bind(
            "<<ComboboxSelected>>",
            lambda event: self.search_issues()
        )

        action_group = tk.Frame(
            footer,
            bg="#EAF0F6"
        )

        action_group.pack(side="right")

        self.create_action_button(
            action_group,
            "View Details",
            self.view_selected_issue,
            "#526477"
        ).pack(side="left", padx=4)

        self.create_action_button(
            action_group,
            "Edit Request",
            self.edit_selected_issue,
            "#2469A6"
        ).pack(side="left", padx=4)

        self.create_action_button(
            action_group,
            "Manage Assignment",
            self.manage_assignment,
            "#16805D"
        ).pack(side="left", padx=4)

        self.create_action_button(
            action_group,
            "Delete",
            self.delete_selected_issue,
            "#B64242"
        ).pack(side="left", padx=4)

        table_card = tk.Frame(
            section,
            bg="#FBFDFF",
            highlightbackground="#D7E1EC",
            highlightthickness=1
        )

        table_card.pack(
            fill="both",
            expand=True
        )

        table_heading = tk.Frame(
            table_card,
            bg="#FBFDFF"
        )

        table_heading.pack(
            fill="x",
            padx=17,
            pady=(9, 6)
        )

        tk.Label(
            table_heading,
            text="REQUEST REGISTER",
            font=(self.font_family, 9, "bold"),
            fg="#526477",
            bg="#FBFDFF"
        ).pack(side="left")

        self.record_count_label = tk.Label(
            table_heading,
            text="0 RECORDS",
            font=(self.font_family, 8, "bold"),
            fg="#65788D",
            bg="#FBFDFF"
        )

        self.record_count_label.pack(side="right")

        table_frame = tk.Frame(
            table_card,
            bg="#FBFDFF"
        )

        table_frame.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=(0, 8)
        )

        columns = (
            "ID",
            "Category",
            "Location",
            "Ward",
            "Department",
            "Officer",
            "Status"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        widths = {
            "ID": 115,
            "Category": 175,
            "Location": 220,
            "Ward": 75,
            "Department": 220,
            "Officer": 175,
            "Status": 140
        }

        for column in columns:
            self.table.heading(
                column,
                text=column.upper()
            )

            self.table.column(
                column,
                width=widths[column],
                minwidth=65,
                anchor="center",
                stretch=True
            )

        scrollbar_y = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.table.yview
        )

        scrollbar_x = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.table.xview
        )

        self.table.configure(
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set
        )

        self.table.tag_configure(
            "evenrow",
            background="#FBFDFF"
        )

        self.table.tag_configure(
            "oddrow",
            background="#EEF3F8"
        )

        self.table.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        scrollbar_y.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        scrollbar_x.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        self.table.bind(
            "<Double-1>",
            lambda event: self.view_selected_issue()
        )

    # ---------------------------------------------------------
    # BUTTONS AND COLORS
    # ---------------------------------------------------------

    def create_action_button(
        self,
        parent,
        text,
        command,
        background,
        foreground="#FBFDFF",
        width=None
    ):
        options = {
            "text": text,
            "command": command,
            "bg": background,
            "fg": foreground,
            "activebackground": background,
            "activeforeground": foreground,
            "font": ("Segoe UI", 9, "bold"),
            "relief": "flat",
            "bd": 0,
            "padx": 13,
            "pady": 10,
            "cursor": "hand2",
            "highlightthickness": 0
        }

        if width is not None:
            options["width"] = width

        button = tk.Button(
            parent,
            **options
        )

        hover_background = self.blend_color(
            background,
            "#FBFDFF",
            0.12
        )

        button.bind(
            "<Enter>",
            lambda event: button.config(
                bg=hover_background
            )
        )

        button.bind(
            "<Leave>",
            lambda event: button.config(
                bg=background
            )
        )

        return button

    def blend_color(self, first, second, amount):
        first = first.lstrip("#")
        second = second.lstrip("#")

        first_rgb = tuple(
            int(first[index:index + 2], 16)
            for index in (0, 2, 4)
        )

        second_rgb = tuple(
            int(second[index:index + 2], 16)
            for index in (0, 2, 4)
        )

        blended = tuple(
            round(a + (b - a) * amount)
            for a, b in zip(first_rgb, second_rgb)
        )

        return "#" + "".join(
            f"{value:02X}"
            for value in blended
        )


    def insert_issue_row(self, issue):
        row_index = len(
            self.table.get_children()
        )

        self.table.insert(
            "",
            "end",
            values=(
                issue.issue_id,
                issue.category,
                issue.location,
                issue.ward_number,
                issue.department,
                self.get_officer_name(
                    issue.assigned_officer_id
                ),
                issue.status
            ),
            tags=(
                "evenrow" if row_index % 2 == 0 else "oddrow",
            )
        )

    def refresh_table(self):
        # Refresh clears the text search but preserves the selected status filter.
        self.search_var.set("")
        self.apply_request_filters()
        self.update_dashboard()

    def search_issues(self):
        # Search and status filtering are applied together.
        self.apply_request_filters()

    def apply_request_filters(self):
        keyword = self.search_var.get().strip().lower()
        selected_status = self.status_filter_var.get()

        self.table.delete(
            *self.table.get_children()
        )

        visible_count = 0

        for issue in self.issue_manager.view_issues():
            if (
                selected_status != "All Statuses"
                and issue.status != selected_status
            ):
                continue

            searchable_values = [
                issue.issue_id,
                issue.category,
                issue.location,
                str(issue.ward_number),
                issue.department,
                self.get_officer_name(
                    issue.assigned_officer_id
                ),
                issue.status
            ]

            if keyword and not any(
                keyword in str(value).lower()
                for value in searchable_values
            ):
                continue

            self.insert_issue_row(issue)
            visible_count += 1

        if hasattr(self, "record_count_label"):
            if selected_status == "All Statuses" and not keyword:
                count_text = f"{visible_count} RECORDS"
            else:
                count_text = f"{visible_count} MATCHING RECORDS"

            self.record_count_label.config(
                text=count_text
            )

    def clear_search(self):
        self.search_var.set("")
        self.apply_request_filters()

    def get_selected_issue(self):
        selected = self.table.selection()

        if not selected:
            messagebox.showwarning(
                "No Selection",
                "Please select a service request first.",
                parent=self.root
            )
            return None

        values = self.table.item(
            selected[0],
            "values"
        )

        return self.issue_manager.search_issue(
            values[0]
        )


    def view_selected_issue(self):
        issue = self.get_selected_issue()

        if issue is None:
            return

        details = (
            f"Request ID: {issue.issue_id}\n\n"
            f"Corporation: {issue.corporation_id}\n"
            f"Ward Number: {issue.ward_number}\n"
            f"Category: {issue.category}\n"
            f"Location: {issue.location}\n\n"
            f"Description:\n{issue.description}\n\n"
            f"Submission Date: {issue.submission_date}\n"
            f"Department: {issue.department}\n"
            f"Status: {issue.status}"
        )

        messagebox.showinfo(
            "Request Details",
            details,
            parent=self.root
        )

    # ---------------------------------------------------------
    # EDIT REQUEST
    # ---------------------------------------------------------

    def edit_selected_issue(self):
        issue = self.get_selected_issue()

        if issue is None:
            return

        form = tk.Toplevel(self.root)
        form.title("Edit Service Request")
        form.geometry("520x470")
        form.resizable(False, False)
        form.configure(bg="#EAF0F6")
        form.transient(self.root)
        form.grab_set()

        tk.Label(
            form,
            text=f"Edit Request: {issue.issue_id}",
            font=(self.font_family, 16, "bold"),
            fg="#163A52",
            bg="#EAF0F6"
        ).pack(pady=15)

        fields = tk.Frame(
            form,
            bg="#EAF0F6"
        )

        fields.pack(
            fill="both",
            padx=30
        )

        tk.Label(
            fields,
            text="Category",
            bg="#EAF0F6",
            font=(self.font_family, 10, "bold")
        ).pack(anchor="w")

        category_var = tk.StringVar(
            value=issue.category
        )

        ttk.Combobox(
            fields,
            textvariable=category_var,
            values=self.issue_manager.CATEGORIES,
            state="readonly"
        ).pack(
            fill="x",
            pady=(4, 12)
        )

        tk.Label(
            fields,
            text="Location",
            bg="#EAF0F6",
            font=(self.font_family, 10, "bold")
        ).pack(anchor="w")

        location_entry = tk.Entry(
            fields,
            font=(self.font_family, 11)
        )

        location_entry.insert(
            0,
            issue.location
        )

        location_entry.pack(
            fill="x",
            pady=(4, 12)
        )

        tk.Label(
            fields,
            text="Description",
            bg="#EAF0F6",
            font=(self.font_family, 10, "bold")
        ).pack(anchor="w")

        description_text = tk.Text(
            fields,
            height=6,
            font=(self.font_family, 10),
            wrap="word"
        )

        description_text.insert(
            "1.0",
            issue.description
        )

        description_text.pack(
            fill="x",
            pady=(4, 15)
        )

        # Existing-request editing does not generate a new AI prediction.
        # Keep this local state empty so the optional history-update block below
        # remains safe and cannot reference the prediction state of another form.
        suggested_category = {
            "history_id": None,
            "value": None,
        }

        def save_changes():
            success = self.issue_manager.update_issue(
                issue.issue_id,
                category_var.get(),
                location_entry.get(),
                description_text.get(
                    "1.0",
                    "end"
                ).strip()
            )

            if success:
                history_id = suggested_category.get("history_id")
                if history_id and self.prediction_history is not None:
                    try:
                        selected_category = category_var.get()
                        predicted_category = suggested_category.get("value")
                        action = (
                            "accepted"
                            if selected_category == predicted_category
                            else "changed"
                        )
                        self.prediction_history.update_prediction(
                            history_id,
                            action,
                            selected_category=selected_category,
                            submitted=True
                        )
                    except Exception as error:
                        print("Could not update submitted AI prediction history:", error)

                messagebox.showinfo(
                    "Success",
                    "Request updated successfully.",
                    parent=form
                )

                form.destroy()
                self.refresh_table()

            else:
                messagebox.showerror(
                    "Error",
                    "Unable to update request.",
                    parent=form
                )

        tk.Button(
            form,
            text="Save Changes",
            command=save_changes,
            bg="#2563A6",
            fg="white",
            font=(self.font_family, 11, "bold"),
            padx=25,
            pady=8
        ).pack(pady=10)



    def load_departments(self, corporation_id):
        storage = JSONStorage(
            "data/departments.json"
        )

        records = storage.load_data()

        return [
            department
            for department in records
            if isinstance(department, dict)
            and department.get("corporation_id") == corporation_id
            and department.get("department_id")
            and department.get("name")
        ]

    def get_officer_name(self, officer_id):
        if not officer_id:
            return "Not Assigned"

        officer = self.officer_manager.search_officer(
            officer_id
        )

        return (
            officer["name"]
            if officer
            else officer_id
        )


    def manage_assignment(self):
        issue = self.get_selected_issue()

        if issue is None:
            return

        try:
            departments = self.load_departments(
                issue.corporation_id
            )

        except (OSError, ValueError, TypeError) as error:
            messagebox.showerror(
                "Department Error",
                str(error),
                parent=self.root
            )
            return

        if not departments:
            messagebox.showwarning(
                "No Departments",
                "No departments are available for this corporation.",
                parent=self.root
            )
            return

        form = tk.Toplevel(self.root)
        form.title("Manage Request Assignment")
        form.geometry("520x450")
        form.resizable(False, False)
        form.configure(bg="#EAF0F6")
        form.transient(self.root)
        form.grab_set()

        tk.Label(
            form,
            text=f"Manage Request: {issue.issue_id}",
            font=(self.font_family, 16, "bold"),
            fg="#163A52",
            bg="#EAF0F6"
        ).pack(pady=18)

        fields = tk.Frame(
            form,
            bg="#EAF0F6"
        )

        fields.pack(
            fill="x",
            padx=30
        )

        tk.Label(
            fields,
            text="Assign Department",
            font=(self.font_family, 10, "bold"),
            bg="#EAF0F6"
        ).pack(anchor="w")

        department_by_name = {
            item["name"]: item
            for item in departments
        }

        department_names = list(
            department_by_name
        )

        current_department = issue.department

        if current_department not in department_by_name:
            current_department = department_names[0]

        department_var = tk.StringVar(
            value=current_department
        )

        department_combo = ttk.Combobox(
            fields,
            textvariable=department_var,
            values=department_names,
            state="readonly"
        )

        department_combo.pack(
            fill="x",
            pady=(5, 12)
        )

        tk.Label(
            fields,
            text="Assign Officer",
            font=(self.font_family, 10, "bold"),
            bg="#EAF0F6"
        ).pack(anchor="w")

        officer_var = tk.StringVar()

        officer_combo = ttk.Combobox(
            fields,
            textvariable=officer_var,
            state="readonly"
        )

        officer_combo.pack(
            fill="x",
            pady=(5, 12)
        )

        officer_by_label = {}

        def update_officer_options(event=None):
            selected_department = department_by_name.get(
                department_var.get()
            )

            if not selected_department:
                officer_by_label.clear()
                officer_combo["values"] = []
                officer_var.set("")
                return

            officers = self.officer_manager.get_officers_by_department(
                selected_department["department_id"],
                issue.corporation_id
            )

            officer_by_label.clear()
            labels = []

            for officer in officers:
                label = (
                    f'{officer["name"]} '
                    f'({officer["officer_id"]})'
                )

                officer_by_label[label] = officer
                labels.append(label)

            officer_combo["values"] = labels

            current_officer = next(
                (
                    label
                    for label, officer in officer_by_label.items()
                    if officer["officer_id"] == issue.assigned_officer_id
                ),
                ""
            )

            officer_var.set(current_officer)

        department_combo.bind(
            "<<ComboboxSelected>>",
            update_officer_options
        )

        update_officer_options()

        tk.Label(
            fields,
            text="Request Status",
            font=(self.font_family, 10, "bold"),
            bg="#EAF0F6"
        ).pack(anchor="w")

        status_var = tk.StringVar(
            value=issue.status
        )

        ttk.Combobox(
            fields,
            textvariable=status_var,
            values=self.issue_manager.STATUSES,
            state="readonly"
        ).pack(
            fill="x",
            pady=(5, 15)
        )

        def save_assignment():
            selected_department = department_by_name.get(
                department_var.get()
            )

            selected_officer = officer_by_label.get(
                officer_var.get()
            )

            if not selected_department:
                messagebox.showerror(
                    "Invalid Department",
                    "Please select a valid department.",
                    parent=form
                )
                return

            if not selected_officer:
                messagebox.showerror(
                    "Officer Required",
                    "Please select an officer from the selected department.",
                    parent=form
                )
                return

            if not self.issue_manager.assign_officer(
                issue.issue_id,
                selected_department["name"],
                selected_officer["officer_id"]
            ):
                messagebox.showerror(
                    "Assignment Failed",
                    "Could not save the department and officer assignment.",
                    parent=form
                )
                return

            work_order_success, work_order_result = (
                self.work_order_manager.create_work_order(issue)
            )

            if not work_order_success:
                messagebox.showerror(
                    "Work Order Error",
                    "Officer assignment was saved, but work order "
                    f"creation failed: {work_order_result}",
                    parent=form
                )

                self.refresh_table()
                return

            if status_var.get() != "Assigned":
                if not self.issue_manager.update_status(
                    issue.issue_id,
                    status_var.get()
                ):
                    messagebox.showerror(
                        "Status Update Failed",
                        "The assignment was saved, but the status "
                        "could not be updated.",
                        parent=form
                    )

                    self.refresh_table()
                    return

            self.synchronize_issue_statuses()

            messagebox.showinfo(
                "Success",
                f'Assigned to {selected_officer["name"]} successfully.',
                parent=form
            )

            form.destroy()
            self.refresh_table()

        tk.Button(
            form,
            text="Save Assignment",
            command=save_assignment,
            bg="#16805D",
            fg="white",
            font=(self.font_family, 11, "bold"),
            padx=20,
            pady=8
        ).pack(pady=12)



    def view_work_orders(self):
        window = tk.Toplevel(self.root)
        window.title(
            "JONOSHOMADHAN | Work Order Management"
        )

        window.geometry("1280x720")
        window.minsize(980, 620)
        window.configure(bg="#EAF0F6")
        window.transient(self.root)
        window.update_idletasks()

        screen_width = window.winfo_screenwidth()
        screen_height = window.winfo_screenheight()

        if screen_width >= 1100 and screen_height >= 700:
            window.state("zoomed")

        palette = {
            "navy": "#102F46",
            "navy_light": "#1B4565",
            "teal": "#15958E",
            "blue": "#2875B8",
            "purple": "#7654C8",
            "green": "#15966F",
            "amber": "#D58A24",
            "red": "#C84B50",
            "ink": "#20364B",
            "muted": "#65788D",
            "line": "#D7E1EC",
            "surface": "#FBFDFF",
            "background": "#EAF0F6",
            "soft_blue": "#EAF2FA",
            "soft_green": "#E8F5EF",
            "soft_amber": "#FFF4E3",
            "soft_red": "#FCEBED"
        }

        style = ttk.Style(window)

        style.configure(
            "WorkOrder.Treeview",
            background="#FBFDFF",
            foreground=palette["ink"],
            fieldbackground="#FBFDFF",
            rowheight=43,
            font=(self.font_family, 10),
            borderwidth=0
        )

        style.configure(
            "WorkOrder.Treeview.Heading",
            background="#E6EDF5",
            foreground="#344B63",
            font=(self.font_family, 9, "bold"),
            relief="flat",
            padding=(12, 13)
        )

        style.map(
            "WorkOrder.Treeview",
            background=[("selected", "#DCEBFA")],
            foreground=[("selected", palette["navy"])]
        )

        style.map(
            "WorkOrder.Treeview.Heading",
            background=[("active", "#DCE6F0")]
        )

        # Header

        header = tk.Frame(
            window,
            bg=palette["navy"],
            height=108
        )

        header.pack(fill="x")
        header.pack_propagate(False)

        brand = tk.Frame(
            header,
            bg=palette["navy"]
        )

        brand.pack(
            side="left",
            padx=28,
            pady=19
        )

        mark = tk.Frame(
            brand,
            bg=palette["navy"],
            width=50,
            height=50
        )

        mark.pack(
            side="left",
            padx=(0, 13)
        )

        mark.pack_propagate(False)

        if self.app_icon:
            tk.Label(
                mark,
                image=self.app_icon,
                bg=palette["navy"],
                bd=0
            ).pack(expand=True)

        else:
            tk.Label(
                mark,
                text="J",
                font=(self.font_family, 23, "bold"),
                fg="#FBFDFF",
                bg="#1E7890"
            ).pack(expand=True)

        brand_text = tk.Frame(
            brand,
            bg=palette["navy"]
        )

        brand_text.pack(
            side="left",
            anchor="center"
        )

        tk.Label(
            brand_text,
            text="WORK ORDER MANAGEMENT",
            font=(self.font_family, 19, "bold"),
            fg="#FBFDFF",
            bg=palette["navy"]
        ).pack(anchor="w")

        tk.Label(
            brand_text,
            text="Monitor assignments, operational progress and completion verification",
            font=(self.font_family, 9),
            fg="#B9CCDA",
            bg=palette["navy"]
        ).pack(
            anchor="w",
            pady=(4, 0)
        )

        header_right = tk.Frame(
            header,
            bg=palette["navy"]
        )

        header_right.pack(
            side="right",
            padx=28,
            pady=28
        )

        tk.Label(
            header_right,
            text="ADMINISTRATION CONSOLE",
            font=(self.font_family, 9, "bold"),
            fg="#DCE8F0",
            bg=palette["navy"]
        ).pack(anchor="e")

        tk.Label(
            header_right,
            text=date.today().strftime("%d %B %Y"),
            font=(self.font_family, 9),
            fg="#AFC3D2",
            bg=palette["navy"]
        ).pack(
            anchor="e",
            pady=(5, 0)
        )

        tk.Frame(
            window,
            bg="#20A6A0",
            height=4
        ).pack(fill="x")

        body = tk.Frame(
            window,
            bg=palette["background"]
        )

        body.pack(
            fill="both",
            expand=True,
            padx=26,
            pady=20
        )

        # Overview heading

        heading_row = tk.Frame(
            body,
            bg=palette["background"]
        )

        heading_row.pack(
            fill="x",
            pady=(0, 14)
        )

        tk.Label(
            heading_row,
            text="Operational Overview",
            font=(self.font_family, 16, "bold"),
            fg=palette["navy"],
            bg=palette["background"]
        ).pack(side="left")

        tk.Label(
            heading_row,
            text="Live summary of assigned field activities",
            font=(self.font_family, 9),
            fg=palette["muted"],
            bg=palette["background"]
        ).pack(
            side="left",
            padx=13,
            pady=(4, 0)
        )

        # Summary cards

        summary_frame = tk.Frame(
            body,
            bg=palette["background"]
        )

        summary_frame.pack(
            fill="x",
            pady=(0, 18)
        )

        orders = self.work_order_manager.get_all_work_orders()

        summary_values = {
            "total": len(orders),

            "progress": sum(
                1
                for item in orders
                if item.get("status") == "In Progress"
            ),

            "completed": sum(
                1
                for item in orders
                if item.get("status") == "Completed"
            ),

            "pending": sum(
                1
                for item in orders
                if item.get("verification_status") == "Pending"
            )
        }

        summary_definitions = [
            ("TOTAL WORK ORDERS", "total", palette["blue"], "document"),
            ("IN PROGRESS", "progress", palette["amber"], "clock"),
            ("COMPLETED", "completed", palette["green"], "check"),
            ("AWAITING REVIEW", "pending", palette["purple"], "document")
        ]

        summary_labels = {}

        for index, (label, key, accent, icon_name) in enumerate(
            summary_definitions
        ):
            card = tk.Frame(
                summary_frame,
                bg=palette["surface"],
                highlightthickness=1,
                highlightbackground=palette["line"]
            )

            card.pack(
                side="left",
                fill="both",
                expand=True,
                padx=(0 if index == 0 else 10, 0)
            )

            tk.Frame(
                card,
                bg=accent,
                width=4
            ).pack(
                side="left",
                fill="y"
            )

            content = tk.Frame(
                card,
                bg=palette["surface"]
            )

            content.pack(
                side="left",
                fill="both",
                expand=True,
                padx=16,
                pady=13
            )

            top = tk.Frame(
                content,
                bg=palette["surface"]
            )

            top.pack(fill="x")

            tk.Label(
                top,
                text=label,
                font=(self.font_family, 8, "bold"),
                fg=palette["muted"],
                bg=palette["surface"]
            ).pack(
                side="left",
                anchor="w"
            )

            icon_holder = tk.Frame(
                top,
                bg="#EAF0F6",
                width=32,
                height=32
            )

            icon_holder.pack(side="right")
            icon_holder.pack_propagate(False)

            self.create_vector_icon(
                icon_holder,
                icon_name,
                accent,
                background="#EAF0F6",
                size=25
            ).pack(expand=True)

            value_label = tk.Label(
                content,
                text=str(summary_values[key]),
                font=(self.font_family, 23, "bold"),
                fg=palette["navy"],
                bg=palette["surface"]
            )

            value_label.pack(
                anchor="w",
                pady=(5, 0)
            )

            summary_labels[key] = value_label

        # Toolbar

        toolbar = tk.Frame(
            body,
            bg=palette["surface"],
            highlightthickness=1,
            highlightbackground=palette["line"]
        )

        toolbar.pack(
            fill="x",
            pady=(0, 14)
        )

        search_area = tk.Frame(
            toolbar,
            bg=palette["surface"]
        )

        search_area.pack(
            side="left",
            padx=13,
            pady=11
        )

        search_box = tk.Frame(
            search_area,
            bg="#F1F5FA",
            highlightthickness=1,
            highlightbackground="#DCE5EE"
        )

        search_box.pack(side="left")

        self.create_vector_icon(
            search_box,
            "search",
            "#7890A7",
            background="#F1F5FA",
            size=25
        ).pack(
            side="left",
            padx=(9, 2),
            pady=5
        )

        search_var = tk.StringVar()

        search_entry = tk.Entry(
            search_box,
            textvariable=search_var,
            width=29,
            font=(self.font_family, 10),
            relief="flat",
            bd=0,
            bg="#F1F5FA",
            fg=palette["ink"],
            insertbackground=palette["navy"]
        )

        search_entry.pack(
            side="left",
            padx=(2, 10),
            ipady=8
        )

        def action_button(
            parent,
            text,
            command,
            background,
            foreground="#FBFDFF"
        ):
            button = tk.Button(
                parent,
                text=text,
                command=command,
                bg=background,
                fg=foreground,
                activebackground=background,
                activeforeground=foreground,
                font=(self.font_family, 9, "bold"),
                relief="flat",
                bd=0,
                padx=15,
                pady=10,
                cursor="hand2"
            )

            button.bind(
                "<Enter>",
                lambda event: button.configure(
                    relief="solid",
                    bd=1
                )
            )

            button.bind(
                "<Leave>",
                lambda event: button.configure(
                    relief="flat",
                    bd=0
                )
            )

            return button

        # Work order table

        table_card = tk.Frame(
            body,
            bg=palette["surface"],
            highlightthickness=1,
            highlightbackground=palette["line"]
        )

        table_card.pack(
            fill="both",
            expand=True
        )

        table_heading = tk.Frame(
            table_card,
            bg=palette["surface"]
        )

        table_heading.pack(
            fill="x",
            padx=16,
            pady=(13, 10)
        )

        tk.Label(
            table_heading,
            text="WORK ORDER REGISTER",
            font=(self.font_family, 9, "bold"),
            fg=palette["ink"],
            bg=palette["surface"]
        ).pack(side="left")

        record_count_var = tk.StringVar()

        tk.Label(
            table_heading,
            textvariable=record_count_var,
            font=(self.font_family, 8, "bold"),
            fg=palette["muted"],
            bg=palette["surface"]
        ).pack(side="right")

        table_container = tk.Frame(
            table_card,
            bg=palette["surface"]
        )

        table_container.pack(
            fill="both",
            expand=True,
            padx=13,
            pady=(0, 13)
        )

        columns = (
            "Work Order ID",
            "Complaint ID",
            "Department",
            "Officer",
            "Work Status",
            "Verification"
        )

        table = ttk.Treeview(
            table_container,
            columns=columns,
            show="headings",
            selectmode="browse",
            style="WorkOrder.Treeview"
        )

        widths = {
            "Work Order ID": 125,
            "Complaint ID": 115,
            "Department": 235,
            "Officer": 185,
            "Work Status": 145,
            "Verification": 155
        }

        for column in columns:
            table.heading(
                column,
                text=column.upper()
            )

            table.column(
                column,
                width=widths[column],
                minwidth=95,
                anchor="center",
                stretch=True
            )

        table.tag_configure(
            "even",
            background="#FBFDFF"
        )

        table.tag_configure(
            "odd",
            background="#F5F8FC"
        )

        vertical_scroll = ttk.Scrollbar(
            table_container,
            orient="vertical",
            command=table.yview
        )

        horizontal_scroll = ttk.Scrollbar(
            table_container,
            orient="horizontal",
            command=table.xview
        )

        table.configure(
            yscrollcommand=vertical_scroll.set,
            xscrollcommand=horizontal_scroll.set
        )

        table.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        vertical_scroll.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        horizontal_scroll.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        table_container.grid_rowconfigure(
            0,
            weight=1
        )

        table_container.grid_columnconfigure(
            0,
            weight=1
        )

        # Refresh summary

        def refresh_summary():
            orders = self.work_order_manager.get_all_work_orders()

            summary_values = {
                "total": len(orders),

                "progress": sum(
                    1
                    for item in orders
                    if item.get("status") == "In Progress"
                ),

                "completed": sum(
                    1
                    for item in orders
                    if item.get("status") == "Completed"
                ),

                "pending": sum(
                    1
                    for item in orders
                    if item.get("verification_status") == "Pending"
                )
            }

            for key, value in summary_values.items():
                summary_labels[key].configure(
                    text=str(value)
                )

        # Refresh work order table

        def refresh_work_order_table():
            query = search_var.get().strip().lower()

            table.delete(
                *table.get_children()
            )

            visible_count = 0

            for order in self.work_order_manager.get_all_work_orders():
                officer = self.officer_manager.search_officer(
                    order["officer_id"]
                )

                officer_name = (
                    officer["name"]
                    if officer
                    else order["officer_id"]
                )

                row_values = (
                    order["work_order_id"],
                    order["issue_id"],
                    order["department"],
                    officer_name,
                    order["status"],
                    order.get(
                        "verification_status",
                        "Not Submitted"
                    )
                )

                if query and not any(
                    query in str(value).lower()
                    for value in row_values
                ):
                    continue

                table.insert(
                    "",
                    "end",
                    values=row_values,
                    tags=(
                        "even" if visible_count % 2 == 0 else "odd",
                    )
                )

                visible_count += 1

            record_count_var.set(
                f"{visible_count} RECORDS"
            )

            refresh_summary()

        # Selected work order

        def get_selected_work_order():
            selected = table.selection()

            if not selected:
                messagebox.showwarning(
                    "No Selection",
                    "Select a work order from the register first.",
                    parent=window
                )
                return None

            values = table.item(
                selected[0],
                "values"
            )

            work_order = self.work_order_manager.get_work_order(
                values[0]
            )

            if work_order is None:
                messagebox.showerror(
                    "Record Not Found",
                    "The selected work order could not be found.",
                    parent=window
                )
                return None

            return work_order

        # Update work order status

        def update_selected_work_order():
            work_order = get_selected_work_order()

            if work_order is None:
                return

            if work_order.get("verification_status") == "Verified":
                messagebox.showwarning(
                    "Verified Work Order",
                    "A verified work order cannot be changed.",
                    parent=window
                )
                return

            update_window = tk.Toplevel(window)

            update_window.title(
                f"Update {work_order['work_order_id']}"
            )

            update_window.geometry("500x390")
            update_window.resizable(False, False)
            update_window.configure(
                bg=palette["background"]
            )

            update_window.transient(window)
            update_window.grab_set()

            dialog_header = tk.Frame(
                update_window,
                bg=palette["navy"],
                height=88
            )

            dialog_header.pack(fill="x")
            dialog_header.pack_propagate(False)

            tk.Label(
                dialog_header,
                text="UPDATE WORK ORDER",
                font=(self.font_family, 15, "bold"),
                fg="#FBFDFF",
                bg=palette["navy"]
            ).pack(
                anchor="w",
                padx=25,
                pady=(19, 2)
            )

            tk.Label(
                dialog_header,
                text=(
                    f"{work_order['work_order_id']} | "
                    f"Complaint {work_order['issue_id']}"
                ),
                font=(self.font_family, 9),
                fg="#B9CCDA",
                bg=palette["navy"]
            ).pack(
                anchor="w",
                padx=25
            )

            form = tk.Frame(
                update_window,
                bg=palette["surface"]
            )

            form.pack(
                fill="both",
                expand=True,
                padx=20,
                pady=20
            )

            tk.Label(
                form,
                text="Work status",
                font=(self.font_family, 10, "bold"),
                fg=palette["ink"],
                bg=palette["surface"]
            ).pack(
                anchor="w",
                padx=18,
                pady=(18, 6)
            )

            status_var = tk.StringVar(
                value=work_order["status"]
            )

            status_combo = ttk.Combobox(
                form,
                textvariable=status_var,
                values=self.work_order_manager.STATUSES,
                state="readonly",
                font=(self.font_family, 10)
            )

            status_combo.pack(
                fill="x",
                padx=18,
                ipady=4
            )

            tk.Label(
                form,
                text="Changing the status updates the linked complaint automatically.",
                font=(self.font_family, 8),
                fg=palette["muted"],
                bg=palette["surface"]
            ).pack(
                anchor="w",
                padx=18,
                pady=(8, 18)
            )

            def save_work_order_status():
                new_status = status_var.get()

                if not self.work_order_manager.update_work_order_status(
                    work_order["work_order_id"],
                    new_status
                ):
                    messagebox.showerror(
                        "Update Failed",
                        "Could not update the work order status.",
                        parent=update_window
                    )
                    return

                self.synchronize_issue_statuses()

                messagebox.showinfo(
                    "Saved",
                    "Work order status updated successfully.",
                    parent=update_window
                )

                update_window.destroy()
                refresh_work_order_table()
                self.refresh_table()

            button_row = tk.Frame(
                form,
                bg=palette["surface"]
            )

            button_row.pack(
                fill="x",
                padx=18,
                pady=(0, 15)
            )

            action_button(
                button_row,
                "Save Changes",
                save_work_order_status,
                palette["green"]
            ).pack(side="left")

            action_button(
                button_row,
                "Cancel",
                update_window.destroy,
                "#E6EDF5",
                palette["ink"]
            ).pack(
                side="left",
                padx=8
            )

        # Verify work order completion

        def verify_selected_work_order():
            work_order = get_selected_work_order()

            if work_order is None:
                return

            if work_order["status"] != "Completed":
                messagebox.showwarning(
                    "Work Not Completed",
                    "Only completed work orders can be submitted for verification.",
                    parent=window
                )
                return

            if work_order.get("verification_status") != "Pending":
                messagebox.showwarning(
                    "Verification Unavailable",
                    "This work order is not awaiting verification.",
                    parent=window
                )
                return

            verify_window = tk.Toplevel(window)

            verify_window.title(
                f"Verify {work_order['work_order_id']}"
            )

            verify_window.geometry("590x590")
            verify_window.minsize(540, 540)
            verify_window.configure(
                bg=palette["background"]
            )

            verify_window.transient(window)
            verify_window.grab_set()

            verify_header = tk.Frame(
                verify_window,
                bg=palette["navy"],
                height=105
            )

            verify_header.pack(fill="x")
            verify_header.pack_propagate(False)

            tk.Label(
                verify_header,
                text="COMPLETION VERIFICATION",
                font=(self.font_family, 15, "bold"),
                fg="#FBFDFF",
                bg=palette["navy"]
            ).pack(
                anchor="w",
                padx=26,
                pady=(20, 4)
            )

            tk.Label(
                verify_header,
                text=(
                    f"{work_order['work_order_id']} | "
                    f"Complaint {work_order['issue_id']}"
                ),
                font=(self.font_family, 9),
                fg="#B9CCDA",
                bg=palette["navy"]
            ).pack(
                anchor="w",
                padx=26
            )

            form = tk.Frame(
                verify_window,
                bg=palette["surface"]
            )

            form.pack(
                fill="both",
                expand=True,
                padx=20,
                pady=18
            )

            info_grid = tk.Frame(
                form,
                bg=palette["surface"]
            )

            info_grid.pack(
                fill="x",
                padx=20,
                pady=(18, 15)
            )

            info_items = [
                ("DEPARTMENT", work_order["department"]),
                (
                    "ASSIGNED OFFICER",
                    self.get_officer_name(
                        work_order["officer_id"]
                    )
                )
            ]

            for index, (label, value) in enumerate(info_items):
                cell = tk.Frame(
                    info_grid,
                    bg="#F1F5FA"
                )

                cell.grid(
                    row=0,
                    column=index,
                    sticky="nsew",
                    padx=(0 if index == 0 else 8, 0)
                )

                info_grid.grid_columnconfigure(
                    index,
                    weight=1
                )

                tk.Label(
                    cell,
                    text=label,
                    font=(self.font_family, 8, "bold"),
                    fg=palette["muted"],
                    bg="#F1F5FA"
                ).pack(
                    anchor="w",
                    padx=12,
                    pady=(10, 3)
                )

                tk.Label(
                    cell,
                    text=value,
                    font=(self.font_family, 9, "bold"),
                    fg=palette["ink"],
                    bg="#F1F5FA",
                    wraplength=220,
                    justify="left"
                ).pack(
                    anchor="w",
                    padx=12,
                    pady=(0, 10)
                )

            tk.Label(
                form,
                text="Verification decision",
                font=(self.font_family, 10, "bold"),
                fg=palette["ink"],
                bg=palette["surface"]
            ).pack(
                anchor="w",
                padx=20,
                pady=(4, 8)
            )

            decision_var = tk.StringVar(
                value="Approve"
            )

            decision_area = tk.Frame(
                form,
                bg=palette["surface"]
            )

            decision_area.pack(
                fill="x",
                padx=20
            )

            ttk.Radiobutton(
                decision_area,
                text="Approve completion",
                variable=decision_var,
                value="Approve"
            ).pack(
                side="left",
                padx=(0, 22)
            )

            ttk.Radiobutton(
                decision_area,
                text="Reject completion",
                variable=decision_var,
                value="Reject"
            ).pack(side="left")

            tk.Label(
                form,
                text="Verification notes",
                font=(self.font_family, 10, "bold"),
                fg=palette["ink"],
                bg=palette["surface"]
            ).pack(
                anchor="w",
                padx=20,
                pady=(18, 7)
            )

            notes_text = tk.Text(
                form,
                height=6,
                font=(self.font_family, 10),
                wrap="word",
                relief="solid",
                bd=1,
                highlightthickness=1,
                highlightbackground=palette["line"],
                highlightcolor=palette["blue"],
                padx=10,
                pady=9
            )

            notes_text.pack(
                fill="x",
                padx=20
            )

            tk.Label(
                form,
                text="A verification note is required for both approval and rejection.",
                font=(self.font_family, 8),
                fg=palette["muted"],
                bg=palette["surface"]
            ).pack(
                anchor="w",
                padx=20,
                pady=(6, 14)
            )

            def save_verification():
                notes = notes_text.get(
                    "1.0",
                    "end"
                ).strip()

                if not notes:
                    messagebox.showerror(
                        "Notes Required",
                        "Enter verification notes before saving.",
                        parent=verify_window
                    )
                    return

                issue = self.issue_manager.search_issue(
                    work_order["issue_id"]
                )

                if issue is None:
                    messagebox.showerror(
                        "Complaint Not Found",
                        "The original complaint could not be found.",
                        parent=verify_window
                    )
                    return

                old_issue_status = issue.status
                approved = decision_var.get() == "Approve"

                target_issue_status = (
                    "Resolved"
                    if approved
                    else "In Progress"
                )

                if not self.issue_manager.update_status(
                    issue.issue_id,
                    target_issue_status
                ):
                    messagebox.showerror(
                        "Complaint Update Failed",
                        "The linked complaint status could not be saved.",
                        parent=verify_window
                    )
                    return

                success, result = self.work_order_manager.verify_work_order(
                    work_order["work_order_id"],
                    approved,
                    notes
                )

                if not success:
                    self.issue_manager.update_status(
                        issue.issue_id,
                        old_issue_status
                    )

                    messagebox.showerror(
                        "Verification Failed",
                        result,
                        parent=verify_window
                    )
                    return

                self.synchronize_issue_statuses()

                messagebox.showinfo(
                    "Verification Saved",
                    (
                        "Completion approved. The complaint is now Resolved."
                        if approved
                        else "Completion rejected. The work order has returned to In Progress."
                    ),
                    parent=verify_window
                )

                verify_window.destroy()
                refresh_work_order_table()
                self.refresh_table()

            button_row = tk.Frame(
                form,
                bg=palette["surface"]
            )

            button_row.pack(
                fill="x",
                padx=20,
                pady=(15, 18)
            )

            action_button(
                button_row,
                "Save Verification",
                save_verification,
                palette["green"]
            ).pack(side="left")

            action_button(
                button_row,
                "Cancel",
                verify_window.destroy,
                "#E6EDF5",
                palette["ink"]
            ).pack(
                side="left",
                padx=8
            )

        # Toolbar buttons

        action_button(
            search_area,
            "Search",
            refresh_work_order_table,
            palette["navy"]
        ).pack(
            side="left",
            padx=(9, 5)
        )

        action_button(
            search_area,
            "Clear",
            lambda: (
                search_var.set(""),
                refresh_work_order_table()
            ),
            "#E6EDF5",
            palette["ink"]
        ).pack(
            side="left",
            padx=3
        )

        search_entry.bind(
            "<Return>",
            lambda event: refresh_work_order_table()
        )

        action_area = tk.Frame(
            toolbar,
            bg=palette["surface"]
        )

        action_area.pack(
            side="right",
            padx=13,
            pady=11
        )

        action_button(
            action_area,
            "Update Status",
            update_selected_work_order,
            palette["green"]
        ).pack(
            side="left",
            padx=4
        )

        action_button(
            action_area,
            "Verify Completion",
            verify_selected_work_order,
            palette["blue"]
        ).pack(
            side="left",
            padx=4
        )

        action_button(
            action_area,
            "Refresh",
            refresh_work_order_table,
            "#E6EDF5",
            palette["ink"]
        ).pack(
            side="left",
            padx=4
        )

        action_button(
            action_area,
            "Close",
            window.destroy,
            palette["navy"]
        ).pack(
            side="left",
            padx=(4, 0)
        )

        refresh_work_order_table()
        search_entry.focus_set()


    def delete_selected_issue(self):
        issue = self.get_selected_issue()

        if issue is None:
            return

        confirm = messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete request {issue.issue_id}?",
            parent=self.root
        )

        if not confirm:
            return

        if self.issue_manager.delete_issue(issue.issue_id):
            messagebox.showinfo(
                "Success",
                "Request deleted successfully.",
                parent=self.root
            )

            self.refresh_table()

        else:
            messagebox.showerror(
                "Error",
                "Unable to delete the request.",
                parent=self.root
            )


    def open_add_request_form(self):
        form = tk.Toplevel(self.root)

        form.title("Add New Service Request")
        form.geometry("560x760")
        form.resizable(False, False)
        form.configure(bg="#EAF0F6")
        form.transient(self.root)
        form.grab_set()

        tk.Label(
            form,
            text="Submit a New Service Request",
            font=(self.font_family, 17, "bold"),
            fg="#163A52",
            bg="#EAF0F6"
        ).pack(pady=18)

        fields = tk.Frame(
            form,
            bg="#EAF0F6"
        )

        fields.pack(
            fill="both",
            padx=30
        )

        tk.Label(
            fields,
            text="City Corporation",
            bg="#EAF0F6",
            font=(self.font_family, 10, "bold")
        ).pack(anchor="w")

        corporation_var = tk.StringVar(
            value="CC-001"
        )

        ttk.Combobox(
            fields,
            textvariable=corporation_var,
            values=[
                "CC-001",
                "CC-002",
                "CC-003",
                "CC-004",
                "CC-005"
            ],
            state="readonly"
        ).pack(
            fill="x",
            pady=(4, 12)
        )

        tk.Label(
            fields,
            text="Ward Number",
            bg="#EAF0F6",
            font=(self.font_family, 10, "bold")
        ).pack(anchor="w")

        ward_entry = tk.Entry(
            fields,
            font=(self.font_family, 11)
        )

        ward_entry.pack(
            fill="x",
            pady=(4, 12)
        )

        tk.Label(
            fields,
            text="Issue Category",
            bg="#EAF0F6",
            font=(self.font_family, 10, "bold")
        ).pack(anchor="w")

        category_var = tk.StringVar()

        ttk.Combobox(
            fields,
            textvariable=category_var,
            values=self.issue_manager.CATEGORIES,
            state="readonly"
        ).pack(
            fill="x",
            pady=(4, 12)
        )

        tk.Label(
            fields,
            text="Location",
            bg="#EAF0F6",
            font=(self.font_family, 10, "bold")
        ).pack(anchor="w")

        location_entry = tk.Entry(
            fields,
            font=(self.font_family, 11)
        )

        location_entry.pack(
            fill="x",
            pady=(4, 12)
        )

        tk.Label(
            fields,
            text="Problem Description",
            bg="#EAF0F6",
            font=(self.font_family, 10, "bold")
        ).pack(anchor="w")

        description_text = tk.Text(
            fields,
            height=5,
            font=(self.font_family, 10),
            wrap="word"
        )

        description_text.pack(
            fill="x",
            pady=(4, 15)
        )

        # -------------------------------------------------------------
        # AI-assisted category suggestion. This is optional: the user
        # reviews and applies the suggestion; submission stays manual.
        # -------------------------------------------------------------
        prediction_var = tk.StringVar(
            value="AI suggestion: Not generated yet"
        )
        suggested_category = {
            "value": None,
            "confidence": None,
            "history_id": None,
            "action": "pending",
            "applying_suggestion": False,
        }
        LOW_CONFIDENCE_THRESHOLD = 60.0

        prediction_label = tk.Label(
            fields,
            textvariable=prediction_var,
            bg="#EAF0F6",
            fg="#36566F",
            font=(self.font_family, 9),
            anchor="w",
            justify="left",
            wraplength=480
        )
        prediction_label.pack(
            fill="x",
            pady=(0, 8)
        )

        def suggest_category():
            description = description_text.get("1.0", "end").strip()

            if not description:
                suggested_category["value"] = None
                suggested_category["confidence"] = None
                messagebox.showwarning(
                    "Description Required",
                    "Please describe the problem before requesting an AI suggestion.",
                    parent=form
                )
                return

            if self.prediction_service is None:
                suggested_category["value"] = None
                suggested_category["confidence"] = None
                prediction_var.set(
                    "AI suggestion unavailable: prediction service could not be loaded."
                )
                return

            try:
                result = self.prediction_service.predict_category_with_confidence(
                    description
                )
            except Exception as error:
                suggested_category["value"] = None
                suggested_category["confidence"] = None
                prediction_var.set("AI suggestion could not be generated.")
                messagebox.showerror(
                    "Prediction Error",
                    f"Could not generate a category suggestion.\n{error}",
                    parent=form
                )
                return

            if not result:
                suggested_category["value"] = None
                suggested_category["confidence"] = None
                prediction_var.set(
                    "AI suggestion unavailable. Please check the trained model."
                )
                return

            predicted = result.get("category")
            confidence = result.get("confidence")

            # Reject model output that is not one of the application's categories.
            if predicted not in self.issue_manager.CATEGORIES:
                suggested_category["value"] = None
                suggested_category["confidence"] = None
                prediction_var.set(
                    "The model returned an unrecognized category. Please select manually."
                )
                return

            # Only unresolved predictions become ignored; retain prior decisions.
            previous_history_id = suggested_category.get("history_id")
            if (
                previous_history_id
                and suggested_category.get("action") == "pending"
                and self.prediction_history is not None
            ):
                try:
                    self.prediction_history.update_prediction(
                        previous_history_id, "ignored"
                    )
                except Exception as error:
                    print("Could not update previous AI prediction history:", error)

            suggested_category["value"] = predicted
            suggested_category["confidence"] = confidence
            suggested_category["history_id"] = None
            suggested_category["action"] = "pending"

            if self.prediction_history is not None:
                try:
                    suggested_category["history_id"] = (
                        self.prediction_history.record_prediction(
                            description, predicted, confidence=confidence
                        )
                    )
                except Exception as error:
                    print("Could not save AI prediction history:", error)

            self.update_dashboard()

            if confidence is None:
                prediction_label.configure(fg="#36566F")
                prediction_var.set(
                    f"AI Suggested Category: {predicted} | Confidence unavailable"
                )
            elif confidence < LOW_CONFIDENCE_THRESHOLD:
                prediction_label.configure(fg="#B45309")
                prediction_var.set(
                    f"AI Suggested Category: {predicted} | Confidence: {confidence:.2f}%\n"
                    "Low-confidence prediction. Please review and choose manually if needed."
                )
            else:
                prediction_label.configure(fg="#36566F")
                prediction_var.set(
                    f"AI Suggested Category: {predicted} | Confidence: {confidence:.2f}%"
                )

        def use_suggested_category():
            predicted = suggested_category["value"]
            if predicted is None:
                messagebox.showinfo(
                    "No Suggestion",
                    "Generate a valid AI suggestion first.",
                    parent=form
                )
                return

            suggested_category["applying_suggestion"] = True
            category_var.set(predicted)
            suggested_category["applying_suggestion"] = False

            history_id = suggested_category.get("history_id")
            if history_id and self.prediction_history is not None:
                try:
                    self.prediction_history.update_prediction(
                        history_id,
                        "accepted",
                        selected_category=predicted
                    )
                    suggested_category["action"] = "accepted"
                except Exception as error:
                    print("Could not record accepted AI suggestion:", error)

            self.update_dashboard()

        def on_category_changed(*_):
            history_id = suggested_category.get("history_id")
            predicted = suggested_category.get("value")
            selected = category_var.get()

            if (
                suggested_category.get("applying_suggestion")
                or not history_id
                or not predicted
                or not selected
                or self.prediction_history is None
            ):
                return

            action = "accepted" if selected == predicted else "changed"
            try:
                self.prediction_history.update_prediction(
                    history_id, action, selected_category=selected
                )
                suggested_category["action"] = action
            except Exception as error:
                print("Could not record category decision:", error)
            self.update_dashboard()

        category_var.trace_add("write", on_category_changed)

        prediction_buttons = tk.Frame(
            fields,
            bg="#EAF0F6"
        )
        prediction_buttons.pack(
            fill="x",
            pady=(0, 12)
        )

        tk.Button(
            prediction_buttons,
            text="Suggest Category (AI)",
            command=suggest_category,
            bg="#245B86",
            fg="white",
            font=(self.font_family, 9, "bold"),
            padx=12,
            pady=6
        ).pack(side="left", padx=(0, 8))

        tk.Button(
            prediction_buttons,
            text="Use Suggestion",
            command=use_suggested_category,
            bg="#E5EDF5",
            fg="#163A52",
            font=(self.font_family, 9, "bold"),
            padx=12,
            pady=6
        ).pack(side="left")

        def submit_request():
            try:
                ward_number = int(
                    ward_entry.get().strip()
                )

            except ValueError:
                messagebox.showerror(
                    "Invalid Input",
                    "Please enter a valid ward number.",
                    parent=form
                )
                return

            success, result = self.issue_manager.create_issue(
                corporation_id=corporation_var.get(),
                ward_number=ward_number,
                category=category_var.get(),
                location=location_entry.get(),
                description=description_text.get(
                    "1.0",
                    "end"
                ).strip(),
                submission_date=date.today().isoformat()
            )

            if success:
                history_id = suggested_category.get("history_id")
                if history_id and self.prediction_history is not None:
                    try:
                        selected_category = category_var.get()
                        predicted_category = suggested_category.get("value")
                        action = (
                            "accepted" if selected_category == predicted_category
                            else "changed"
                        )
                        self.prediction_history.update_prediction(
                            history_id, action,
                            selected_category=selected_category, submitted=True
                        )
                        suggested_category["action"] = action
                    except Exception as error:
                        print("Could not update submitted AI prediction history:", error)

                messagebox.showinfo(
                    "Success",
                    f"Request submitted successfully!\n"
                    f"Request ID: {result}",
                    parent=form
                )

                form.destroy()
                self.refresh_table()

            else:
                messagebox.showerror(
                    "Submission Failed",
                    result,
                    parent=form
                )

        tk.Button(
            form,
            text="Submit Request",
            command=submit_request,
            bg="#16805D",
            fg="white",
            font=(self.font_family, 11, "bold"),
            padx=25,
            pady=9
        ).pack(pady=12)


    def view_ai_prediction_analytics(self):
        """Show descriptive analytics calculated from saved AI prediction history."""
        if self.prediction_history is None:
            messagebox.showwarning(
                "AI Analytics Unavailable",
                "The AI prediction history service is not available.",
                parent=self.root
            )
            return

        try:
            records = self.prediction_history.get_records()
        except Exception as error:
            messagebox.showerror(
                "AI Analytics Read Failed",
                f"Could not load AI prediction history.\n\n{error}",
                parent=self.root
            )
            return

        total = len(records)
        action_counts = {key: 0 for key in ("accepted", "changed", "ignored", "pending")}
        category_counts = {}
        confidence_values = []
        submitted_count = 0

        for record in records:
            action = str(record.get("action") or "pending").lower()
            if action not in action_counts:
                action = "pending"
            action_counts[action] += 1

            category = str(record.get("predicted_category") or "Uncategorized")
            category_counts[category] = category_counts.get(category, 0) + 1

            confidence = record.get("confidence")
            if isinstance(confidence, (int, float)) and 0 <= confidence <= 100:
                confidence_values.append(float(confidence))

            if record.get("submitted") is True:
                submitted_count += 1

        decided_count = action_counts["accepted"] + action_counts["changed"]
        acceptance_rate = (action_counts["accepted"] / decided_count * 100) if decided_count else 0.0
        change_rate = (action_counts["changed"] / decided_count * 100) if decided_count else 0.0
        submission_rate = (submitted_count / total * 100) if total else 0.0
        average_confidence = (sum(confidence_values) / len(confidence_values)) if confidence_values else None

        window = tk.Toplevel(self.root)
        window.title("Jonoshomadhan | AI Decision Analytics")
        window.geometry("920x680")
        window.minsize(760, 560)
        window.configure(bg="#EAF0F6")
        window.transient(self.root)

        tk.Label(
            window, text="AI Prediction Decision Analytics",
            font=(self.font_family, 18, "bold"), fg="#163A52", bg="#EAF0F6"
        ).pack(anchor="w", padx=22, pady=(18, 3))
        tk.Label(
            window,
            text="Descriptive statistics from recorded AI predictions — not a measure of model accuracy.",
            font=(self.font_family, 9), fg="#65788D", bg="#EAF0F6"
        ).pack(anchor="w", padx=22, pady=(0, 16))

        metrics_frame = tk.Frame(window, bg="#EAF0F6")
        metrics_frame.pack(fill="x", padx=16)
        metrics = [
            ("AVERAGE CONFIDENCE", f"{average_confidence:.2f}%" if average_confidence is not None else "N/A", "Based on records with confidence"),
            ("ACCEPTANCE RATE", f"{acceptance_rate:.1f}%", "Accepted / (Accepted + Changed)"),
            ("CHANGE RATE", f"{change_rate:.1f}%", "Changed / (Accepted + Changed)"),
            ("SUBMISSION RATE", f"{submission_rate:.1f}%", "Submitted / All predictions"),
        ]
        for index, (label, value, note) in enumerate(metrics):
            card = tk.Frame(metrics_frame, bg="#FBFDFF", highlightbackground="#D7E1EC", highlightthickness=1)
            card.grid(row=0, column=index, sticky="nsew", padx=5, pady=4)
            metrics_frame.columnconfigure(index, weight=1)
            tk.Label(card, text=label, font=(self.font_family, 8, "bold"), fg="#65788D", bg="#FBFDFF").pack(anchor="w", padx=10, pady=(10, 3))
            tk.Label(card, text=value, font=(self.font_family, 19, "bold"), fg="#163A52", bg="#FBFDFF").pack(anchor="w", padx=10)
            tk.Label(card, text=note, font=(self.font_family, 7), fg="#65788D", bg="#FBFDFF", wraplength=175, justify="left").pack(anchor="w", padx=10, pady=(3, 10))

        body = tk.Frame(window, bg="#EAF0F6")
        body.pack(fill="both", expand=True, padx=22, pady=(16, 8))
        left = tk.LabelFrame(body, text="Prediction Actions", font=(self.font_family, 10, "bold"), bg="#FBFDFF", fg="#163A52", padx=12, pady=10)
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))
        right = tk.LabelFrame(body, text="Predicted Category Distribution", font=(self.font_family, 10, "bold"), bg="#FBFDFF", fg="#163A52", padx=12, pady=10)
        right.pack(side="left", fill="both", expand=True, padx=(8, 0))

        action_colors = {"accepted": "#16866F", "changed": "#7656C8", "ignored": "#D18A24", "pending": "#64748B"}
        for action, count in action_counts.items():
            row = tk.Frame(left, bg="#FBFDFF")
            row.pack(fill="x", pady=8)
            tk.Label(row, text=action.title(), width=12, anchor="w", font=(self.font_family, 9), bg="#FBFDFF", fg="#536B80").pack(side="left")
            bar_area = tk.Frame(row, bg="#E6EDF5", height=16)
            bar_area.pack(side="left", fill="x", expand=True, padx=8)
            bar_area.pack_propagate(False)
            if total:
                tk.Frame(bar_area, bg=action_colors[action], width=max(2, int(220 * count / total))).pack(side="left", fill="y")
            tk.Label(row, text=f"{count} ({count / total * 100:.1f}%)" if total else "0 (0.0%)", width=12, anchor="e", font=(self.font_family, 8, "bold"), bg="#FBFDFF", fg="#163A52").pack(side="right")

        category_tree = ttk.Treeview(right, columns=("category", "count", "share"), show="headings", height=9)
        category_tree.heading("category", text="CATEGORY")
        category_tree.heading("count", text="PREDICTIONS")
        category_tree.heading("share", text="SHARE")
        category_tree.column("category", width=170, anchor="w")
        category_tree.column("count", width=90, anchor="center")
        category_tree.column("share", width=80, anchor="center")
        category_tree.pack(fill="both", expand=True, pady=(4, 8))
        for category, count in sorted(category_counts.items(), key=lambda item: (-item[1], item[0].lower())):
            category_tree.insert("", "end", values=(category, count, f"{count / total * 100:.1f}%" if total else "0.0%"))

        footer = tk.Frame(window, bg="#EAF0F6")
        footer.pack(fill="x", padx=22, pady=(0, 16))
        tk.Label(
            footer, text=f"Total predictions: {total}   |   Records with confidence: {len(confidence_values)}   |   Submitted: {submitted_count}",
            font=(self.font_family, 8), fg="#65788D", bg="#EAF0F6"
        ).pack(side="left")
        tk.Button(
            footer, text="Close", command=window.destroy, bg="#163A52", fg="white",
            font=(self.font_family, 9, "bold"), padx=20, pady=7, relief="flat"
        ).pack(side="right")

    def view_ai_prediction_history(self):
        """Display searchable and filterable AI prediction history."""
        if self.prediction_history is None:
            messagebox.showwarning(
                "AI History Unavailable",
                "The AI prediction history service is not available.",
                parent=self.root
            )
            return

        window = tk.Toplevel(self.root)
        window.title("Jonoshomadhan | AI Prediction History")
        window.geometry("1180x650")
        window.minsize(900, 500)
        window.configure(bg="#EAF0F6")
        window.transient(self.root)

        heading = tk.Frame(window, bg="#EAF0F6")
        heading.pack(fill="x", padx=20, pady=(16, 8))
        tk.Label(
            heading,
            text="AI Prediction History",
            font=(self.font_family, 17, "bold"),
            fg="#163A52",
            bg="#EAF0F6"
        ).pack(side="left")

        tk.Label(
            window,
            text="Review AI category predictions, confidence scores, user decisions and submission status.",
            font=(self.font_family, 9),
            fg="#65788D",
            bg="#EAF0F6"
        ).pack(anchor="w", padx=20, pady=(0, 10))

        filters = tk.Frame(window, bg="#FBFDFF", highlightbackground="#D7E1EC", highlightthickness=1)
        filters.pack(fill="x", padx=20, pady=(0, 10))

        tk.Label(filters, text="Search", bg="#FBFDFF", fg="#536B80", font=(self.font_family, 9, "bold")).pack(side="left", padx=(12, 5), pady=10)
        search_var = tk.StringVar()
        search_entry = ttk.Entry(filters, textvariable=search_var, width=30)
        search_entry.pack(side="left", padx=(0, 14), pady=8)

        tk.Label(filters, text="Action", bg="#FBFDFF", fg="#536B80", font=(self.font_family, 9, "bold")).pack(side="left", padx=(0, 5))
        action_var = tk.StringVar(value="All Actions")
        action_filter = ttk.Combobox(
            filters, textvariable=action_var, state="readonly", width=15,
            values=("All Actions", "accepted", "changed", "ignored", "pending")
        )
        action_filter.pack(side="left", padx=(0, 14), pady=8)

        tk.Label(filters, text="Submission", bg="#FBFDFF", fg="#536B80", font=(self.font_family, 9, "bold")).pack(side="left", padx=(0, 5))
        submitted_var = tk.StringVar(value="All")
        submitted_filter = ttk.Combobox(
            filters, textvariable=submitted_var, state="readonly", width=12,
            values=("All", "Submitted", "Not Submitted")
        )
        submitted_filter.pack(side="left", padx=(0, 12), pady=8)

        table_frame = tk.Frame(window, bg="#FBFDFF")
        table_frame.pack(fill="both", expand=True, padx=20, pady=(0, 8))

        columns = ("timestamp", "description", "predicted", "confidence", "selected", "action", "submitted")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        headings = {
            "timestamp": ("DATE / TIME", 150, "w"),
            "description": ("COMPLAINT DESCRIPTION", 300, "w"),
            "predicted": ("PREDICTED CATEGORY", 145, "center"),
            "confidence": ("CONFIDENCE", 90, "center"),
            "selected": ("SELECTED CATEGORY", 145, "center"),
            "action": ("USER ACTION", 95, "center"),
            "submitted": ("SUBMITTED", 85, "center"),
        }
        for column, (label, width, anchor) in headings.items():
            tree.heading(column, text=label)
            tree.column(column, width=width, minwidth=70, anchor=anchor, stretch=True)

        y_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        x_scroll = ttk.Scrollbar(table_frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)
        tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        count_label = tk.Label(window, text="0 records", bg="#EAF0F6", fg="#65788D", font=(self.font_family, 9))
        count_label.pack(anchor="w", padx=22, pady=(0, 5))

        try:
            records = self.prediction_history.get_records()
        except Exception as error:
            messagebox.showerror(
                "History Read Failed",
                f"Could not load AI prediction history.\n\n{error}",
                parent=window
            )
            window.destroy()
            return

        def format_timestamp(value):
            if not value:
                return "—"
            try:
                return value.replace("T", " ").split(".")[0].replace("+00:00", " UTC")
            except AttributeError:
                return str(value)

        def refresh_records(*_):
            query = search_var.get().strip().lower()
            selected_action = action_var.get()
            selected_submission = submitted_var.get()
            for row in tree.get_children():
                tree.delete(row)

            visible_count = 0
            for index, record in enumerate(records):
                action = str(record.get("action") or "pending").lower()
                submitted = record.get("submitted") is True
                searchable = " ".join(str(record.get(key) or "") for key in (
                    "id", "description", "predicted_category", "selected_category", "action"
                )).lower()

                if query and query not in searchable:
                    continue
                if selected_action != "All Actions" and action != selected_action:
                    continue
                if selected_submission == "Submitted" and not submitted:
                    continue
                if selected_submission == "Not Submitted" and submitted:
                    continue

                confidence = record.get("confidence")
                confidence_text = f"{float(confidence):.2f}%" if isinstance(confidence, (int, float)) else "—"
                values = (
                    format_timestamp(record.get("timestamp")),
                    str(record.get("description") or "—"),
                    str(record.get("predicted_category") or "—"),
                    confidence_text,
                    str(record.get("selected_category") or "—"),
                    action.title(),
                    "Yes" if submitted else "No"
                )
                tree.insert("", "end", iid=f"history_{index}", values=values, tags=(action,))
                visible_count += 1

            count_label.config(text=f"{visible_count} of {len(records)} records")

        tree.tag_configure("accepted", foreground="#16805D")
        tree.tag_configure("changed", foreground="#7656C8")
        tree.tag_configure("ignored", foreground="#B7791F")
        tree.tag_configure("pending", foreground="#64748B")
        search_var.trace_add("write", refresh_records)
        action_filter.bind("<<ComboboxSelected>>", refresh_records)
        submitted_filter.bind("<<ComboboxSelected>>", refresh_records)
        refresh_records()

        def show_selected_details(_event=None):
            selection = tree.selection()
            if not selection:
                return
            item_index = int(selection[0].replace("history_", ""))
            record = records[item_index]
            details = tk.Toplevel(window)
            details.title("AI Prediction Details")
            details.geometry("620x440")
            details.configure(bg="#FBFDFF")
            details.transient(window)

            tk.Label(
                details, text="Prediction Details", font=(self.font_family, 15, "bold"),
                fg="#163A52", bg="#FBFDFF"
            ).pack(anchor="w", padx=18, pady=(16, 10))

            detail_text = tk.Text(
                details, wrap="word", font=(self.font_family, 10), height=17,
                padx=12, pady=10, relief="solid", bd=1
            )
            detail_text.pack(fill="both", expand=True, padx=18, pady=(0, 12))
            detail_lines = [
                f"Prediction ID: {record.get('id', '—')}",
                f"Timestamp: {format_timestamp(record.get('timestamp'))}",
                f"Predicted Category: {record.get('predicted_category', '—')}",
                f"Confidence: {record.get('confidence', '—')}",
                f"Selected Category: {record.get('selected_category') or '—'}",
                f"User Action: {str(record.get('action') or 'pending').title()}",
                f"Submitted: {'Yes' if record.get('submitted') is True else 'No'}",
                "",
                "Complaint Description:",
                str(record.get('description') or '—')
            ]
            detail_text.insert("1.0", "\n".join(detail_lines))
            detail_text.config(state="disabled")
            tk.Button(
                details, text="Close", command=details.destroy,
                bg="#163A52", fg="white", font=(self.font_family, 9, "bold"),
                padx=20, pady=6, relief="flat"
            ).pack(pady=(0, 14))

        tree.bind("<Double-1>", show_selected_details)

        footer = tk.Frame(window, bg="#EAF0F6")
        footer.pack(fill="x", padx=20, pady=(0, 14))
        tk.Button(
            footer, text="Refresh", command=lambda: self._refresh_ai_history_window(records, refresh_records),
            bg="#2867A5", fg="white", font=(self.font_family, 9, "bold"),
            padx=18, pady=7, relief="flat"
        ).pack(side="left")
        tk.Button(
            footer, text="Close", command=window.destroy,
            bg="#163A52", fg="white", font=(self.font_family, 9, "bold"),
            padx=18, pady=7, relief="flat"
        ).pack(side="right")

    def _refresh_ai_history_window(self, records, refresh_callback):
        """Reload records for an already-open AI history window."""
        if self.prediction_history is None:
            return
        try:
            latest_records = self.prediction_history.get_records()
            records[:] = latest_records
            refresh_callback()
            self.update_dashboard()
        except Exception as error:
            messagebox.showerror(
                "Refresh Failed",
                f"Could not refresh AI prediction history.\n\n{error}",
                parent=self.root
            )

    def view_analytics(self):
        report_text = self.report_manager.generate_report_text()

        window = tk.Toplevel(self.root)

        window.title(
            "Jonoshomadhan | Analytics Report"
        )

        window.geometry("820x720")
        window.configure(bg="#EAF0F6")
        window.transient(self.root)

        tk.Label(
            window,
            text="Service Request Analytics",
            font=(self.font_family, 18, "bold"),
            fg="#163A52",
            bg="#EAF0F6"
        ).pack(pady=15)

        text_frame = tk.Frame(window)

        text_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        scrollbar = ttk.Scrollbar(text_frame)

        scrollbar.pack(
            side="right",
            fill="y"
        )

        report_display = tk.Text(
            text_frame,
            font=("Consolas", 10),
            wrap="word",
            yscrollcommand=scrollbar.set,
            padx=15,
            pady=15
        )

        report_display.insert(
            "1.0",
            report_text
        )

        report_display.config(
            state="disabled"
        )

        report_display.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.config(
            command=report_display.yview
        )

        tk.Button(
            window,
            text="Close",
            command=window.destroy,
            bg="#163A52",
            fg="white",
            font=(self.font_family, 10, "bold"),
            padx=25,
            pady=7
        ).pack(pady=12)


    def export_csv(self):
        file_path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Export Service Requests",
            defaultextension=".csv",
            filetypes=[
                ("CSV Files", "*.csv"),
                ("All Files", "*.*")
            ],
            initialfile="jonoshomadhan_report.csv"
        )

        if not file_path:
            return

        success, result = self.report_manager.export_issues_csv(
            file_path
        )

        if success:
            messagebox.showinfo(
                "Export Successful",
                f"Service requests exported successfully.\n\n"
                f"File: {result}",
                parent=self.root
            )

        else:
            messagebox.showerror(
                "Export Failed",
                f"Could not export the CSV file.\n\n{result}",
                parent=self.root
            )


def launch_app(issue_manager):
    root = tk.Tk()

    JonoshomadhanApp(
        root,
        issue_manager
    )

    root.mainloop()