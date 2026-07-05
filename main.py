import sys

from PyQt6.QtWidgets import QApplication

from ui import CardTrackerApp


def main():
    app = QApplication(sys.argv)
    window = CardTrackerApp()
    window.run()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
