# ui/dashboard_page.py
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QColor, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel,
    QPushButton, QLineEdit, QCheckBox, QGroupBox,
    QListWidget, QListWidgetItem, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView, QMessageBox
)


class DashboardPage(QWidget):
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db = db_manager

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(14)

        # --- Header Row ---
        header_row = QHBoxLayout()
        self.as_of_label = QLabel("Active Policies")
        self.as_of_label.setStyleSheet("font-size: 15px; font-weight: bold;")

        refresh_btn = QPushButton("Refresh")
        refresh_btn.setObjectName("primary")
        refresh_btn.clicked.connect(lambda: self.refresh())

        header_row.addWidget(self.as_of_label)
        header_row.addStretch()
        header_row.addWidget(refresh_btn)
        layout.addLayout(header_row)

        # --- Income Summary Cards ---
        cards_row = QHBoxLayout()
        cards_row.setSpacing(12)

        total_card, self.total_val, self.total_sub = self._make_stat_card(
            "Active Annual Income", "#22c55e"
        )
        twelve_card, self.twelve_val, self.twelve_sub = self._make_stat_card(
            "12-Month Policies", "#89b4fa"
        )
        six_card, self.six_val, self.six_sub = self._make_stat_card(
            "6-Month Policies (×2)", "#f59e0b"
        )
        count_card, self.count_val, self.count_sub = self._make_stat_card(
            "Active Policies", "#cdd6f4"
        )

        for card in (total_card, twelve_card, six_card, count_card):
            cards_row.addWidget(card)
        layout.addLayout(cards_row)

        # --- Client Reminders Section ---
        rem_box = QGroupBox("Clients with Reminders")
        rem_layout = QHBoxLayout(rem_box)
        rem_layout.setSpacing(14)

        # Left column: clickable / keyboard-navigable client list
        left_col = QVBoxLayout()
        left_col.addWidget(QLabel("Select a Client:"))
        self.client_list = QListWidget()
        self.client_list.setMinimumWidth(220)
        self.client_list.setMaximumWidth(280)
        self.client_list.currentItemChanged.connect(
            lambda current, _previous: self.on_client_selected(current)
        )
        left_col.addWidget(self.client_list)
        rem_layout.addLayout(left_col, 1)

        # Right column: filter bar + table
        right_col = QVBoxLayout()
        right_col.setSpacing(8)

        filter_row = QHBoxLayout()
        filter_row.addWidget(QLabel("Client Name:"))

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Filter by client name...")
        self.name_input.setMaximumWidth(260)
        self.name_input.textChanged.connect(self.load_reminders_table)
        self.name_input.returnPressed.connect(self.load_reminders_table)
        filter_row.addWidget(self.name_input)

        self.open_only_cb = QCheckBox("Open only")
        self.open_only_cb.toggled.connect(lambda _: self.refresh_reminders())
        filter_row.addWidget(self.open_only_cb)

        filter_row.addStretch()

        self.delete_btn = QPushButton("Delete Selected")
        self.delete_btn.setObjectName("danger")
        self.delete_btn.setEnabled(False)
        self.delete_btn.clicked.connect(self.delete_selected_reminders)
        filter_row.addWidget(self.delete_btn)

        clear_btn = QPushButton("Clear Filter")
        clear_btn.clicked.connect(self.clear_filter)
        filter_row.addWidget(clear_btn)
        right_col.addLayout(filter_row)

        self.summary_label = QLabel("")
        self.summary_label.setStyleSheet("color: #bac2de; font-size: 12px;")
        right_col.addWidget(self.summary_label)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(
            ["Client", "Date", "Title", "Comments", "Status"]
        )
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(30)
        self.table.itemSelectionChanged.connect(self._update_delete_button_state)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Interactive)
        header.setSectionResizeMode(3, QHeaderView.Stretch)
        self.table.setColumnWidth(0, 160)
        self.table.setColumnWidth(1, 105)
        self.table.setColumnWidth(2, 210)
        self.table.setColumnWidth(4, 80)

        for key in (Qt.Key_Delete, Qt.Key_Backspace):
            sc = QShortcut(QKeySequence(key), self.table, self.delete_selected_reminders)
            sc.setContext(Qt.WidgetWithChildrenShortcut)

        right_col.addWidget(self.table)
        rem_layout.addLayout(right_col, 4)

        layout.addWidget(rem_box, 1)

        self.refresh()

    def _make_stat_card(self, title, value_color):
        card = QFrame()
        card.setObjectName("statCard")
        vbox = QVBoxLayout(card)
        vbox.setContentsMargins(16, 12, 16, 12)
        vbox.setSpacing(4)

        title_lbl = QLabel(title)
        title_lbl.setObjectName("statTitle")

        val_lbl = QLabel("—")
        val_lbl.setObjectName("statValue")
        val_lbl.setStyleSheet(f"color: {value_color};")

        sub_lbl = QLabel("")
        sub_lbl.setObjectName("statSub")

        vbox.addWidget(title_lbl)
        vbox.addWidget(val_lbl)
        vbox.addWidget(sub_lbl)
        return card, val_lbl, sub_lbl

    def _update_delete_button_state(self):
        has_selection = bool(self.table.selectedIndexes())
        self.delete_btn.setEnabled(has_selection)

    def refresh(self):
        stats = self.db.get_annual_income_stats()
        header_text = f"Active Policies as of {stats['as_of']}"
        if stats["skipped_dates"]:
            header_text += f"  •  {stats['skipped_dates']} policy row(s) skipped (missing/invalid date)"
        self.as_of_label.setText(header_text)

        self.total_val.setText(f"${stats['total_annual']:,.2f}")
        self.total_sub.setText("Annualized total (active today)")

        self.twelve_val.setText(f"${stats['twelve_total']:,.2f}")
        self.twelve_sub.setText(f"{stats['twelve_count']} policy row(s)")

        self.six_val.setText(f"${stats['six_annualized_total']:,.2f}")
        self.six_sub.setText(f"{stats['six_count']} policy row(s) doubled")

        self.count_val.setText(str(stats["active_count"]))
        self.count_sub.setText("Eff_Date ≤ today ≤ Exp_Date")

        self.refresh_reminders()

    def refresh_reminders(self):
        self.load_client_list()
        self.load_reminders_table()

    def load_client_list(self):
        open_only = self.open_only_cb.isChecked()
        clients = self.db.get_clients_with_reminders(open_only=open_only)
        current_filter = self.name_input.text().strip().lower()

        self.client_list.blockSignals(True)
        self.client_list.clear()

        total_shown = sum(open_c if open_only else total_c for _, total_c, open_c in clients)
        all_item = QListWidgetItem(f"All Clients ({total_shown})")
        all_item.setData(Qt.UserRole, "")
        self.client_list.addItem(all_item)

        selected_row = 0
        for row_idx, (name, total_c, open_c) in enumerate(clients, start=1):
            count = open_c if open_only else total_c
            item = QListWidgetItem(f"{name} ({count})")
            item.setData(Qt.UserRole, name)
            self.client_list.addItem(item)
            if current_filter and name.lower() == current_filter:
                selected_row = row_idx

        self.client_list.setCurrentRow(selected_row)
        self.client_list.blockSignals(False)

    def on_client_selected(self, item):
        if not item:
            return
        client_name = item.data(Qt.UserRole) or ""
        self.name_input.blockSignals(True)
        self.name_input.setText(client_name)
        self.name_input.blockSignals(False)
        self.load_reminders_table()

    def clear_filter(self):
        self.name_input.blockSignals(True)
        self.name_input.clear()
        self.name_input.blockSignals(False)

        self.client_list.blockSignals(True)
        self.client_list.setCurrentRow(0)
        self.client_list.blockSignals(False)

        self.load_reminders_table()

    def load_reminders_table(self):
        name_filter = self.name_input.text().strip()
        open_only = self.open_only_cb.isChecked()
        rows = self.db.get_client_reminders(name_filter=name_filter, open_only=open_only)
        today_str = QDate.currentDate().toString("yyyy-MM-dd")

        self.table.setRowCount(0)
        overdue_count = 0

        for row_idx, (rem_id, client_name, remind_date, title, comments, done) in enumerate(rows):
            self.table.insertRow(row_idx)
            status_text = "Done" if done else "Open"
            date_str = "" if remind_date is None else str(remind_date)
            is_overdue = bool(not done and date_str and date_str < today_str)
            is_today = bool(not done and date_str and date_str == today_str)

            if is_overdue:
                overdue_count += 1

            values = [
                "" if client_name is None else str(client_name),
                date_str,
                "" if title is None else str(title),
                "" if comments is None else str(comments),
                status_text,
            ]

            for col_idx, text in enumerate(values):
                item = QTableWidgetItem(text)
                if col_idx == 0:
                    item.setData(Qt.UserRole, rem_id)

                if done:
                    item.setForeground(QColor("#6c7086"))
                elif is_overdue and col_idx in (1, 4):
                    item.setForeground(QColor("#ef4444"))
                elif is_today and col_idx in (1, 4):
                    item.setForeground(QColor("#f59e0b"))

                self.table.setItem(row_idx, col_idx, item)

        distinct_clients = {name.strip().lower() for _, name, _, _, _, _ in rows if name}
        summary = f"Showing {len(rows)} reminder(s) across {len(distinct_clients)} client(s)"
        if overdue_count:
            summary += f"  •  {overdue_count} overdue"
        self.summary_label.setText(summary)
        self._update_delete_button_state()

    def delete_selected_reminders(self):
        selected_rows = sorted(
            {idx.row() for idx in self.table.selectedIndexes()},
            reverse=True,
        )
        if not selected_rows:
            return

        reply = QMessageBox.question(
            self,
            "Confirm Deletion",
            f"Delete {len(selected_rows)} selected reminder(s)?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return

        for row_idx in selected_rows:
            id_item = self.table.item(row_idx, 0)
            if id_item is None:
                continue
            rem_id = id_item.data(Qt.UserRole)
            if rem_id is not None:
                self.db.delete_reminder(rem_id)

        self.refresh_reminders()
