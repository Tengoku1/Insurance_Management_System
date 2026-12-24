import sys
from PySide6.QtWidgets import QApplication

import DB
from ui.main_window import MainWindow
from ui.styles import DARK_STYLESHEET

def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(DARK_STYLESHEET)

    db_manager = DB.data_base()
    window = MainWindow(db_manager)
    window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()