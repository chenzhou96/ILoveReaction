import os
import sys
import tkinter as tk
from tkinter import ttk

import chemical_config


class ChemicalReactionGUI:
    STORAGE_UNITS = ["g/mL", "mg/mL", "ug/mL", "ng/mL", "pg/mL", "M", "mM", "uM", "nM", "pM"]
    VOLUME_UNITS = ["L", "mL", "uL", "nL", "pL"]
    MW_UNITS = ["Da", "kDa"]
    MAX_SECONDARIES = 3

    COLORS = {
        "bg": "#EEF3FB",
        "surface": "#FFFFFF",
        "surface_soft": "#F8FBFF",
        "border": "#D9E3F0",
        "text": "#142033",
        "muted": "#667085",
        "primary": "#2F6FED",
        "primary_hover": "#255DD0",
        "metric_bg": "#F8FBFF",
        "header_bg": "#F4F7FC",
        "error_fg": "#B42318",
        "success_bg": "#ECFDF3",
        "success_fg": "#067647",
        "warning_bg": "#FFF7ED",
        "warning_fg": "#C2410C",
        "info_bg": "#F5F8FF",
        "main_red": "#D92D20",
    }

    def __init__(self, root):
        self.root = root
        self.root.title("我爱投反应 V1.2")
        self.root.geometry("1280x720")
        self.root.minsize(1280, 720)

        self.set_window_icon()
        self.configure_styles()
        self.setup_variables()
        self.create_layout()
        self.reset_output_views()
        self.set_status("请在左侧填写参数，再点击“运行计算”。", level="info")
        self.root.bind("<Return>", self.on_enter_run)

    def on_enter_run(self, event=None):
        self.run_calculation()
        return "break"

    def set_window_icon(self):
        def resource_path(relative_path: str) -> str:
            try:
                base_path = sys._MEIPASS
            except Exception:
                base_path = os.path.abspath(".")
            return os.path.join(base_path, relative_path)

        icon_path = resource_path("icon.ico")
        try:
            self.root.iconbitmap(icon_path)
        except Exception:
            try:
                img = tk.PhotoImage(file=icon_path)
                self.root.tk.call("wm", "iconphoto", self.root._w, img)
            except Exception:
                pass

    def configure_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass

        self.root.configure(bg=self.COLORS["bg"])

        style.configure("App.TFrame", background=self.COLORS["bg"])
        style.configure("Surface.TFrame", background=self.COLORS["surface"])
        style.configure("Toolbar.TFrame", background=self.COLORS["bg"])
        style.configure(
            "Card.TLabelframe",
            background=self.COLORS["surface"],
            borderwidth=1,
            relief="solid",
            bordercolor=self.COLORS["border"],
        )
        style.configure(
            "Card.TLabelframe.Label",
            background=self.COLORS["surface"],
            foreground=self.COLORS["text"],
            font=("Microsoft YaHei UI", 8, "bold"),
        )
        style.configure(
            "MainCard.TLabelframe",
            background=self.COLORS["surface"],
            borderwidth=1,
            relief="solid",
            bordercolor=self.COLORS["border"],
        )
        style.configure(
            "MainCard.TLabelframe.Label",
            background=self.COLORS["surface"],
            foreground=self.COLORS["main_red"],
            font=("Microsoft YaHei UI", 8, "bold"),
        )
        style.configure("Title.TLabel", background=self.COLORS["bg"], foreground=self.COLORS["text"], font=("Microsoft YaHei UI", 18, "bold"))
        style.configure("Subtitle.TLabel", background=self.COLORS["bg"], foreground=self.COLORS["muted"], font=("Microsoft YaHei UI", 8))
        style.configure("Field.TLabel", background=self.COLORS["surface"], foreground=self.COLORS["text"], font=("Microsoft YaHei UI", 8))
        style.configure("Hint.TLabel", background=self.COLORS["surface"], foreground=self.COLORS["muted"], font=("Microsoft YaHei UI", 7))
        style.configure("SectionTitle.TLabel", background=self.COLORS["surface"], foreground=self.COLORS["text"], font=("Microsoft YaHei UI", 9, "bold"))
        style.configure("Muted.TLabel", background=self.COLORS["surface"], foreground=self.COLORS["muted"], font=("Microsoft YaHei UI", 7))
        style.configure(
            "Accent.TButton",
            padding=(10, 6),
            background=self.COLORS["primary"],
            foreground="#FFFFFF",
            font=("Microsoft YaHei UI", 8, "bold"),
            borderwidth=0,
            relief="flat",
        )
        style.map("Accent.TButton", background=[("active", self.COLORS["primary_hover"]), ("pressed", self.COLORS["primary_hover"])])
        style.configure(
            "Secondary.TButton",
            padding=(10, 6),
            background=self.COLORS["surface"],
            foreground=self.COLORS["text"],
            font=("Microsoft YaHei UI", 8),
            borderwidth=1,
            relief="solid",
        )
        style.configure(
            "Small.TButton",
            padding=(6, 2),
            background=self.COLORS["surface_soft"],
            foreground=self.COLORS["text"],
            font=("Microsoft YaHei UI", 7),
            borderwidth=1,
            relief="solid",
        )
        style.configure("Compact.TRadiobutton", background=self.COLORS["surface"], foreground=self.COLORS["text"], font=("Microsoft YaHei UI", 8))
        style.configure("TEntry", padding=2)
        style.configure("TCombobox", padding=1)
        style.configure("Treeview", font=("Microsoft YaHei UI", 8), rowheight=22, borderwidth=1, relief="solid")
        style.configure("Treeview.Heading", font=("Microsoft YaHei UI", 8, "bold"), background=self.COLORS["header_bg"], foreground=self.COLORS["text"], relief="flat")

    def setup_variables(self):
        self.main_vars = self.create_chemical_var_group("主底物", storage_unit="mg/mL", final_unit="mg/mL", ratio="1", enabled=True, main=True)
        self.secondary_vars = [
            self.create_chemical_var_group(f"副底物{i+1}", storage_unit="mg/mL", final_unit="mg/mL", ratio="", enabled=(i == 0), main=False)
            for i in range(self.MAX_SECONDARIES)
        ]

        self.reaction_volume = tk.StringVar(value="")
        self.reaction_volume_unit = tk.StringVar(value="uL")
        self.ration_type = tk.BooleanVar(value=True)

        self.status_text = tk.StringVar(value="")
        self.error_text = tk.StringVar(value="就绪")
        self.metric_total_volume = tk.StringVar(value="--")
        self.metric_stock_volume = tk.StringVar(value="--")
        self.metric_diluent_volume = tk.StringVar(value="--")
        self.metric_substrate_count = tk.StringVar(value="--")
        self.summary_rows = []

    def create_chemical_var_group(self, default_name, storage_unit, final_unit, ratio, enabled, main=False):
        return {
            "enabled": tk.BooleanVar(value=enabled),
            "name": tk.StringVar(value=default_name),
            "mw": tk.StringVar(value=""),
            "mw_unit": tk.StringVar(value="kDa" if main else "Da"),
            "storage_conc": tk.StringVar(value=""),
            "storage_unit": tk.StringVar(value=storage_unit),
            "final_conc": tk.StringVar(value=""),
            "final_unit": tk.StringVar(value=final_unit),
            "reaction_ratio": tk.StringVar(value=ratio),
            "storage_volume": tk.StringVar(value=""),
            "storage_volume_unit": tk.StringVar(value="uL"),
            "widgets": [],
            "status_label": None,
            "toggle_button": None,
            "allow_disable": not main,
        }

    def create_layout(self):
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        app = ttk.Frame(self.root, style="App.TFrame", padding=(10, 8, 10, 8))
        app.grid(row=0, column=0, sticky="nsew")
        app.grid_rowconfigure(1, weight=1)
        app.grid_columnconfigure(0, weight=3, minsize=560)
        app.grid_columnconfigure(1, weight=3, minsize=660)

        self.create_header(app)
        self.create_input_panel(app)
        self.create_result_panel(app)

    def create_header(self, parent):
        header = ttk.Frame(parent, style="Toolbar.TFrame")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 6))
        header.grid_columnconfigure(0, weight=1)

        ttk.Label(header, text="投料计算工作台", style="Title.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(header, text="Reaction Calculator for XWJ, GCY, LH, LSZ and ChemAnal", style="Subtitle.TLabel").grid(row=1, column=0, sticky="w", pady=(2, 0))

        actions = ttk.Frame(header, style="Toolbar.TFrame")
        actions.grid(row=0, column=1, rowspan=2, sticky="e")
        ttk.Button(actions, text="运行计算", style="Accent.TButton", command=self.run_calculation).pack(side=tk.LEFT, padx=(0, 4))
        ttk.Button(actions, text="复制结果", style="Secondary.TButton", command=self.copy_result).pack(side=tk.LEFT, padx=(0, 4))
        ttk.Button(actions, text="重置", style="Secondary.TButton", command=self.clear_all).pack(side=tk.LEFT)

    def create_input_panel(self, parent):
        shell = tk.Frame(parent, bg=self.COLORS["surface"], highlightbackground=self.COLORS["border"], highlightthickness=1)
        shell.grid(row=1, column=0, sticky="nsew", padx=(0, 6))
        shell.grid_rowconfigure(0, weight=1)
        shell.grid_columnconfigure(0, weight=1)

        self.input_container = ttk.Frame(shell, style="Surface.TFrame", padding=(8, 8, 8, 8))
        self.input_container.grid(row=0, column=0, sticky="nsew")
        self.input_container.grid_columnconfigure(0, weight=1, uniform="cards")
        self.input_container.grid_columnconfigure(1, weight=1, uniform="cards")

        self.create_reaction_card(self.input_container)
        self.create_chemical_card(self.input_container, self.main_vars, "主底物", 1, 0, main=True)
        self.create_chemical_card(self.input_container, self.secondary_vars[0], "副底物 1", 1, 1, main=False)
        self.create_chemical_card(self.input_container, self.secondary_vars[1], "副底物 2", 2, 0, main=False)
        self.create_chemical_card(self.input_container, self.secondary_vars[2], "副底物 3", 2, 1, main=False)

    def create_reaction_card(self, parent):
        card = ttk.LabelFrame(parent, text="反应设置", style="Card.TLabelframe", padding=(8, 7, 8, 7))
        card.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 6))
        card.grid_columnconfigure(3, weight=1)

        ttk.Label(card, text="目标反应体积", style="Field.TLabel").grid(row=0, column=0, sticky="w", padx=(0, 4), pady=(0, 4))
        volume_box = ttk.Frame(card, style="Surface.TFrame")
        volume_box.grid(row=0, column=1, sticky="w", pady=(0, 4))
        ttk.Entry(volume_box, textvariable=self.reaction_volume, width=8).pack(side=tk.LEFT)
        ttk.Combobox(volume_box, textvariable=self.reaction_volume_unit, values=self.VOLUME_UNITS, width=4, state="readonly").pack(side=tk.LEFT, padx=(2, 0))

        ttk.Label(card, text="投料比类型", style="Field.TLabel").grid(row=0, column=2, sticky="w", padx=(10, 4), pady=(0, 4))
        radio_box = ttk.Frame(card, style="Surface.TFrame")
        radio_box.grid(row=0, column=3, sticky="w", pady=(0, 4))
        ttk.Radiobutton(radio_box, text="摩尔比", style="Compact.TRadiobutton", variable=self.ration_type, value=True).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Radiobutton(radio_box, text="质量比", style="Compact.TRadiobutton", variable=self.ration_type, value=False).pack(side=tk.LEFT)

        ttk.Separator(card, orient="horizontal").grid(row=1, column=0, columnspan=4, sticky="ew", pady=(2, 5))
        ttk.Label(card, text="建议至少填写各底物的母液浓度, 并在总体积、终浓度、母液体积、投料比中提供足够条件", style="Hint.TLabel").grid(row=2, column=0, columnspan=4, sticky="w")

    def create_chemical_card(self, parent, chem_vars, title, row, column, main=False):
        style_name = "MainCard.TLabelframe" if main else "Card.TLabelframe"
        card = ttk.LabelFrame(parent, text=title, style=style_name, padding=(8, 7, 8, 7))
        card.grid(row=row, column=column, sticky="nsew", padx=(0 if column == 0 else 4, 0), pady=(0, 6))
        chem_vars["frame"] = card

        current_row = 0
        if chem_vars["allow_disable"]:
            top = ttk.Frame(card, style="Surface.TFrame")
            top.grid(row=current_row, column=0, sticky="ew", pady=(0, 2))
            top.grid_columnconfigure(0, weight=1)
            status_label = ttk.Label(top, text="状态：已启用", style="Hint.TLabel")
            status_label.grid(row=0, column=0, sticky="w")
            toggle_btn = ttk.Button(top, text="停用", style="Small.TButton", command=lambda cv=chem_vars: self.toggle_secondary_enabled(cv))
            toggle_btn.grid(row=0, column=1, sticky="e")
            chem_vars["status_label"] = status_label
            chem_vars["toggle_button"] = toggle_btn
            current_row += 1

        current_row = self.add_single_field_row(card, chem_vars, current_row, "名称", chem_vars["name"], entry_width=18)
        current_row = self.add_single_field_row(card, chem_vars, current_row, "分子量", chem_vars["mw"], chem_vars["mw_unit"], self.MW_UNITS, entry_width=8, combo_width=5)
        current_row = self.add_single_field_row(card, chem_vars, current_row, "母液浓度", chem_vars["storage_conc"], chem_vars["storage_unit"], self.STORAGE_UNITS, entry_width=8, combo_width=6)
        current_row = self.add_single_field_row(card, chem_vars, current_row, "反应浓度", chem_vars["final_conc"], chem_vars["final_unit"], self.STORAGE_UNITS, entry_width=8, combo_width=6)
        current_row = self.add_single_field_row(card, chem_vars, current_row, "投料比", chem_vars["reaction_ratio"], entry_width=8)
        current_row = self.add_single_field_row(card, chem_vars, current_row, "母液体积", chem_vars["storage_volume"], chem_vars["storage_volume_unit"], self.VOLUME_UNITS, entry_width=8, combo_width=4)

        ttk.Label(card, text="可只填部分条件, 系统会自动求解未知变量", style="Hint.TLabel").grid(row=current_row, column=0, sticky="w", pady=(3, 0))
        self.apply_chemical_enabled_state(chem_vars)

    def add_single_field_row(self, parent, chem_vars, row, label, var, unit_var=None, unit_values=None, entry_width=8, combo_width=6):
        line = ttk.Frame(parent, style="Surface.TFrame")
        line.grid(row=row, column=0, sticky="w", pady=2)
        ttk.Label(line, text=label, style="Field.TLabel", width=10).pack(side=tk.LEFT)
        entry = ttk.Entry(line, textvariable=var, width=entry_width)
        entry.pack(side=tk.LEFT)
        chem_vars["widgets"].append(entry)
        if unit_var is not None and unit_values is not None:
            combo = ttk.Combobox(line, textvariable=unit_var, values=unit_values, width=combo_width, state="readonly")
            combo.pack(side=tk.LEFT, padx=(2, 0))
            chem_vars["widgets"].append(combo)
        return row + 1

    def toggle_secondary_enabled(self, chem_vars):
        chem_vars["enabled"].set(not chem_vars["enabled"].get())
        self.apply_chemical_enabled_state(chem_vars)

    def apply_chemical_enabled_state(self, chem_vars):
        enabled = chem_vars["enabled"].get() if chem_vars["allow_disable"] else True
        for widget in chem_vars["widgets"]:
            try:
                if isinstance(widget, ttk.Combobox):
                    widget.configure(state="readonly" if enabled else "disabled")
                else:
                    widget.configure(state="normal" if enabled else "disabled")
            except Exception:
                pass
        if chem_vars.get("status_label") is not None:
            status_text = f"状态：{'已启用' if enabled else '未启用'}"
            status_color = self.COLORS["success_fg"] if enabled else self.COLORS["muted"]
            chem_vars["status_label"].configure(text=status_text, foreground=status_color)
        if chem_vars.get("toggle_button") is not None:
            chem_vars["toggle_button"].configure(text="停用" if enabled else "启用")

    def create_result_panel(self, parent):
        right = ttk.Frame(parent, style="App.TFrame")
        right.grid(row=1, column=1, sticky="nsew")
        right.grid_rowconfigure(2, weight=1)
        right.grid_columnconfigure(0, weight=1)

        self.status_label = tk.Label(
            right,
            textvariable=self.status_text,
            anchor="w",
            justify="left",
            padx=8,
            pady=7,
            bg=self.COLORS["info_bg"],
            fg=self.COLORS["text"],
            font=("Microsoft YaHei UI", 8),
            relief="solid",
            bd=1,
            highlightbackground=self.COLORS["border"],
        )
        self.status_label.grid(row=0, column=0, sticky="ew", pady=(0, 6))

        metrics = tk.Frame(right, bg=self.COLORS["bg"])
        metrics.grid(row=1, column=0, sticky="ew", pady=(0, 6))
        metrics.grid_columnconfigure(0, weight=1)
        metrics.grid_columnconfigure(1, weight=1)

        self.create_metric_card(metrics, "最终反应体积", self.metric_total_volume, 0, 0)
        self.create_metric_card(metrics, "母液总体积", self.metric_stock_volume, 0, 1)
        self.create_metric_card(metrics, "补加溶剂体积", self.metric_diluent_volume, 1, 0)
        self.create_metric_card(metrics, "启用底物数量", self.metric_substrate_count, 1, 1)

        shell = tk.Frame(right, bg=self.COLORS["surface"], highlightbackground=self.COLORS["border"], highlightthickness=1)
        shell.grid(row=2, column=0, sticky="nsew")
        shell.grid_rowconfigure(1, weight=1)
        shell.grid_columnconfigure(0, weight=1)

        header = ttk.Frame(shell, style="Surface.TFrame", padding=(8, 8, 8, 4))
        header.grid(row=0, column=0, sticky="ew")
        ttk.Label(header, text="结果输出区", style="SectionTitle.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(header, text="", style="Hint.TLabel").grid(row=1, column=0, sticky="w", pady=(2, 0))

        table_frame = ttk.Frame(shell, style="Surface.TFrame", padding=(8, 0, 8, 6))
        table_frame.grid(row=1, column=0, sticky="nsew")
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        columns = ("role", "name", "stock", "final", "volume", "volume_pct", "ratio")
        self.result_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=14)
        headers = {
            "role": "类别",
            "name": "名称",
            "stock": "母液浓度",
            "final": "终浓度",
            "volume": "取样体积",
            "volume_pct": "母液体积占比",
            "ratio": "投料比",
        }
        widths = {"role": 90, "name": 90, "stock": 90, "final": 90, "volume": 90, "volume_pct": 90, "ratio": 90}
        anchors = {"role": "center", "name": "center", "stock": "center", "final": "center", "volume": "center", "volume_pct": "center", "ratio": "center"}
        for col in columns:
            self.result_tree.heading(col, text=headers[col])
            self.result_tree.column(col, width=widths[col], minwidth=60, anchor=anchors[col], stretch=True)

        yscroll = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.result_tree.yview)
        xscroll = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.result_tree.xview)
        self.result_tree.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
        self.result_tree.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll.grid(row=1, column=0, sticky="ew")

        error_frame = ttk.Frame(right, style="App.TFrame")
        error_frame.grid(row=3, column=0, sticky="ew", pady=(5, 0))
        self.error_label = tk.Label(
            error_frame,
            textvariable=self.error_text,
            anchor="w",
            justify="left",
            bg=self.COLORS["bg"],
            fg=self.COLORS["success_fg"],
            font=("Microsoft YaHei UI", 8),
        )
        self.error_label.pack(fill="x")

    def set_error_state(self, message=None):
        has_error = bool(message)
        self.error_text.set(message if has_error else "就绪")
        if hasattr(self, "error_label"):
            self.error_label.configure(fg=self.COLORS["error_fg"] if has_error else self.COLORS["success_fg"])

    def create_metric_card(self, parent, title, variable, row, column):
        card = tk.Frame(parent, bg=self.COLORS["metric_bg"], highlightbackground=self.COLORS["border"], highlightthickness=1)
        card.grid(row=row, column=column, sticky="nsew", padx=(0 if column == 0 else 5, 0), pady=(0 if row == 0 else 5, 0))
        parent.grid_rowconfigure(row, weight=1)
        parent.grid_columnconfigure(column, weight=1)

        tk.Label(card, text=title, bg=self.COLORS["metric_bg"], fg=self.COLORS["muted"], font=("Microsoft YaHei UI", 7), anchor="w", padx=8, pady=6).grid(row=0, column=0, sticky="ew")
        tk.Label(card, textvariable=variable, bg=self.COLORS["metric_bg"], fg=self.COLORS["text"], font=("Microsoft YaHei UI", 12, "bold"), anchor="w", padx=8, pady=5).grid(row=1, column=0, sticky="ew")
    def parse_float_or_none(self, value, field_name):
        raw = value.strip()
        if not raw:
            return None
        try:
            return float(raw)
        except ValueError as exc:
            raise ValueError(f"{field_name} 必须是数字。") from exc

    def convert_volume_to_ml(self, volume, unit):
        factors = {"L": 1000, "mL": 1, "uL": 0.001, "nL": 0.000001, "pL": 0.000000001}
        return volume * factors.get(unit, 1)

    def convert_mw_to_da(self, mw, unit):
        return mw * 1000 if unit == "kDa" else mw

    def convert_concentration_to_base_unit(self, value, unit):
        if value is None:
            return None
        molar_units = {"M": 1000, "mM": 1, "uM": 0.001, "nM": 0.000001, "pM": 0.000000001}
        mass_units = {"g/mL": 1000, "mg/mL": 1, "ug/mL": 0.001, "ng/mL": 0.000001, "pg/mL": 0.000000001}
        if unit in molar_units:
            return value * molar_units[unit]
        if unit in mass_units:
            return value * mass_units[unit]
        return value

    def get_unit_coefficient(self, unit):
        mass_units = {"g/mL": 3, "mg/mL": 0, "ug/mL": -3, "ng/mL": -6, "pg/mL": -9}
        molar_units = {"M": 6, "mM": 3, "uM": 0, "nM": -3, "pM": -6}
        if unit in mass_units:
            return mass_units[unit]
        if unit in molar_units:
            return molar_units[unit]
        return 0

    def format_number_with_unit(self, value, unit_type="volume"):
        if value is None:
            return "N/A"
        if unit_type == "volume":
            abs_v = abs(value)
            if abs_v >= 1000:
                return f"{value / 1000:.2f} L"
            if abs_v >= 1:
                return f"{value:.2f} mL"
            if abs_v >= 0.001:
                return f"{value * 1000:.2f} uL"
            if abs_v >= 0.000001:
                return f"{value * 1000000:.2f} nL"
            return f"{value * 1000000000:.2f} pL"
        if unit_type == "mass_conc":
            abs_v = abs(value)
            if abs_v >= 1000:
                return f"{value / 1000:.2f} g/mL"
            if abs_v >= 1:
                return f"{value:.2f} mg/mL"
            if abs_v >= 0.001:
                return f"{value * 1000:.2f} ug/mL"
            if abs_v >= 0.000001:
                return f"{value * 1000000:.2f} ng/mL"
            return f"{value * 1000000000:.2f} pg/mL"
        if unit_type == "molar_conc":
            abs_v = abs(value)
            if abs_v >= 1000:
                return f"{value / 1000:.2f} M"
            if abs_v >= 1:
                return f"{value:.2f} mM"
            if abs_v >= 0.001:
                return f"{value * 1000:.2f} uM"
            if abs_v >= 0.000001:
                return f"{value * 1000000:.2f} nM"
            return f"{value * 1000000000:.2f} pM"
        if unit_type == "mw":
            return f"{value / 1000:.2f} kDa" if abs(value) >= 1000 else f"{value:.2f} Da"
        return f"{value:.4f}"

    def format_percent(self, numerator, denominator):
        if numerator is None or denominator is None or denominator <= 0:
            return "N/A"
        return f"{(numerator / denominator) * 100:.2f}%"

    def set_status(self, message, level="info"):
        levels = {
            "info": (self.COLORS["info_bg"], self.COLORS["text"]),
            "success": (self.COLORS["success_bg"], self.COLORS["success_fg"]),
            "warning": (self.COLORS["warning_bg"], self.COLORS["warning_fg"]),
            "error": ("#FEF2F2", self.COLORS["error_fg"]),
        }
        bg, fg = levels.get(level, levels["info"])
        self.status_text.set(message)
        self.status_label.configure(bg=bg, fg=fg)

    def reset_output_views(self):
        self.metric_total_volume.set("--")
        self.metric_stock_volume.set("--")
        self.metric_diluent_volume.set("--")
        self.metric_substrate_count.set("--")
        self.clear_result_tables()

    def clear_result_tables(self):
        if hasattr(self, "result_tree"):
            for item in self.result_tree.get_children():
                self.result_tree.delete(item)
        self.summary_rows = []

    def build_chemical_from_vars(self, chem_vars, field_prefix):
        name = chem_vars["name"].get().strip() or field_prefix
        mw_raw = self.parse_float_or_none(chem_vars["mw"].get(), f"{field_prefix} 分子量")
        mw = self.convert_mw_to_da(mw_raw, chem_vars["mw_unit"].get()) if mw_raw is not None else None

        storage_raw = self.parse_float_or_none(chem_vars["storage_conc"].get(), f"{field_prefix} 母液浓度")
        final_raw = self.parse_float_or_none(chem_vars["final_conc"].get(), f"{field_prefix} 反应浓度")
        ratio = self.parse_float_or_none(chem_vars["reaction_ratio"].get(), f"{field_prefix} 反应投料比")
        volume_raw = self.parse_float_or_none(chem_vars["storage_volume"].get(), f"{field_prefix} 母液体积")

        storage_unit = chem_vars["storage_unit"].get()
        final_unit = chem_vars["final_unit"].get()
        volume_unit = chem_vars["storage_volume_unit"].get()

        storage_molar = storage_mass = None
        if storage_raw is not None:
            converted = self.convert_concentration_to_base_unit(storage_raw, storage_unit)
            if storage_unit.endswith("M"):
                storage_molar = converted
            else:
                storage_mass = converted

        final_molar = final_mass = None
        if final_raw is not None:
            converted = self.convert_concentration_to_base_unit(final_raw, final_unit)
            if final_unit.endswith("M"):
                final_molar = converted
            else:
                final_mass = converted

        storage_volume = self.convert_volume_to_ml(volume_raw, volume_unit) if volume_raw is not None else None

        return chemical_config.Chemical(
            unit_coefficient=self.get_unit_coefficient(storage_unit),
            storage_conc_molar=storage_molar,
            storage_conc_mass=storage_mass,
            name=name,
            molecular_weight=mw,
            storage_conc_volume=storage_volume,
            final_conc_molar=final_molar,
            final_conc_mass=final_mass,
            reaction_ratio=ratio,
        )

    def populate_result_tables(self, reaction, diluent_volume, warning_lines):
        self.clear_result_tables()

        for idx, chem in enumerate(reaction.all_substrates):
            role = "主底物" if idx == 0 else f"副底物{idx}"
            stock_text = self.format_number_with_unit(chem.storage_conc_molar, "molar_conc") if reaction.ration_type else self.format_number_with_unit(chem.storage_conc_mass, "mass_conc")
            final_text = self.format_number_with_unit(chem.final_conc_molar, "molar_conc") if reaction.ration_type else self.format_number_with_unit(chem.final_conc_mass, "mass_conc")
            volume_text = self.format_number_with_unit(chem.storage_conc_volume, "volume")
            volume_pct_text = self.format_percent(chem.storage_conc_volume, reaction.reaction_volume)
            ratio_text = f"{chem.reaction_ratio:.4f}" if chem.reaction_ratio is not None else "N/A"
            self.result_tree.insert("", tk.END, values=(role, chem.name, stock_text, final_text, volume_text, volume_pct_text, ratio_text))

        summary_rows = [
            ("反应体积", self.format_number_with_unit(reaction.reaction_volume, "volume") if reaction.reaction_volume is not None else "N/A"),
            ("投料比类型", "摩尔比" if reaction.ration_type else "质量比"),
            ("已启用副底物", str(len(reaction.secondary_substrates))),
            ("母液总体积", self.format_number_with_unit(reaction.get_total_stock_volume(), "volume")),
            ("补加溶剂体积", self.format_number_with_unit(diluent_volume, "volume") if diluent_volume is not None else "N/A"),
        ]
        if warning_lines:
            summary_rows.append(("系统提示", "；".join(warning_lines)))
        self.summary_rows = summary_rows

        self.metric_total_volume.set(self.format_number_with_unit(reaction.reaction_volume, "volume") if reaction.reaction_volume is not None else "--")
        self.metric_stock_volume.set(self.format_number_with_unit(reaction.get_total_stock_volume(), "volume"))
        self.metric_diluent_volume.set(self.format_number_with_unit(diluent_volume, "volume") if diluent_volume is not None else "--")
        self.metric_substrate_count.set(str(len(reaction.all_substrates)))

    def run_calculation(self):
        try:
            self.set_error_state()
            reaction_volume_raw = self.parse_float_or_none(self.reaction_volume.get(), "反应体积")
            reaction_volume = self.convert_volume_to_ml(reaction_volume_raw, self.reaction_volume_unit.get()) if reaction_volume_raw is not None else None

            main_chemical = self.build_chemical_from_vars(self.main_vars, "主底物")
            secondaries = []
            for idx, chem_vars in enumerate(self.secondary_vars, start=1):
                if chem_vars["enabled"].get():
                    secondaries.append(self.build_chemical_from_vars(chem_vars, f"副底物{idx}"))

            reaction = chemical_config.Reaction(
                ration_type=self.ration_type.get(),
                substrate_main=main_chemical,
                substrates_secondary=secondaries,
                reaction_volume=reaction_volume,
            )

            total_stock = reaction.get_total_stock_volume()
            warning_lines = []
            if reaction.reaction_volume is not None and total_stock > reaction.reaction_volume:
                warning_lines.append("母液总体积超过目标反应体积，系统已自动把反应总体积修正为各母液体积之和。")
                reaction.reaction_volume = total_stock
                for chem in reaction.all_substrates:
                    if reaction.ration_type and chem.storage_conc_molar is not None and chem.storage_conc_volume is not None:
                        chem.final_conc_molar = chem.storage_conc_molar * chem.storage_conc_volume / reaction.reaction_volume
                    if (not reaction.ration_type) and chem.storage_conc_mass is not None and chem.storage_conc_volume is not None:
                        chem.final_conc_mass = chem.storage_conc_mass * chem.storage_conc_volume / reaction.reaction_volume
                    chem.output_test()

            diluent_volume = None
            if reaction.reaction_volume is not None:
                diluent_volume = max(reaction.reaction_volume - reaction.get_total_stock_volume(), 0.0)

            self.populate_result_tables(reaction, diluent_volume, warning_lines)
            self.set_error_state()
            if warning_lines:
                self.set_status(warning_lines[0], level="warning")
            else:
                self.set_status("计算完成。右侧表格已更新。", level="success")

        except Exception as exc:
            self.set_error_state(f"计算错误: {exc}")
            self.reset_output_views()
            self.set_status("计算失败，请检查输入条件。", level="error")

    def copy_result(self):
        summary_rows = list(getattr(self, "summary_rows", []))
        result_rows = [self.result_tree.item(i)["values"] for i in self.result_tree.get_children()]

        lines = []
        if summary_rows:
            lines.append("反应汇总")
            lines.append("=" * 28)
            for key, value in summary_rows:
                lines.append(f"{key}: {value}")
            lines.append("")

        if result_rows:
            headers = ["类别", "名称", "母液浓度", "终浓度", "取样体积", "母液体积占比", "投料比"]
            widths = [max(len(str(h)), max((len(str(r[idx])) for r in result_rows), default=0)) for idx, h in enumerate(headers)]
            lines.append("底物结果")
            lines.append("=" * 28)
            header_line = " | ".join(f"{headers[i]:<{widths[i]}}" for i in range(len(headers)))
            lines.append(header_line)
            lines.append("-" * len(header_line))
            for row in result_rows:
                lines.append(" | ".join(f"{str(row[i]):<{widths[i]}}" for i in range(len(headers))))

        text = "\n".join(lines).strip()
        if not text:
            self.set_status("当前没有可复制的结果。", level="warning")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.root.update()
        self.set_status("结果已复制到剪贴板。", level="success")

    def clear_all(self):
        self.main_vars["name"].set("主底物")
        self.main_vars["mw"].set("")
        self.main_vars["mw_unit"].set("kDa")
        self.main_vars["storage_conc"].set("")
        self.main_vars["storage_unit"].set("mg/mL")
        self.main_vars["final_conc"].set("")
        self.main_vars["final_unit"].set("mg/mL")
        self.main_vars["reaction_ratio"].set("1")
        self.main_vars["storage_volume"].set("")
        self.main_vars["storage_volume_unit"].set("uL")

        for idx, chem_vars in enumerate(self.secondary_vars, start=1):
            chem_vars["enabled"].set(idx == 1)
            chem_vars["name"].set(f"副底物{idx}")
            chem_vars["mw"].set("")
            chem_vars["mw_unit"].set("Da")
            chem_vars["storage_conc"].set("")
            chem_vars["storage_unit"].set("mg/mL")
            chem_vars["final_conc"].set("")
            chem_vars["final_unit"].set("mg/mL")
            chem_vars["reaction_ratio"].set("")
            chem_vars["storage_volume"].set("")
            chem_vars["storage_volume_unit"].set("uL")
            self.apply_chemical_enabled_state(chem_vars)

        self.reaction_volume.set("")
        self.reaction_volume_unit.set("uL")
        self.ration_type.set(True)
        self.set_error_state()
        self.reset_output_views()
        self.set_status("界面已重置。", level="info")


def main():
    root = tk.Tk()
    ChemicalReactionGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
