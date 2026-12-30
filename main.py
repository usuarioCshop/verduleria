import sys

from PySide6.QtWidgets import QApplication

from app.db import init_db
from app.ui import App


def main():
    init_db()
    app = QApplication(sys.argv)
    window = App()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
