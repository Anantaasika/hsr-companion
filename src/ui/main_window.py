import datetime
from PySide6.QtCore import QTimer, QUrl, Qt, QDate
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, 
    QFrame, QLabel, QPushButton, QStackedWidget, 
    QComboBox, QGridLayout, QFormLayout, QSpinBox, 
    QCheckBox, QSlider, QLineEdit, QSplitter, QSizePolicy
)
from PySide6.QtWebEngineWidgets import QWebEngineView

from src.modules.time_tracker import TimeTracker
from src.modules.rng import AntigravityRNG
from src.modules.planner import ResourcePlanner

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("HSR Companion Dashboard")
        self.resize(1100, 750)

        # Initialize core logic modules
        self.time_tracker = TimeTracker("Asia")
        self.rng = AntigravityRNG()
        self.planner = ResourcePlanner()

        # Build UI layout
        self.setup_ui()

        # Setup 1-second QTimer for live updating countdowns
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_timers)
        self.timer.start(1000)

        # Trigger initial calculations
        self.update_timers()
        self.recalculate_rng()
        self.update_planner_results()

    def setup_ui(self):
        """Sets up the main sidebar navigation and page stack layouts."""
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ----------------- SIDEBAR -----------------
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)

        sidebar_title = QLabel("HSR COMPANION")
        sidebar_title.setObjectName("sidebar_title")
        sidebar_title.setAlignment(Qt.AlignCenter)
        sidebar_layout.addWidget(sidebar_title)

        # Nav Buttons
        self.btn_dashboard = QPushButton("  Dashboard")
        self.btn_dashboard.setCheckable(True)
        self.btn_dashboard.setChecked(True)
        self.btn_dashboard.setProperty("class", "nav_button")
        self.btn_dashboard.clicked.connect(lambda: self.switch_page(0))

        self.btn_map = QPushButton("  Interactive Map")
        self.btn_map.setCheckable(True)
        self.btn_map.setProperty("class", "nav_button")
        self.btn_map.clicked.connect(lambda: self.switch_page(1))

        self.btn_planner = QPushButton("  Resource Planner")
        self.btn_planner.setCheckable(True)
        self.btn_planner.setProperty("class", "nav_button")
        self.btn_planner.clicked.connect(lambda: self.switch_page(2))

        # Nav button grouping for mutual exclusion
        self.nav_buttons = [self.btn_dashboard, self.btn_map, self.btn_planner]

        sidebar_layout.addWidget(self.btn_dashboard)
        sidebar_layout.addWidget(self.btn_map)
        sidebar_layout.addWidget(self.btn_planner)
        sidebar_layout.addStretch()

        main_layout.addWidget(sidebar)

        # ----------------- MAIN PAGES STACK -----------------
        self.page_stack = QStackedWidget()
        
        # Setup page layouts
        self.setup_dashboard_page()
        self.setup_map_page()
        self.setup_planner_page()

        main_layout.addWidget(self.page_stack)

    def switch_page(self, index: int):
        """Switches display page and toggles sidebar buttons."""
        self.page_stack.setCurrentIndex(index)
        for i, btn in enumerate(self.nav_buttons):
            btn.setChecked(i == index)

    # =========================================================================
    # PAGE 1: DASHBOARD (TIME TRACKER + ANTIGRAVITY RNG)
    # =========================================================================
    def setup_dashboard_page(self):
        page = QWidget()
        layout = QHBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        # Splitter to allow adjusting width of Timer vs RNG modules
        splitter = QSplitter(Qt.Horizontal)

        # ----------- LEFT PANEL: TIME TRACKER -----------
        tt_card = QFrame()
        tt_card.setObjectName("time_tracker_panel")
        tt_card.setProperty("class", "dashboard_card")
        tt_layout = QVBoxLayout(tt_card)
        tt_layout.setSpacing(15)

        # Header Row
        header_layout = QHBoxLayout()
        tt_title = QLabel("Time Tracker")
        tt_title.setProperty("class", "card_title")
        header_layout.addWidget(tt_title)

        # Server Selector ComboBox
        self.server_combo = QComboBox()
        self.server_combo.addItems(["Asia", "America", "Europe"])
        self.server_combo.currentTextChanged.connect(self.on_server_changed)
        header_layout.addWidget(self.server_combo)
        tt_layout.addLayout(header_layout)

        # Resets Countdown Grid
        resets_layout = QGridLayout()
        resets_layout.setSpacing(15)

        self.lbl_daily_val = QLabel("--:--:--")
        self.lbl_daily_val.setProperty("class", "timer_value")
        lbl_daily_desc = QLabel("Daily Reset")
        lbl_daily_desc.setProperty("class", "timer_label")
        
        self.lbl_weekly_val = QLabel("--d --:--:--")
        self.lbl_weekly_val.setProperty("class", "timer_value")
        lbl_weekly_desc = QLabel("Weekly Reset")
        lbl_weekly_desc.setProperty("class", "timer_label")

        self.lbl_patch_val = QLabel("--d --:--:--")
        self.lbl_patch_val.setProperty("class", "timer_value")
        self.lbl_patch_desc = QLabel("Patch Countdown")
        self.lbl_patch_desc.setProperty("class", "timer_label")

        resets_layout.addWidget(self.lbl_daily_val, 0, 0)
        resets_layout.addWidget(lbl_daily_desc, 1, 0)
        resets_layout.addWidget(self.lbl_weekly_val, 0, 1)
        resets_layout.addWidget(lbl_weekly_desc, 1, 1)
        resets_layout.addWidget(self.lbl_patch_val, 0, 2)
        resets_layout.addWidget(self.lbl_patch_desc, 1, 2)

        tt_layout.addLayout(resets_layout)

        # Separator line
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("background-color: rgba(255, 255, 255, 0.08);")
        tt_layout.addWidget(line)

        # Active Rotations Header
        rotations_header = QLabel("Active End-Game Rotations")
        rotations_header.setProperty("class", "card_title")
        tt_layout.addWidget(rotations_header)

        # Rotations lists container
        self.rotations_container = QVBoxLayout()
        self.rotation_cards = []
        tt_layout.addLayout(self.rotations_container)
        tt_layout.addStretch()

        splitter.addWidget(tt_card)

        # ----------- RIGHT PANEL: ANTIGRAVITY RNG -----------
        rng_card = QFrame()
        rng_card.setProperty("class", "dashboard_card")
        rng_layout = QVBoxLayout(rng_card)
        rng_layout.setSpacing(15)

        rng_title = QLabel("Antigravity RNG Daily Explorer")
        rng_title.setProperty("class", "card_title")
        rng_layout.addWidget(rng_title)

        # Result Panel: Today's Commission Zone
        self.zone_card = QFrame()
        self.zone_card.setStyleSheet("background-color: rgba(0, 229, 255, 0.05); border-radius: 8px; border: 1px solid rgba(0, 229, 255, 0.15);")
        self.zone_card_layout = QVBoxLayout(self.zone_card)
        self.zone_card_layout.setContentsMargins(15, 15, 15, 15)
        
        lbl_zone_header = QLabel("TODAY'S COMMISSION AREA:")
        lbl_zone_header.setStyleSheet("color: rgba(255, 255, 255, 0.5); font-size: 11px; font-weight: bold;")
        self.lbl_zone_val = QLabel("Loading Area...")
        self.lbl_zone_val.setStyleSheet("color: #00e5ff; font-size: 18px; font-weight: bold;")
        self.lbl_world_val = QLabel("Loading World...")
        self.lbl_world_val.setStyleSheet("color: #ffd54f; font-size: 14px; font-weight: 500;")

        self.zone_card_layout.addWidget(lbl_zone_header)
        self.zone_card_layout.addWidget(self.lbl_zone_val)
        self.zone_card_layout.addWidget(self.lbl_world_val)
        rng_layout.addWidget(self.zone_card)

        # Result Panel: Daily Geohash Coordinates
        coords_layout = QVBoxLayout()
        lbl_coords_header = QLabel("Computed Geohash Coordinates:")
        lbl_coords_header.setStyleSheet("color: rgba(255, 255, 255, 0.4); font-size: 11px;")
        self.lbl_coords_val = QLabel("0.000000 0.000000")
        self.lbl_coords_val.setStyleSheet("color: #e2e8f0; font-family: monospace; font-size: 14px; font-weight: bold;")
        coords_layout.addWidget(lbl_coords_header)
        coords_layout.addWidget(self.lbl_coords_val)
        rng_layout.addLayout(coords_layout)

        # Geohash parameters input form
        param_frame = QFrame()
        param_frame.setStyleSheet("background-color: rgba(255,255,255,0.02); border-radius: 6px; padding: 10px;")
        param_layout = QFormLayout(param_frame)
        param_layout.setSpacing(10)

        self.inp_lat = QLineEdit("31.1687")
        self.inp_lat.setPlaceholderText("Latitude")
        
        self.inp_lon = QLineEdit("121.3975")
        self.inp_lon.setPlaceholderText("Longitude")

        # Date Selector
        self.inp_date = QDateEdit_Custom()
        self.inp_date.setDate(QDate.currentDate())
        
        param_layout.addRow("Latitude:", self.inp_lat)
        param_layout.addRow("Longitude:", self.inp_lon)
        param_layout.addRow("Calculation Date:", self.inp_date)

        rng_layout.addWidget(param_frame)

        # Recalculate Button
        btn_calc = QPushButton("Re-calculate Zone")
        btn_calc.setProperty("class", "primary_button")
        btn_calc.clicked.connect(self.recalculate_rng)
        rng_layout.addWidget(btn_calc)
        
        rng_layout.addStretch()
        
        splitter.addWidget(rng_card)
        
        layout.addWidget(splitter)
        self.page_stack.addWidget(page)

    # =========================================================================
    # PAGE 2: INTERACTIVE MAP OVERLAY
    # =========================================================================
    def setup_map_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Navigation Bar at the top of the map
        nav_bar = QFrame()
        nav_bar.setStyleSheet("background-color: #12131a; border-bottom: 1px solid rgba(255,255,255,0.06); padding: 8px;")
        nav_layout = QHBoxLayout(nav_bar)
        nav_layout.setContentsMargins(10, 0, 10, 0)
        nav_layout.setSpacing(10)

        btn_back = QPushButton("◀")
        btn_back.setStyleSheet("background-color: transparent; border: none; color: #94a3b8; font-size: 16px; min-width: 30px;")
        
        btn_forward = QPushButton("▶")
        btn_forward.setStyleSheet("background-color: transparent; border: none; color: #94a3b8; font-size: 16px; min-width: 30px;")
        
        btn_reload = QPushButton("⟳")
        btn_reload.setStyleSheet("background-color: transparent; border: none; color: #94a3b8; font-size: 18px; min-width: 30px;")
        
        btn_home = QPushButton("🏠 Reset")
        btn_home.setStyleSheet("background-color: rgba(255,255,255,0.05); color: #f8fafc; border: 1px solid rgba(255,255,255,0.1); border-radius: 4px; padding: 4px 8px; font-size: 12px;")

        self.lbl_map_status = QLabel("Loading Interactive Map...")
        self.lbl_map_status.setStyleSheet("color: #64748b; font-size: 12px;")

        nav_layout.addWidget(btn_back)
        nav_layout.addWidget(btn_forward)
        nav_layout.addWidget(btn_reload)
        nav_layout.addWidget(btn_home)
        nav_layout.addWidget(self.lbl_map_status)
        nav_layout.addStretch()
        
        layout.addWidget(nav_bar, 0)

        # QWebEngineView for Web Content
        self.webview = QWebEngineView()
        self.webview.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.webview.setUrl(QUrl("https://act.hoyolab.com/sr/app/interactive-map/index.html"))
        
        # Connect navigation signals
        btn_back.clicked.connect(self.webview.back)
        btn_forward.clicked.connect(self.webview.forward)
        btn_reload.clicked.connect(self.webview.reload)
        btn_home.clicked.connect(lambda: self.webview.setUrl(QUrl("https://act.hoyolab.com/sr/app/interactive-map/index.html")))
        
        self.webview.loadFinished.connect(self.on_map_load_finished)
        self.webview.loadProgress.connect(self.on_map_load_progress)

        layout.addWidget(self.webview, 1)
        self.page_stack.addWidget(page)

    def on_map_load_progress(self, progress: int):
        self.lbl_map_status.setText(f"Loading Interactive Map: {progress}%")

    def on_map_load_finished(self, success: bool):
        if success:
            self.lbl_map_status.setText("Interactive Map Loaded successfully (HoYoLAB)")
        else:
            self.lbl_map_status.setText("Failed to load map. Check your internet connection.")

    # =========================================================================
    # PAGE 3: RESOURCE PLANNER
    # =========================================================================
    def setup_planner_page(self):
        page = QWidget()
        layout = QHBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        # Left Panel: Inputs Form
        inputs_card = QFrame()
        inputs_card.setProperty("class", "dashboard_card")
        inputs_layout = QVBoxLayout(inputs_card)
        inputs_layout.setSpacing(15)

        inp_title = QLabel("Resource Configuration")
        inp_title.setProperty("class", "card_title")
        inputs_layout.addWidget(inp_title)

        form_layout = QFormLayout()
        form_layout.setSpacing(15)

        # Character Rarity
        self.combo_rarity = QComboBox()
        self.combo_rarity.addItems(["5-Star Character", "4-Star Character"])
        self.combo_rarity.currentTextChanged.connect(self.update_planner_results)

        # Level range
        self.spin_start_lvl = QSpinBox()
        self.spin_start_lvl.setRange(1, 80)
        self.spin_start_lvl.setValue(1)
        self.spin_start_lvl.valueChanged.connect(self.update_planner_results)

        self.spin_target_lvl = QSpinBox()
        self.spin_target_lvl.setRange(1, 80)
        self.spin_target_lvl.setValue(80)
        self.spin_target_lvl.valueChanged.connect(self.update_planner_results)

        # Ascension
        self.check_ascend = QCheckBox("Include Ascension Materials")
        self.check_ascend.setChecked(True)
        self.check_ascend.stateChanged.connect(self.update_planner_results)

        # Traces completion
        self.slider_traces = QSlider(Qt.Horizontal)
        self.slider_traces.setRange(0, 100)
        self.slider_traces.setValue(50)
        self.slider_traces.valueChanged.connect(self.on_traces_slider_changed)

        self.lbl_traces_val = QLabel("50% (Avg Traces Level 6-8)")
        self.lbl_traces_val.setStyleSheet("color: #00e5ff; font-weight: bold;")

        form_layout.addRow("Character Rarity:", self.combo_rarity)
        form_layout.addRow("Current Level:", self.spin_start_lvl)
        form_layout.addRow("Target Level:", self.spin_target_lvl)
        form_layout.addRow(self.check_ascend)
        form_layout.addRow("Trace Target Max %:", self.slider_traces)
        form_layout.addRow("", self.lbl_traces_val)

        inputs_layout.addLayout(form_layout)
        inputs_layout.addStretch()
        layout.addWidget(inputs_card)

        # Right Panel: Results display
        self.results_card = QFrame()
        self.results_card.setProperty("class", "dashboard_card")
        self.results_layout = QVBoxLayout(self.results_card)
        self.results_layout.setSpacing(15)

        results_title = QLabel("Required Resources & Estimates")
        results_title.setProperty("class", "card_title")
        self.results_layout.addWidget(results_title)

        # Material requirement values labels
        self.grid_mats = QGridLayout()
        self.grid_mats.setSpacing(12)

        self.lbl_req_xp = QLabel("0 Traveler's Guides")
        self.lbl_req_boss = QLabel("0 Stagnant Shadow Mats")
        self.lbl_req_credits = QLabel("0 Credits")
        self.lbl_req_traces = QLabel("Green: 0 | Blue: 0 | Purple: 0")

        self.grid_mats.addWidget(QLabel("XP Material Required:"), 0, 0)
        self.grid_mats.addWidget(self.lbl_req_xp, 0, 1)
        self.grid_mats.addWidget(QLabel("Boss Material Required:"), 1, 0)
        self.grid_mats.addWidget(self.lbl_req_boss, 1, 1)
        self.grid_mats.addWidget(QLabel("Total Credits Required:"), 2, 0)
        self.grid_mats.addWidget(self.lbl_req_credits, 2, 1)
        self.grid_mats.addWidget(QLabel("Trace Materials Required:"), 3, 0)
        self.grid_mats.addWidget(self.lbl_req_traces, 3, 1)

        self.results_layout.addLayout(self.grid_mats)

        # Separator
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("background-color: rgba(255, 255, 255, 0.08);")
        self.results_layout.addWidget(line)

        # Estimates Card
        est_frame = QFrame()
        est_frame.setStyleSheet("background-color: rgba(0, 229, 255, 0.03); border-radius: 8px; border: 1px solid rgba(0, 229, 255, 0.1); padding: 12px;")
        est_layout = QVBoxLayout(est_frame)
        est_layout.setSpacing(8)

        lbl_est_header = QLabel("ESTIMATED FARMING BUDGET:")
        lbl_est_header.setStyleSheet("color: rgba(255, 255, 255, 0.5); font-size: 11px; font-weight: bold;")
        
        self.lbl_est_tp = QLabel("0.0 Trailblaze Power")
        self.lbl_est_tp.setStyleSheet("color: #00e5ff; font-size: 20px; font-weight: bold;")

        self.lbl_est_days = QLabel("0.0 Days to regenerate")
        self.lbl_est_days.setStyleSheet("color: #ffd54f; font-size: 14px; font-weight: bold;")

        # Breakdown label
        self.lbl_tp_breakdown = QLabel("")
        self.lbl_tp_breakdown.setStyleSheet("color: #94a3b8; font-size: 11px; line-height: 15px;")

        est_layout.addWidget(lbl_est_header)
        est_layout.addWidget(self.lbl_est_tp)
        est_layout.addWidget(self.lbl_est_days)
        est_layout.addWidget(self.lbl_tp_breakdown)

        self.results_layout.addWidget(est_frame)
        self.results_layout.addStretch()

        layout.addWidget(self.results_card)
        self.page_stack.addWidget(page)

    def on_traces_slider_changed(self, value: int):
        if value == 100:
            desc = "100% (All Traces Maxed)"
        elif value == 0:
            desc = "0% (No Traces Level-up)"
        elif value >= 80:
            desc = f"{value}% (Major Traces Maxed, level 9-10)"
        else:
            desc = f"{value}% (Avg Traces Level 6-8)"
        
        self.lbl_traces_val.setText(desc)
        self.update_planner_results()

    # =========================================================================
    # CORE INTERACTION LOGIC
    # =========================================================================
    def on_server_changed(self, server: str):
        """Called when user changes server dropdown. Updates the timezone calculations."""
        self.time_tracker.set_server(server)
        self.update_timers()

    def update_timers(self):
        """Called every second to update countdowns."""
        # 1. Update Daily Reset
        daily = self.time_tracker.get_daily_reset_countdown()
        self.lbl_daily_val.setText(self.format_timedelta(daily))

        # 2. Update Weekly Reset
        weekly = self.time_tracker.get_weekly_reset_countdown()
        self.lbl_weekly_val.setText(self.format_timedelta(weekly))

        # 3. Update Patch Countdown
        patch_local, patch_td = self.time_tracker.get_patch_countdown()
        self.lbl_patch_val.setText(self.format_timedelta(patch_td))
        self.lbl_patch_desc.setText(f"Patch (Local: {patch_local.strftime('%m-%d %H:%M')})")

        # 4. Update Active Endgame Rotations
        active_rotations = self.time_tracker.get_active_endgame_rotations()
        
        # Recreate rotation cards dynamically if the list changes, or just update values
        # For simplicity, we clear and rebuild the cards
        # We delete old card layouts
        for card in self.rotation_cards:
            self.rotations_container.removeWidget(card)
            card.deleteLater()
        self.rotation_cards.clear()

        for cycle in active_rotations:
            card = QFrame()
            card.setStyleSheet("background-color: rgba(255, 255, 255, 0.02); border: 1px solid rgba(255,255,255,0.04); border-radius: 6px; padding: 10px;")
            card_layout = QHBoxLayout(card)
            card_layout.setContentsMargins(10, 5, 10, 5)

            # Left side: Mode Name
            lbl_name = QLabel(cycle["name"])
            lbl_name.setStyleSheet("font-weight: bold; font-size: 13px; color: #f8fafc;")
            
            # Mid side: Date range
            date_range_str = f"{cycle['start'].strftime('%m/%d')} - {cycle['end'].strftime('%m/%d')}"
            lbl_dates = QLabel(date_range_str)
            lbl_dates.setStyleSheet("color: #64748b; font-size: 11px;")
            
            # Right side: Countdown
            lbl_time = QLabel(self.format_timedelta(cycle["remaining"]))
            lbl_time.setStyleSheet("font-family: monospace; font-size: 13px; color: #ffd54f; font-weight: bold;")
            lbl_time.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

            card_layout.addWidget(lbl_name)
            card_layout.addWidget(lbl_dates)
            card_layout.addWidget(lbl_time)
            
            self.rotations_container.addWidget(card)
            self.rotation_cards.append(card)

    def format_timedelta(self, td: datetime.timedelta) -> str:
        """Helper to format timedelta into readable Dd HH:MM:SS format."""
        if td.total_seconds() < 0:
            return "00:00:00"
        days = td.days
        hours, remainder = divmod(td.seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        if days > 0:
            return f"{days}d {hours:02d}:{minutes:02d}:{seconds:02d}"
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"

    def recalculate_rng(self):
        """Triggered by the calculate button on the RNG tab."""
        try:
            lat = float(self.inp_lat.text())
            lon = float(self.inp_lon.text())
            self.rng.latitude = lat
            self.rng.longitude = lon
        except ValueError:
            # Revert to defaults if invalid input
            self.inp_lat.setText("31.1687")
            self.inp_lon.setText("121.3975")
            self.rng.latitude = 31.1687
            self.rng.longitude = 121.3975

        # Get selected date
        qdate = self.inp_date.date()
        date_val = datetime.date(qdate.year(), qdate.month(), qdate.day())

        # Calculate daily farming zone
        res = self.rng.get_daily_zone(date_val)
        
        self.lbl_zone_val.setText(res["zone_name"])
        self.lbl_world_val.setText(res["world"])
        self.lbl_coords_val.setText(res["coordinates"])

    def update_planner_results(self):
        """Recalculates trace/ascension costs and updates result labels."""
        is_5star = self.combo_rarity.currentText() == "5-Star Character"
        start_lvl = self.spin_start_lvl.value()
        target_lvl = self.spin_target_lvl.value()
        ascend = self.check_ascend.isChecked()
        traces_pct = self.slider_traces.value() / 100.0

        if start_lvl > target_lvl:
            # Swap if start level is greater than target
            self.spin_target_lvl.setValue(start_lvl)
            target_lvl = start_lvl

        res = self.planner.calculate(
            is_5star=is_5star,
            start_lvl=start_lvl,
            target_lvl=target_lvl,
            ascend_char=ascend,
            max_traces_pct=traces_pct
        )

        # Update labels
        self.lbl_req_xp.setText(f"{res['travelers_guides']} Traveler's Guides")
        self.lbl_req_boss.setText(f"{res['boss_materials']} Stagnant Shadow Boss Mats")
        self.lbl_req_credits.setText(f"{res['credits']:,} Credits")
        self.lbl_req_traces.setText(
            f"Green: {res['trace_green']} | Blue: {res['trace_blue']} | Purple: {res['trace_purple']}"
        )

        self.lbl_est_tp.setText(f"{res['total_tp']:,} Trailblaze Power")
        self.lbl_est_days.setText(f"{res['days_needed']:,} Days of Natural Regen")

        # Set detailed breakdown
        breakdown_text = (
            f"Breakdown: \n"
            f"  • Character XP Farm: {res['tp_for_xp']:,} TP\n"
            f"  • Boss Materials Farm: {res['tp_for_boss']:,} TP\n"
            f"  • Traces Materials Farm: {res['tp_for_traces']:,} TP\n"
            f"  • Credits Farming: {res['tp_for_credits']:,} TP"
        )
        self.lbl_tp_breakdown.setText(breakdown_text)


class QDateEdit_Custom(QLineEdit):
    """Simple wrapper to let date select input look neat and handle QDate conversions."""
    def __init__(self):
        super().__init__()
        # Initial date
        self.set_date(QDate.currentDate())
        self.setPlaceholderText("YYYY-MM-DD")
        
    def setDate(self, qdate: QDate):
        self.set_date(qdate)
        
    def set_date(self, qdate: QDate):
        self.setText(f"{qdate.year()}-{qdate.month():02d}-{qdate.day():02d}")
        
    def date(self) -> QDate:
        try:
            parts = [int(x) for x in self.text().split("-")]
            if len(parts) == 3:
                return QDate(parts[0], parts[1], parts[2])
        except ValueError:
            pass
        return QDate.currentDate()
