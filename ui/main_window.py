# ui/main_window.py
from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLineEdit, QLabel, QTableWidget, QTableWidgetItem, QFileDialog,
    QMessageBox, QDialog, QGroupBox, QHeaderView, QAbstractItemView
)
from DB import cols
from ui.add_dialog import AddClientDialog
from ui.styles import COL_WIDTHS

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

        # --- Row 1: Top Action Buttons ---
        action_row = QHBoxLayout()

        import_btn = QPushButton("Import Excel")
        import_btn.setObjectName("success")
        import_btn.clicked.connect(self.import_xlsx)

        export_btn = QPushButton("Export Excel")
        export_btn.clicked.connect(lambda: self.db.export_xlsx())

        view_btn = QPushButton("View Database")
        view_btn.setObjectName("primary")
        view_btn.clicked.connect(self.view_data)

        add_btn = QPushButton("+ Add Client")
        add_btn.setObjectName("warning")
        add_btn.clicked.connect(self.open_add_window)

        for btn in (import_btn, export_btn, view_btn, add_btn):
            action_row.addWidget(btn)
        action_row.addStretch()
        main_layout.addLayout(action_row)

        # --- Row 2: Search and Filter ---
        filter_box = QGroupBox("Search and Filter")
        filter_layout = QHBoxLayout(filter_box)

        filter_layout.addWidget(QLabel("First Name:"))
        self.first_input = QLineEdit()
        self.first_input.setFixedWidth(180)
        self.first_input.returnPressed.connect(self.filter_data)
        filter_layout.addWidget(self.first_input)

        filter_layout.addSpacing(12)
        filter_layout.addWidget(QLabel("Last Name:"))
        self.last_input = QLineEdit()
        self.last_input.setFixedWidth(180)
        self.last_input.returnPressed.connect(self.filter_data)
        filter_layout.addWidget(self.last_input)

        filter_layout.addStretch()

        delete_btn = QPushButton("Delete Rows")
        delete_btn.setObjectName("danger")
        delete_btn.clicked.connect(self.delete_rows)

        clear_btn = QPushButton("Clear Filter")
        clear_btn.clicked.connect(self.clear_filter)

        filter_btn = QPushButton("Filter and View Data")
        filter_btn.setObjectName("primary")
        filter_btn.clicked.connect(self.filter_data)

        for btn in (delete_btn, clear_btn, filter_btn):
            filter_layout.addWidget(btn)
        main_layout.addWidget(filter_box)

        # --- Row 3: Data Table ---
        self.table = QTableWidget()
        self.table.setColumnCount(len(cols))
        self.table.setHorizontalHeaderLabels([c.replace("_", " ").title() for c in cols])
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(
            QAbstractItemView.DoubleClicked | QAbstractItemView.EditKeyPressed
        )
        self.table.verticalHeader().setDefaultSectionSize(30)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)
        self.table.setSortingEnabled(True)

        for idx, col in enumerate(cols):
            self.table.setColumnWidth(idx, COL_WIDTHS.get(col, 90))

        self.table.itemChanged.connect(self.on_item_changed)
        QShortcut(QKeySequence(Qt.Key_Delete), self.table, self.delete_rows)
        QShortcut(QKeySequence(Qt.Key_Backspace), self.table, self.delete_rows)

        main_layout.addWidget(self.table)

    def populate_table(self, rows):
        self.table.blockSignals(True)
        self.table.setSortingEnabled(False)
        self.table.setRowCount(0)

        for row_idx, row in enumerate(rows):
            rowid, values = row[0], row[1:]
            self.table.insertRow(row_idx)
            for col_idx, val in enumerate(values):
                item = QTableWidgetItem("" if val is None else str(val))
                if col_idx == 0:
                    item.setData(Qt.UserRole, rowid)
                self.table.setItem(row_idx, col_idx, item)

        self.table.setSortingEnabled(True)
        self.table.blockSignals(False)

    def view_data(self):
        rows = self.db.get_all_clients()
        self.populate_table(rows)

    def filter_data(self):
        rows = self.db.search_name(
            self.first_input.text().strip(),
            self.last_input.text().strip()
        )
        self.populate_table(rows)

    def clear_filter(self):
        self.first_input.clear()
        self.last_input.clear()
        self.view_data()

    def import_xlsx(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Import Excel File", "", "Excel Files (*.xlsx *.xls);;All Files (*)"
        )
        if file_path:
            self.db.import_xlsx(file_path)
            self.view_data()

    def open_add_window(self):
        dialog = AddClientDialog(self)
        if dialog.exec() == QDialog.Accepted:
            self.db.add_clients(dialog.get_values())
            self.view_data()

    def on_item_changed(self, item):
        rowid_item = self.table.item(item.row(), 0)
        if not rowid_item:
            return
        rowid = rowid_item.data(Qt.UserRole)
        col_name = cols[item.column()]
        self.db.update_cell(rowid, col_name, item.text())

    def delete_rows(self):
        selected_rows = sorted({idx.row() for idx in self.table.selectedIndexes()}, reverse=True)
        if not selected_rows:
            return

        reply = QMessageBox.question(
            self,
            "Confirm Deletion",
            f"Delete {len(selected_rows)} selected row(s)?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return

        rowids = [self.table.item(r, 0).data(Qt.UserRole) for r in selected_rows]
        self.db.delete_rows(rowids)
        for r in selected_rows:
            self.table.removeRow(r)
