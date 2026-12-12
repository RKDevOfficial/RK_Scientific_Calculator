import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication
from ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName('RK Scientific Calculator')
    app.setStyle('Fusion')
    base = Path(sys.executable if getattr(sys, 'frozen', False) else __file__).resolve().parent
    window = MainWindow(base / 'data' / 'history.sqlite3')
    window.show()
    return app.exec()


if __name__ == '__main__':
    sys.exit(main())
