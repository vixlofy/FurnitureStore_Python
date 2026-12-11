import sys
from pathlib import Path

from PyQt6.QtWidgets import QApplication, QDialog

from .ui.main_window import MainWindow
from app.ui.dialogs.login_dialog import LoginDialog


def load_stylesheet(app: QApplication) -> None:
    qss_path = Path(__file__).resolve().parent / "ui" / "styles.qss"
    if qss_path.exists():
        with open(qss_path, "r", encoding="utf-8") as file:
            app.setStyleSheet(file.read())


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Mebel State")
    app.setQuitOnLastWindowClosed(True)
    load_stylesheet(app)

    login_dialog = LoginDialog()
    if login_dialog.exec() != QDialog.DialogCode.Accepted or not login_dialog.user:
        return 0

    window = MainWindow(current_user=login_dialog.user)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
