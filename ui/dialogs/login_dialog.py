from __future__ import annotations

from typing import Optional

from PyQt6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.exceptions import DatabaseConnectionError
from app.models import User
from app.services.auth_service import AuthService


class LoginDialog(QDialog):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Авторизация")
        self.setMinimumWidth(360)
        self._service = AuthService()
        self._user: Optional[User] = None

        self.username_edit = QLineEdit()
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)

        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout()
        layout.setSpacing(16)
        layout.setContentsMargins(20, 20, 20, 20)

        welcome = QLabel("Введите учетные данные")
        welcome.setStyleSheet("font-size: 18px; font-weight: 600;")
        layout.addWidget(welcome)

        form = QFormLayout()
        form.setSpacing(12)
        form.addRow("Логин", self.username_edit)
        form.addRow("Пароль", self.password_edit)
        layout.addLayout(form)

        buttons = QDialogButtonBox()
        login_btn = QPushButton("Войти")
        cancel_btn = QPushButton("Отмена")
        buttons.addButton(login_btn, QDialogButtonBox.ButtonRole.AcceptRole)
        buttons.addButton(cancel_btn, QDialogButtonBox.ButtonRole.RejectRole)
        login_btn.clicked.connect(self._try_login)
        cancel_btn.clicked.connect(self.reject)
        layout.addWidget(buttons)

        self.setLayout(layout)

    def _try_login(self) -> None:
        username = self.username_edit.text().strip()
        password = self.password_edit.text()
        if not username or not password:
            QMessageBox.warning(self, "Недостаточно данных", "Введите логин и пароль.")
            return
        try:
            user = self._service.authenticate(username, password)
        except DatabaseConnectionError as exc:
            QMessageBox.critical(self, "Ошибка подключения к БД", str(exc))
            return

        if not user:
            QMessageBox.warning(self, "Ошибка входа", "Неверный логин или пароль.")
            return

        self._user = user
        self.accept()

    @property
    def user(self) -> Optional[User]:
        return self._user
