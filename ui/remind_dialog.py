# ui/remind_dialog.py
from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QHBoxLayout,
    QLineEdit, QTextEdit, QDateEdit, QPushButton, QMessageBox
)


class ReminderDialog(QDialog):
    def __init__(self, default_date=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Reminder")
        self.resize(440, 320)

        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.setSpacing(10)

        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDisplayFormat("yyyy-MM-dd")
        if isinstance(default_date, QDate) and default_date.isValid():
            self.date_input.setDate(default_date)
        else:
            self.date_input.setDate(QDate.currentDate())

        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("e.g., Follow up on renewal quote")

        self.client_input = QLineEdit()
        self.client_input.setPlaceholderText("Client name")

        self.comments_input = QTextEdit()
        self.comments_input.setPlaceholderText("Notes or comments...")
        self.comments_input.setMinimumHeight(110)

        form.addRow("Date:", self.date_input)
        form.addRow("Title:", self.title_input)
        form.addRow("Client:", self.client_input)
        form.addRow("Comments:", self.comments_input)
        layout.addLayout(form)

        button_row = QHBoxLayout()
        button_row.addStretch()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)

        accept_btn = QPushButton("Save Reminder")
        accept_btn.setObjectName("success")
        accept_btn.clicked.connect(self.validate_and_accept)

        button_row.addWidget(cancel_btn)
        button_row.addWidget(accept_btn)
        layout.addLayout(button_row)

    def get_values(self):
        return (
            self.date_input.date().toString("yyyy-MM-dd"),
            self.title_input.text().strip(),
            self.comments_input.toPlainText().strip(),
            self.client_input.text().strip() or None,
        )

    def validate_and_accept(self):
        if not self.title_input.text().strip():
            QMessageBox.warning(self, "Missing Title", "Please enter a reminder title.")
            return
        if not self.client_input.text().strip():
            QMessageBox.warning(self, "Missing Client Name", "Please enter a Name.")
            return
        self.accept()