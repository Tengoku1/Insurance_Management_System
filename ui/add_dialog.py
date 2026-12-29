# ui/add_dialog.py
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QGridLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox
)
from DB import cols


class AddClientDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add New Client")
        self.resize(660, 440)

        layout = QVBoxLayout(self)
        form_grid = QGridLayout()
        form_grid.setSpacing(10)

        self.entries = {}
        for idx, field in enumerate(cols):
            row = idx // 2
            col = (idx % 2) * 2
            form_grid.addWidget(
                QLabel(f"{field.replace('_', ' ').title()}:"),
                row, col, alignment=Qt.AlignRight
            )
            entry = QLineEdit()
            form_grid.addWidget(entry, row, col + 1)
            self.entries[field] = entry

        layout.addLayout(form_grid)
        layout.addStretch()  # pushes buttons to bottom edge

        btn_row = QHBoxLayout()
        btn_row.addStretch()  # pushes buttons to right edge

        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)

        save_btn = QPushButton("Save Client")
        save_btn.setObjectName("success")
        save_btn.clicked.connect(self.validate_and_accept)

        btn_row.addWidget(cancel_btn)
        btn_row.addWidget(save_btn)
        layout.addLayout(btn_row)

    def get_values(self):
        return [self.entries[f].text().strip() for f in cols]

    def validate_and_accept(self):
        values = self.get_values()
        if not values[0] and not values[2]:
            QMessageBox.warning(
                self, "Missing Info", "Please enter at least a First or Last name."
            )
            return
        self.accept()