# ui/main_window.py
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QStackedWidget, QLabel
)
from ui.client_dash import ClientsPage
from ui.dashboard_page import DashboardPage
from ui.calender_page import CalendarPage

class MainWindow(QMainWindow):
    def __init__(self, db_manager):
        super().__init__()
        self.db = db_manager
        self.setWindowTitle("Insurance Database Manager")
        self.resize(1440, 900)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(12)

        # --- Shared Navigation Bar ---
        nav_row = QHBoxLayout()

        clients_btn = QPushButton("Clients")
        clients_btn.setObjectName("primary")
        clients_btn.clicked.connect(self.show_clients)

        dashboard_btn = QPushButton("Dashboard")
        dashboard_btn.clicked.connect(self.show_dashboard)

        calendar_btn = QPushButton("Calendar / Reminders")
        calendar_btn.clicked.connect(self.show_calendar)

        for btn in (clients_btn, dashboard_btn, calendar_btn):
            nav_row.addWidget(btn)
        nav_row.addStretch()
        main_layout.addLayout(nav_row)

        # --- Stacked Pages ---
        self.stack = QStackedWidget()
        self.clients_page = ClientsPage(self.db)
        self.dashboard_page = DashboardPage(self.db)
        self.calendar_page = CalendarPage(self.db)
        self.stack.addWidget(self.clients_page)
        self.stack.addWidget(self.dashboard_page)
        self.stack.addWidget(self.calendar_page)
        main_layout.addWidget(self.stack)

    def show_clients(self):
        self.stack.setCurrentWidget(self.clients_page)

    def show_dashboard(self):
        self.dashboard_page.refresh()
        self.stack.setCurrentWidget(self.dashboard_page)

    def show_calendar(self):
        self.calendar_page.refresh()
        self.stack.setCurrentWidget(self.calendar_page)