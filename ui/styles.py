# ui/styles.py

COL_WIDTHS = {
    "First": 90,
    "M": 40,
    "Last": 100,
    "Address": 180,
    "City": 90,
    "State": 50,
    "zip": 65,
    "Eff_Date": 100,
    "Exp_Date": 100,
    "LOB": 80,
    "Six_months": 95,
    "Twelve_months": 105,
    "Policy_number": 120,
    "Company": 115,
    "Comments": 220,
}

DARK_STYLESHEET = """
QMainWindow, QDialog {
    background-color: #1e1e2e;
    color: #cdd6f4;
    font-family: "Segoe UI";
    font-size: 13px;
}
QGroupBox {
    border: 1px solid #45475a;
    border-radius: 6px;
    margin-top: 10px;
    padding: 12px 10px 10px 10px;
    font-weight: bold;
    color: #bac2de;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 6px;
}
QLineEdit {
    background-color: #313244;
    border: 1px solid #45475a;
    border-radius: 4px;
    padding: 5px 8px;
    color: #cdd6f4;
}
QLineEdit:focus { border: 1px solid #89b4fa; }
QPushButton {
    background-color: #45475a;
    color: #cdd6f4;
    border: none;
    border-radius: 5px;
    padding: 7px 14px;
    font-weight: bold;
}
QPushButton:hover { background-color: #585b70; }
QPushButton#primary { background-color: #3b82f6; color: white; }
QPushButton#primary:hover { background-color: #2563eb; }
QPushButton#success { background-color: #22c55e; color: #052e16; }
QPushButton#success:hover { background-color: #16a34a; }
QPushButton#warning { background-color: #f59e0b; color: #1c1917; }
QPushButton#warning:hover { background-color: #d97706; }
QPushButton#danger { background-color: #ef4444; color: white; }
QPushButton#danger:hover { background-color: #dc2626; }
QTableWidget {
    background-color: #181825;
    alternate-background-color: #1e1e2e;
    gridline-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 6px;
    selection-background-color: #3b82f6;
    selection-color: white;
}
QHeaderView::section {
    background-color: #313244;
    color: #cdd6f4;
    padding: 6px;
    border: none;
    border-right: 1px solid #45475a;
    border-bottom: 1px solid #45475a;
    font-weight: bold;
}
QTextEdit, QDateEdit, QListWidget {
    background-color: #181825;
    border: 1px solid #45475a;
    border-radius: 6px;
    padding: 6px;
    color: #cdd6f4;
}

QTextEdit:focus, QDateEdit:focus {
    border: 1px solid #89b4fa;
}
QListWidget::item {
    background-color: #1e1e2e;
    border: 1px solid #313244;
    border-radius: 4px;
    padding: 8px;
}
QListWidget::item:selected {
    background-color: #3b82f6;
    color: white;
    border: 1px solid #3b82f6;
}
QCalendarWidget QWidget {
    background-color: #181825;
    color: #cdd6f4;
}
QCalendarWidget QWidget#qt_calendar_navigationbar {
    background-color: #313244;
    border-bottom: 1px solid #45475a;
}
QCalendarWidget QToolButton {
    color: #cdd6f4;
    background-color: transparent;
    font-weight: bold;
    padding: 6px 10px;
    border-radius: 4px;
}
QCalendarWidget QToolButton:hover {
    background-color: #45475a;
}
QCalendarWidget QMenu, QCalendarWidget QSpinBox {
    background-color: #313244;
    color: #cdd6f4;
}
QCalendarWidget QAbstractItemView:enabled {
    background-color: #181825;
    color: #cdd6f4;
    selection-background-color: #3b82f6;
    selection-color: white;
}
QCalendarWidget QAbstractItemView:disabled {
    color: #585b70;
}
QFrame#statCard {
    background-color: #181825;
    border: 1px solid #45475a;
    border-radius: 8px;
}
QLabel#statTitle {
    color: #bac2de;
    font-size: 12px;
    font-weight: bold;
}
QLabel#statValue {
    font-size: 24px;
    font-weight: bold;
}
QLabel#statSub {
    color: #6c7086;
    font-size: 11px;
}
QListWidget {
    background-color: #181825;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 6px;
    padding: 4px;
    outline: none;
}
QListWidget::item {
    padding: 6px 8px;
    border-radius: 4px;
}
QListWidget::item:selected {
    background-color: #3b82f6;
    color: white;
}
QCheckBox {
    color: #cdd6f4;
    spacing: 6px;
}
"""
