# ui/calendar_page.py
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QColor, QTextCharFormat
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QCalendarWidget,
    QLabel, QListWidget, QListWidgetItem, QPushButton,
    QDialog, QMessageBox
)
from ui.remind_dialog import ReminderDialog


class CalendarPage(QWidget):
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db = db_manager

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)
        #Calender
        self.calender = QCalendarWidget()
        self.calender.setGridVisible(True)
        self.calender.setVerticalHeaderFormat(QCalendarWidget.NoVerticalHeader)
        self.calender.selectionChanged.connect(self.load_reminders)
        layout.addWidget(self.calender, 3)
        #Reminders
        right_col = QVBoxLayout()
        right_col.setSpacing(10)

        self.date_label = QLabel()
        self.date_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        right_col.addWidget(self.date_label)

        self.reminder_list = QListWidget()
        self.reminder_list.setWordWrap(True)
        self.reminder_list.setSpacing(4)
        self.reminder_list.itemDoubleClicked.connect(lambda _: self.toggle_done())
        right_col.addWidget(self.reminder_list)

        btn_row = QHBoxLayout()

        add_btn = QPushButton("+ Add Reminder")
        add_btn.setObjectName("warning")
        add_btn.clicked.connect(self.open_add_reminder)

        done_btn = QPushButton("Toggle Done")
        done_btn.setObjectName("primary")
        done_btn.clicked.connect(self.toggle_done)

        delete_btn = QPushButton("Delete")
        delete_btn.setObjectName("danger")
        delete_btn.clicked.connect(self.delete_selected)

        for btn in (add_btn, done_btn, delete_btn):
            btn_row.addWidget(btn)
        right_col.addLayout(btn_row)

        layout.addLayout(right_col, 2)

        self.refresh()

    def refresh(self):
        self.highlight_dates()
        self.load_reminders()

    def highlight_dates(self):
        self.calender.setDateTextFormat(QDate(), QTextCharFormat())
        fmt = QTextCharFormat()
        fmt.setBackground(QColor("#f59e0b"))
        fmt.setForeground(QColor("#1c1917"))
        for d in self.db.get_reminder():
            qdate = QDate.fromString(d, "yyyy-MM-dd")
            if qdate.isValid():
                self.calender.setDateTextFormat(qdate, fmt)

    def load_reminders(self):
        date_str = self.calender.selectedDate().toString("yyyy-MM-dd")
        self.date_label.setText(f'Reminder for {date_str}')
        self.reminder_list.clear()

        rows = self.db.get_reminder_for_date(date_str)
        if not rows:
            empty_item = QListWidgetItem("No reminders for this date")
            empty_item.setFlags(Qt.NoItemFlags)
            empty_item.setForeground(QColor("#6c7086"))
            self.reminder_list.addItem(empty_item)
            return
        for rem_id, _, title, comments, client_name, done in rows:
            status = "[Done]" if done else "[Open]"
            header = f'{status} {title}'
            if client_name:
                header += f' - Client Name: {client_name}'
            text = f'{header}\n{comments} if comments else header'
            item = QListWidgetItem(text)
            item.setData(Qt.UserRole, rem_id)
            item.setData(Qt.UserRole + 1, done)
            if done:
                font = item.font()
                font.setStrikeOut(True)
                item.setFont(font)
                item.setForeground(QColor("#6c7086"))
            self.reminder_list.addItem(item)
    def open_add_reminder(self):
        dialog = ReminderDialog(default_date=self.calender.selectedDate(), parent=self)
        if dialog.exec() == QDialog.Accepted:
            remind_date, title, comments, client_name = dialog.get_values()
            self.db.add_reminder(remind_date, title, comments, client_name)

            new_qdate = QDate.fromString(remind_date, "yyyy-MM-dd")
            if new_qdate.isValid():
                self.calender.blockSignals(True)
                self.calender.setSelectedDate(new_qdate)
                self.calender.blockSignals(False)

            self.refresh()

    def toggle_done(self):
        item = self.reminder_list.currentItem()
        if not item:
            return
        rem_id = item.data(Qt.UserRole)
        if rem_id is None:
            return
        new_done = 0 if item.data(Qt.UserRole + 1) else 1
        self.db.set_reminder_done(rem_id, new_done)
        self.refresh()

    def delete_selected(self):
        item = self.reminder_list.currentItem()
        if not item:
            return
        rem_id = item.data(Qt.UserRole)
        if rem_id is None:
            return

        reply = QMessageBox.question(
            self,
            "Delete Reminder",
            "Delete the selected reminder?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return

        self.db.delete_reminder(rem_id)
        self.refresh()