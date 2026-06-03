# Qt Style Sheets (QSS) for a premium, Honkai: Star Rail themed visual aesthetic.
# Inspired by in-game UI: dark cybernetic panels, golden and cyan glowing highlights, and clean typography.

DARK_THEME_STYLE = """
/* Global Styles */
QMainWindow {
    background-color: #0b0c10;
}

QWidget {
    color: #e2e8f0;
    font-family: 'Segoe UI', 'Outfit', 'Inter', -apple-system, sans-serif;
    font-size: 13px;
}

/* Sidebar & Navigation */
QFrame#sidebar {
    background-color: #12131a;
    border-right: 1px solid rgba(255, 255, 255, 0.06);
    min-width: 200px;
    max-width: 240px;
}

QLabel#sidebar_title {
    color: #ffd54f; /* HSR Star Gold */
    font-size: 16px;
    font-weight: bold;
    padding: 15px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}

QPushButton.nav_button {
    background-color: transparent;
    color: #94a3b8;
    text-align: left;
    padding: 12px 20px;
    border: none;
    border-left: 3px solid transparent;
    font-weight: 500;
}

QPushButton.nav_button:hover {
    background-color: rgba(255, 255, 255, 0.03);
    color: #f8fafc;
}

QPushButton.nav_button:checked {
    background-color: rgba(0, 229, 255, 0.08); /* Glowing Cyan */
    color: #00e5ff;
    border-left: 3px solid #00e5ff;
    font-weight: bold;
}

/* Dashboard Cards (Glassmorphism effect) */
QFrame.dashboard_card {
    background-color: rgba(20, 22, 31, 0.7);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 12px;
    padding: 15px;
}

QFrame.dashboard_card:hover {
    border: 1px solid rgba(0, 229, 255, 0.25);
    background-color: rgba(20, 22, 31, 0.85);
}

QLabel.card_title {
    color: #ffd54f;
    font-size: 14px;
    font-weight: bold;
    margin-bottom: 10px;
}

/* Buttons */
QPushButton.primary_button {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00b0ff, stop:1 #00e5ff);
    color: #0b0c10;
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: bold;
    border: none;
}

QPushButton.primary_button:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00e5ff, stop:1 #33f0ff);
}

QPushButton.primary_button:pressed {
    background: #00b0ff;
}

QPushButton.secondary_button {
    background-color: rgba(255, 255, 255, 0.05);
    color: #f8fafc;
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 6px;
    padding: 8px 16px;
}

QPushButton.secondary_button:hover {
    background-color: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(0, 229, 255, 0.3);
}

/* Inputs & Form Controls */
QComboBox {
    background-color: #1e2030;
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 6px;
    padding: 6px 12px;
    color: #f8fafc;
    min-width: 120px;
}

QComboBox:hover {
    border: 1px solid #00e5ff;
}

QComboBox QAbstractItemView {
    background-color: #12131a;
    border: 1px solid rgba(255, 255, 255, 0.1);
    selection-background-color: #00e5ff;
    selection-color: #0b0c10;
    color: #e2e8f0;
}

QSpinBox {
    background-color: #1e2030;
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 6px;
    padding: 6px;
    color: #f8fafc;
}

QSpinBox:hover {
    border: 1px solid #00e5ff;
}

QCheckBox {
    spacing: 8px;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border: 1px solid rgba(255, 255, 255, 0.2);
    border-radius: 4px;
    background-color: #1e2030;
}

QCheckBox::indicator:hover {
    border: 1px solid #00e5ff;
}

QCheckBox::indicator:checked {
    background-color: #00e5ff;
    border: 1px solid #00e5ff;
    image: url(check_mark.png); /* Fallback or styling placeholder */
}

QSlider::groove:horizontal {
    border: 1px solid rgba(255, 255, 255, 0.1);
    height: 6px;
    background: #1e2030;
    border-radius: 3px;
}

QSlider::sub-page:horizontal {
    background: #00e5ff;
    border-radius: 3px;
}

QSlider::handle:horizontal {
    background: #f8fafc;
    border: 1px solid #00e5ff;
    width: 16px;
    height: 16px;
    margin-top: -5px;
    margin-bottom: -5px;
    border-radius: 8px;
}

/* Tables & Scrollbars */
QScrollBar:vertical {
    border: none;
    background: #0b0c10;
    width: 8px;
    margin: 0px;
}

QScrollBar::handle:vertical {
    background: rgba(255, 255, 255, 0.15);
    min-height: 20px;
    border-radius: 4px;
}

QScrollBar::handle:vertical:hover {
    background: #00e5ff;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    border: none;
    background: none;
    height: 0px;
}

/* Custom Timer Grid Labels */
QLabel.timer_value {
    font-size: 20px;
    font-weight: bold;
    color: #00e5ff;
}

QLabel.timer_label {
    font-size: 11px;
    color: #64748b;
    text-transform: uppercase;
}

/* Header & Titles */
QLabel#header_title {
    font-size: 20px;
    font-weight: bold;
    color: #f8fafc;
}
"""
